"""Normalize native outputs inside the selected model environment."""

from collections import Counter
import gzip
import json
import re
import sys
from pathlib import Path


def rows(native, kind):
    if kind in ("ledger", "slices"):
        file = native / ("attempts.jsonl" if kind == "ledger" else "slices.jsonl")
        with file.open() as stream:
            for line in stream:
                yield json.loads(line)
    elif kind == "genes":
        with gzip.open(native / "genes.json.gz", "rt") as f:
            genes = json.load(f)
        if not isinstance(genes, list):
            raise ValueError("Expected an array of Wyckoff representations")
        for gene in genes:
            yield dict(status="wyckoff", gene=gene)
    elif kind == "mattergen":
        from ase.io import iread

        for atoms in iread(native / "generated_crystals.extxyz", index=":"):
            yield dict(
                status="generated",
                atomic_numbers=atoms.numbers.tolist(),
                lattice=atoms.cell.array.tolist(),
                frac_coords=atoms.get_scaled_positions().tolist(),
            )
    else:
        from pymatgen.core import Structure

        files = sorted(
            [*native.rglob("*.cif"), *native.rglob("*.cif.gz")], key=lambda path: re.sub(r"\d+", lambda m: m[0].zfill(12), str(path))
        )
        for f in files:
            try:
                if f.name.endswith(".cif.gz") and (f.parent / "mp20.json").exists():
                    from pymatgen.core import Lattice
                    with gzip.open(f,"rt") as stream:
                        lines=stream.read().splitlines()
                    cell={l.split()[0]:float(l.split()[1]) for l in lines if l.startswith("_cell.")}
                    lattice=Lattice.from_parameters(*(cell["_cell."+key] for key in ("length_a","length_b","length_c","angle_alpha","angle_beta","angle_gamma")))
                    fields=[l.strip() for l in lines if l.startswith("_atom_site.")]
                    sites=[l.split() for l in lines if l.startswith(("ATOM ","HETATM "))]
                    s=Structure(lattice,[r[fields.index("_atom_site.type_symbol")].title() for r in sites],
                        [[float(r[fields.index("_atom_site.fract_"+k)]) for k in "xyz"] for r in sites])
                else:
                    s = Structure.from_file(str(f))
                yield dict(
                    status="generated",
                    atomic_numbers=list(map(int, s.atomic_numbers)),
                    lattice=s.lattice.matrix.tolist(),
                    frac_coords=s.frac_coords.tolist(),
                )
            except ValueError as error:
                yield dict(status="conversion_failed", reason=str(error))


def collect(dest, export):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from invdestool._worker import validate_geometry, clean
    from invdestool._io import write_json

    plan = json.loads((dest / "request.json").read_text())
    records = []
    for i, row in enumerate(rows(dest / "native", plan["output"])):
        row["attempt_id"] = f"case_000000_{i:04d}"
        row["candidate_id"] = i
        if row["status"] == "generated":
            try:
                if plan["cases"]:
                    row["counts"] = dict(Counter(plan["cases"][0]["atomic_numbers_input"]))
                card = dict(task=plan["task"], family=plan["model"], inputs=dict(num_atoms=False))
                structure = validate_geometry(row, row, card)
                if export:
                    path = dest / "cifs" / (row["attempt_id"] + ".cif")
                    path.parent.mkdir(exist_ok=True)
                    structure.to(filename=str(path), fmt="cif")
                    row["cif_path"] = str(path.relative_to(dest))
            except (ValueError, KeyError, TypeError, OverflowError) as error:
                row.update(status="conversion_failed", reason=str(error))
        records.append(clean(row))
    write_json(dest / "attempts.json", records)
    if not records or (plan["planned_attempts"] is not None and len(records) != plan["planned_attempts"]):
        raise ValueError(f"Unexpected number of native results ({len(records)})")


if __name__ == "__main__":
    collect(Path(sys.argv[1]), bool(int(sys.argv[2])))
