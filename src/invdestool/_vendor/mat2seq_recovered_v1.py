"""Isolated, paper-based Mat2Seq recovery; never edits the frozen adapter.

ID642=unknown_prop is a documented reconstruction pending an author ID map.
The remaining 642 IDs, checkpoint weights and native sampler are preserved.
"""
from collections import Counter
import importlib
import math
from pathlib import Path
import re
import sys
import types

import numpy as np
import torch

ROOT = Path(".")  # Explicit paths are supplied by the private worker.
SOURCE = None  # Supplied by the private worker.
CHECKPOINT = None  # Supplied by the private worker.
REVISION = "mat2seq-paper-prefix-reconstruction-v1-20261021"


def load(device):
    pkg = types.ModuleType("mat2seq")
    pkg.__path__ = [str(SOURCE / "mat2seq")]
    sys.modules["mat2seq"] = pkg
    original = importlib.import_module("mat2seq._tokenizer").CIFTokenizer

    class RecoveredTokenizer(original):
        def __init__(self):
            super().__init__()
            assert len(self._token_to_id) == 642 and set(self._id_to_token) == set(range(642))
            self._tokens.append("unknown_prop")
            self._token_to_id["unknown_prop"] = 642
            self._id_to_token[642] = "unknown_prop"
            self._escaped_tokens.append(re.escape("unknown_prop"))
            self._escaped_tokens.sort(key=len, reverse=True)

    pkg.CIFTokenizer = RecoveredTokenizer
    module = importlib.import_module("mat2seq._model")
    ck = torch.load(CHECKPOINT, map_location="cpu", weights_only=True, mmap=True)
    assert ck["model_args"]["vocab_size"] == 643
    with torch.device("meta"):
        model = module.GPT(module.GPTConfig(**ck["model_args"]))
    model.load_state_dict({k.removeprefix("_orig_mod."):v for k,v in ck["model"].items()}, strict=True, assign=True)
    model.eval().to(device)
    attention = []
    for name,m in model.named_modules():
        if type(m).__name__ == "CausalSelfAttention":
            attention.append({"name":name,"configured_dropout":m.dropout})
            m.dropout = 0.0
    assert len(attention) == 16
    return model, RecoveredTokenizer(), {"revision":REVISION,"model_args":ck["model_args"],
        "attention_eval_correction":attention,"author_confirmed_ID642_mapping":False,
        "tokenizer_origin":"IDs0..641 from author; ID642 reconstructed as paper unknown_prop"}


def prompt_for(counts, tok, mode="paper10"):
    from pymatgen.core import Composition, Element
    comp = Composition({Element.from_Z(int(z)):int(n) for z,n in counts.items()})
    pieces = [re.fullmatch(r"([A-Z][a-z]*)([0-9]+)",s).groups() for s in comp.formula.split()]
    formula = "formula " + "".join(f"{symbol} {number}_int " for symbol,number in pieces) + "\n"
    if mode == "paper10":
        prefix = "unknown_prop "*10
        tokens = [642,tok.token_to_id[" "]]*10
    elif mode == "pad10":
        prefix = "<pad> "*10
        tokens = [0,tok.token_to_id[" "]]*10
    elif mode == "original":
        prefix = ""
        tokens = []
    else:
        raise ValueError(mode)
    tokens += tok.encode(tok.prompt_tokenize(formula))
    assert tok.decode(tokens).startswith(prefix)
    return tokens, prefix, formula


def normalized_counts(numbers):
    values = Counter(int(z) for z in numbers)
    divisor = math.gcd(*values.values())
    return {z:n//divisor for z,n in values.items()}


def decode(text, requested, prefix):
    """Strict grammar, original author expansion, then request fidelity gate."""
    from pymatgen.core import Element, Lattice, Structure
    from pymatgen.symmetry.groups import SpaceGroup
    if not text.startswith(prefix):
        raise ValueError("Known prefix was not preserved")
    body = text[len(prefix):]
    lines = [line.strip() for line in body.strip().splitlines() if line.strip()]
    if len(lines)<4 or not lines[0].startswith("formula "):
        raise ValueError("Missing formula or geometry fields")
    parts = lines[0].split()[1:]
    if len(parts)%2:
        raise ValueError("Malformed formula pairs")
    declared = {}
    for symbol,number in zip(parts[::2],parts[1::2]):
        z = Element(symbol).Z
        if not number.isdigit() or int(number)<=0 or z in declared:
            raise ValueError("Malformed formula count")
        declared[z] = int(number)
    assert declared == {int(z):int(n) for z,n in requested.items()}, "Prompt formula was altered"
    if len(lines[1].split())!=2 or lines[1].split()[0]!="space_group_symbol":
        raise ValueError("Malformed space group field")
    group = SpaceGroup(lines[1].split()[1])
    lt = lines[2].split()
    if len(lt)!=13 or [lt[i] for i in (0,1,3,5,7,9,11)] != ["lattice_parameters","a","b","c","alpha","beta","gamma"]:
        raise ValueError("Malformed lattice field")
    pars = [float(lt[i]) for i in (2,4,6,8,10,12)]
    if not np.isfinite(pars).all() or min(pars[:3])<=0 or any(not 0<a<180 for a in pars[3:]):
        raise ValueError("Invalid lattice parameters")
    lattice = Lattice.from_parameters(*pars)
    if not np.isfinite(lattice.matrix).all() or abs(lattice.volume)<1e-8:
        raise ValueError("Nonfinite or degenerate lattice")
    sites=[]
    for line in lines[3:]:
        row=line.split()
        if len(row)!=5 or not row[1].isdigit() or int(row[1])<=0:
            raise ValueError("Malformed atom row")
        Element(row[0]); point=np.asarray([float(v) for v in row[2:]])
        if not np.isfinite(point).all():raise ValueError("Nonfinite coordinate")
        sites.append((row[0],int(row[1]),point))
    def already(point,previous):
        # Original author's fractional-distance rule, including the first
        # representative before symmetry expansion.
        for q in previous:
            d=np.abs(point-q);d=np.where(d>.5,1-d,d)
            if np.linalg.norm(d)<.01:return True
        return False
    atom_pos={}
    for symbol,multiplicity,point in sites:
        if symbol not in atom_pos:atom_pos[symbol]=[point]
        elif already(point,atom_pos[symbol]):continue
        else:atom_pos[symbol].append(point)
        for op in group.symmetry_ops:
            p=op.operate(point)%1
            if not already(p,atom_pos[symbol]):atom_pos[symbol].append(p)
    species=[z for z,pts in atom_pos.items() for _ in pts]
    coords=[p.tolist() for pts in atom_pos.values() for p in pts]
    s=Structure(lattice,species,coords)
    requested_numbers=[int(z) for z,n in requested.items() for _ in range(int(n))]
    fidelity=normalized_counts(s.atomic_numbers)==normalized_counts(requested_numbers)
    result={"atomic_numbers":list(s.atomic_numbers),"frac_coords":s.frac_coords.tolist(),"lattice":s.lattice.matrix.tolist(),
        "declared_generated_space_group":group.symbol,"declared_orbit_multiplicities":[n for _,n,_ in sites],
        "composition_preserved":fidelity,"exact_cell_counts_preserved":Counter(s.atomic_numbers)==Counter(requested_numbers),
        "status":"generated" if fidelity else "stoichiometry_mismatch"}
    return s,result
