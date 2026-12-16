import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Evaluate the released CrystalReasoner model using only the input composition."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

import torch
from pymatgen.core import Composition, Element, Lattice, Structure

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "deps/plaid"))
from transformers import AutoModelForCausalLM, AutoTokenizer


def parse_structure(text):
    match = re.search(r"<CIF>(.*?)</CIF>", text, re.DOTALL)
    if match is None:
        raise ValueError("Missing the CIF block")
    block = match.group(1)
    if block.lstrip().startswith("data_"):
        return Structure.from_str(block, fmt="cif", primitive=False)
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    if lines and not re.fullmatch(r"[-+0-9.eE\s]+", lines[0]):
        lines.pop(0)
    if len(lines) < 3:
        raise ValueError("Incomplete lattice or sites")
    lengths, angles = ([float(x) for x in line.split()] for line in lines[:2])
    lattice = Lattice.from_parameters(*lengths, *angles)
    sites = [line.split() for line in lines[2:]]
    coordinates = [[float(x) for x in site[2:5]] for site in sites]
    if not all(len(row) == 3 and all(math.isfinite(x) for x in row) for row in coordinates):
        raise ValueError("Invalid site coordinates")
    return Structure(lattice, [site[0] for site in sites], coordinates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    weights = ROOT / "weights/crystalreasoner"
    tokenizer = AutoTokenizer.from_pretrained(weights, local_files_only=True)
    model = (
        AutoModelForCausalLM.from_pretrained(weights, torch_dtype=torch.bfloat16, local_files_only=True)
        .cuda()
        .eval()
    )
    requests = json.loads((ROOT / "cases.json").read_text())
    torch.manual_seed(SEED)
    args.output.mkdir()
    with (args.output / "attempts.jsonl").open("x") as ledger, torch.inference_mode():
        for request in requests:
            numbers = request["atomic_numbers_input"]
            counts = Counter(Element.from_Z(number).symbol for number in numbers)
            formula = Composition(counts).formula.replace(" ", "")
            prompt = (
                f"Below is a description of a bulk material. The chemical formula is {formula}. "
                "Generate a description of the lengths and angles of the lattice vectors "
                "and then the element type and coordinates for each atom within the lattice:"
            )
            messages = [{"role": "user", "content": prompt}]
            text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            encoded = tokenizer(text, return_tensors="pt").to(model.device)
            for first in range(0, COUNT, 4):
                outputs = model.generate(
                    **encoded,
                    max_new_tokens=2048,
                    do_sample=True,
                    temperature=0.8,
                    top_p=0.95,
                    num_return_sequences=min(4, COUNT - first),
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )
                for i, sequence in enumerate(outputs, first):
                    raw = tokenizer.decode(sequence[encoded.input_ids.shape[1] :])
                    row = dict(
                        request,
                        attempt_index=i,
                        candidate_id=i,
                        raw=raw,
                        attempt_id=f"{request['case_id']}_{i:02d}",
                    )
                    try:
                        structure = parse_structure(raw)
                        same_composition = Counter(structure.atomic_numbers) == Counter(numbers)
                        row.update(
                            status="generated" if same_composition else "composition_mismatch",
                            atomic_numbers=structure.atomic_numbers,
                            frac_coords=structure.frac_coords.tolist(),
                            lattice=structure.lattice.matrix.tolist(),
                        )
                    except (ValueError, IndexError, TypeError, KeyError, AttributeError) as error:
                        row.update(status="invalid_structure", reason=str(error))
                    ledger.write(json.dumps(row) + "\n")
            ledger.flush()


if __name__ == "__main__":
    main()
