"""Exact integer compositions; no reduction, geometry or hidden target fields."""
from collections import Counter
import math
import re

from .errors import ConfigurationError

SYMBOLS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn "
           "Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La "
           "Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po "
           "At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og").split()
Z = {symbol: i + 1 for i, symbol in enumerate(SYMBOLS)}


def composition(value):
    if isinstance(value, str):
        tokens = re.findall(r"([A-Z][a-z]?)([0-9]*)", value)
        if not tokens or "".join(a+b for a,b in tokens) != value:
            raise ConfigurationError("Use an integer formula (e.g. Li2O); for complex notation supply a counts dictionary")
        counts = Counter()
        for symbol, count in tokens:
            if symbol not in Z:
                raise ConfigurationError(f"Unknown element: {symbol}")
            count = int(count or 1)
            if count < 1:
                raise ConfigurationError("Element counts must be positive integers")
            counts[Z[symbol]] += count
    elif isinstance(value, dict) and value:
        counts = Counter()
        for element, count in value.items():
            if isinstance(element, str) and element in Z:
                number = Z[element]
            elif type(element) is int or (isinstance(element, str) and element.isdecimal()):
                number = int(element)
            else:
                raise ConfigurationError(f"Invalid element: {element!r}")
            if not 1 <= number <= 118 or type(count) is not int or count < 1:
                raise ConfigurationError("Atomic numbers must be 1..118 and counts positive integers")
            counts[number] += count
    else:
        raise ConfigurationError("composition must be an integer formula or nonempty counts dictionary")
    return {str(key): counts[key] for key in sorted(counts)}


def positive_int(value, name):
    if type(value) is not int or value < 1:
        raise ConfigurationError(f"{name} must be a positive integer")
    return value


def requests(card, compositions=None, num_atoms=None, num_samples=1, conditions=None, sample_ids=None,
             candidate_counts=None):
    positive_int(num_samples, "num_samples")
    if sample_ids is not None and (not isinstance(sample_ids, (list, tuple)) or not sample_ids
                                   or any(not isinstance(value, str) or not value.strip() for value in sample_ids)
                                   or len(set(sample_ids)) != len(sample_ids)):
        raise ConfigurationError("sample_ids must contain unique nonempty strings")
    rows = []
    if card["task"] == "CSP":
        if compositions is None or num_atoms is not None:
            raise ConfigurationError("CSP requires compositions and does not accept num_atoms separately")
        if isinstance(compositions, (str, dict)):
            compositions = [compositions]
        if not isinstance(compositions, (list, tuple)) or not compositions:
            raise ConfigurationError("Supply at least one composition")
        for index, value in enumerate(compositions):
            counts = composition(value)
            rows.append({"case_id": f"case_{index:06d}", "counts": counts, "num_atoms": sum(counts.values())})
    elif not card['inputs'].get('num_atoms', True):
        if compositions is not None or num_atoms is not None:
            raise ConfigurationError(f"{card['id']} generates its own composition and atom count; use num_samples")
        count = len(sample_ids) if sample_ids is not None else num_samples
        rows = [{"case_id": f"sample_{index:06d}", "num_atoms": None} for index in range(count)]
    else:
        if compositions is not None or num_atoms is None:
            raise ConfigurationError("DNG requires num_atoms; compositions are not accepted")
        if type(num_atoms) is int:
            num_atoms = [num_atoms] * (len(sample_ids) if sample_ids is not None else num_samples)
        elif sample_ids is None and num_samples != 1:
            raise ConfigurationError("For an explicit num_atoms list, each entry is one attempt; leave num_samples=1")
        if not isinstance(num_atoms, (list, tuple)) or not num_atoms:
            raise ConfigurationError("num_atoms must be a positive integer or a nonempty integer list")
        for index, value in enumerate(num_atoms):
            rows.append({"case_id": f"sample_{index:06d}", "num_atoms": positive_int(value, "num_atoms")})
    if sample_ids is not None:
        if len(sample_ids) != len(rows):
            raise ConfigurationError("sample_ids must contain one ID per input")
        for row, sample_id in zip(rows, sample_ids):
            row['sample_id'] = sample_id
    if candidate_counts is None:
        per_row = num_samples if card['task'] == 'CSP' or sample_ids is not None else 1
        candidate_counts = [per_row] * len(rows)
    elif (sample_ids is None or not isinstance(candidate_counts, (list, tuple))
          or len(candidate_counts) != len(rows)):
        raise ConfigurationError('candidate_counts must contain one count per sample ID')
    else:
        candidate_counts = [positive_int(count, 'candidate count') for count in candidate_counts]
    if conditions is None:
        conditions = [{} for _ in rows]
    elif isinstance(conditions, dict):
        conditions = [conditions.copy() for _ in rows]
    if not isinstance(conditions, (list, tuple)) or len(conditions) != len(rows):
        raise ConfigurationError("conditions must be one dictionary or one dictionary per input")
    contract = card["inputs"]
    for row, supplied in zip(rows, conditions):
        if not isinstance(supplied, dict):
            raise ConfigurationError("Each conditions entry must be a dictionary")
        supplied = dict(supplied)
        unknown = set(supplied) - set(contract["required_conditions"]) - set(contract.get("optional_conditions", []))
        if unknown:
            raise ConfigurationError(f"{card['id']} does not accept conditions: {sorted(unknown)}")
        if "n_atom" in contract["required_conditions"]:
            if "n_atom" in supplied and supplied["n_atom"] != row["num_atoms"]:
                raise ConfigurationError("n_atom condition must equal the requested atom count")
            supplied["n_atom"] = row["num_atoms"]
        missing = set(contract["required_conditions"]) - set(supplied)
        if missing:
            raise ConfigurationError(f"{card['id']} requires conditions {sorted(missing)}; see its model card for units")
        for key, value in supplied.items():
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ConfigurationError(f"Condition {key} must be a finite number")
            if key in ("spacegroup", "n_atom") and (int(value) != value or value < 1):
                raise ConfigurationError(f"Condition {key} must be a positive integer")
            if key == "spacegroup" and value > 230:
                raise ConfigurationError("spacegroup must be 1..230")
            if key == "crystal_system" and (int(value) != value or not 0 <= value <= 6):
                raise ConfigurationError("crystal_system must use the author's 0..6 encoding")
        row["conditions"] = supplied
    attempts = []
    for row, count in zip(rows, candidate_counts):
        for candidate in range(count):
            attempts.append(dict(row, candidate_id=candidate, attempt_id=f"{row['case_id']}_{candidate:04d}", status="planned"))
    return attempts
