import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Run UniGenX on composition-only MP-20 inputs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

ROOT = Path.cwd()
SOURCE = ROOT / "sources/public_20261211/unigenx"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=("unified", "csp"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    from pymatgen.core import Element

    args.output.mkdir()
    inputs = json.loads((ROOT / "cases.json").read_text())
    requests = args.output / "requests.jsonl"
    predictions = args.output / "predictions.jsonl"
    with requests.open("x") as stream:
        for index, row in enumerate(inputs):
            counts = Counter(row["atomic_numbers_input"])
            elements = [Element.from_Z(z).symbol for z in sorted(counts) for _ in range(counts[z])]
            formula = " ".join(f"{Element.from_Z(z).symbol}{n}" for z, n in sorted(counts.items()))
            for attempt in range(COUNT):
                record = dict(
                    id=index * COUNT + attempt,
                    formula=formula,
                    material_id=row["material_id"],
                    sites=[dict(element=s) for s in elements],
                )
                stream.write(json.dumps(record) + "\n")
    target, dictionary = (
        ("uni_mat", "dict_uni.txt") if args.variant == "unified" else ("material", "dict_mat.txt")
    )
    subprocess.run(
        [
            sys.executable,
            "-Bu",
            "-c",
            """import sys, runpy
from unigenx.utils import checkpoint
# Older checkpoints carry optional training arguments. Python's deepcopy
# probes special methods that the upstream placeholder resolves to None.
if hasattr(checkpoint, '_PlaceholderArgs'):
    cls = checkpoint._PlaceholderArgs
    original = cls.__getattr__
    def lookup(self, key):
        if key.startswith('__'):
            raise AttributeError(key)
        return original(self, key)
    cls.__getattr__ = lookup
sys.argv.pop(0)
runpy.run_path(sys.argv[0],run_name='__main__')
""",
            str(SOURCE / "unigenx_infer.py"),
            "--dict_path",
            str(SOURCE / "unigenx/data" / dictionary),
            "--loadcheck_path",
            str(ROOT / "weights/unigenx" / f"{args.variant}_mp20.pt"),
            "--seed",
            str(SEED),
            "--tokenizer",
            "num",
            "--infer",
            "--infer_batch_size",
            "16",
            "--input_file",
            str(requests),
            "--output_file",
            str(predictions),
            "--no_space_group",
            "--target",
            target,
            "--diff_steps",
            "200",
        ],
        cwd=SOURCE,
        env=os.environ.copy(),
        check=True,
    )
    if not predictions.is_file():
        raise RuntimeError("UniGenX did not write predictions")
    with predictions.open() as generated, (args.output / "attempts.jsonl").open("x") as ledger:
        for record_id in range(len(inputs) * COUNT):
            line = generated.readline()
            if not line:
                raise RuntimeError(f"UniGenX stopped after {record_id} predictions")
            raw = json.loads(line)
            if raw["id"] != record_id:
                raise ValueError(f"Unexpected prediction ID for attempt {record_id}")
            attempt = record_id % COUNT
            row = dict(inputs[record_id // COUNT], attempt_index=attempt, candidate_id=attempt)
            row["attempt_id"] = f"{row['case_id']}_{attempt:02}"
            prediction = raw["prediction"]
            lattice, coords = prediction["lattice"], prediction["coordinates"]
            if len(lattice) == 3 and len(coords) == len(row["atomic_numbers_input"]):
                row.update(
                    status="generated",
                    lattice=lattice,
                    frac_coords=coords,
                    atomic_numbers=[Element(site["element"]).Z for site in raw["sites"]],
                )
            else:
                row["status"] = "conversion_failed"
            ledger.write(json.dumps(row) + "\n")
        if generated.readline():
            raise ValueError("UniGenX produced extra predictions")


if __name__ == "__main__":
    main()
