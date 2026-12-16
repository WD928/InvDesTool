import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Sample the released CrystaLLM-pi model with composition-only CSP or DNG prompts."""

import argparse
from collections import Counter
import json
from pathlib import Path
import warnings

import torch
from pymatgen.core.operations import SymmOp

if not hasattr(SymmOp, "as_xyz_str"):
    SymmOp.as_xyz_str = SymmOp.as_xyz_string
from pymatgen.core import Element
from pymatgen.core.composition import Composition
from transformers import AutoModelForCausalLM

ROOT = Path.cwd()
SOURCE = ROOT / "sources/public_20261211/crystallm_pi"
sys.path[:0] = [str(SOURCE), str(SOURCE / "_utils"), str(ROOT / "deps/public_20261211")]
from processing import cif_parser, extract_space_group_symbol, replace_symmetry_operators
from _tokenizer import CustomCIFTokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("track", choices=["csp", "dng"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--weights", type=Path, required=True)
    args = parser.parse_args()
    weights = args.weights.resolve()
    model = AutoModelForCausalLM.from_pretrained(str(weights), local_files_only=True).eval()
    tokenizer_dir = weights if (weights / "vocabulary.json").is_file() else SOURCE / "_utils/HF-cif-tokenizer"
    tokenizer = CustomCIFTokenizer.from_pretrained(
        str(tokenizer_dir),
        max_vocab_size=model.config.vocab_size,
    )
    requests = json.loads((ROOT / "cases.json").read_text())
    if args.validate:
        assert len(requests) == 32 and tokenizer.vocab_size == model.config.vocab_size
        encoded = tokenizer("<bos>\ndata_[Na1 Cl1]\n", return_tensors="pt")
        with torch.inference_mode():
            assert model(**encoded).logits.shape[-1] == model.config.vocab_size
        return

    torch.manual_seed(SEED)
    model.to("cpu" if args.cpu else "cuda")
    if args.track == "dng":
        requests = [{"material_id": None, "atomic_numbers_input": []}] * COUNT
    if args.limit is not None:
        requests = requests[: args.limit]
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "attempts.jsonl").open("x") as ledger, torch.inference_mode():
        for request_id, request in enumerate(requests):
            numbers = request["atomic_numbers_input"]
            counts = Counter(Element.from_Z(z).symbol for z in numbers)
            formula = Composition(counts).formula.replace(" ", "") if counts else None
            prompt = "<bos>\ndata_[" + (formula + "]\n" if formula else "")
            encoded = tokenizer(prompt, return_tensors="pt").to(model.device)
            outputs = model.generate(
                input_ids=encoded.input_ids,
                do_sample=True,
                temperature=1.0,
                top_k=50,
                eos_token_id=tokenizer.eos_token_id,
                pad_token_id=tokenizer.pad_token_id,
                num_return_sequences=1 if args.track == "dng" else COUNT,
                max_length=model.config.n_positions,
            )
            for attempt_id, sequence in enumerate(outputs):
                raw = tokenizer.decode(sequence, skip_special_tokens=False)
                stop_indices = (sequence == tokenizer.eos_token_id).nonzero(as_tuple=True)[0]
                if stop_indices.numel():
                    sequence = sequence[: int(stop_indices[0])]
                cif = tokenizer.decode(sequence, skip_special_tokens=True).strip()
                row = dict(request, request_index=request_id, attempt_index=attempt_id, raw=raw)
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        if "_symmetry_space_group_name_H-M" not in cif:
                            raise ValueError("Missing the space-group field")
                        space_group = extract_space_group_symbol(cif)
                        if space_group not in ("P 1", "P1"):
                            cif = replace_symmetry_operators(cif, space_group)
                        structure = cif_parser(cif).get_structures(primitive=False)[0]
                    if not structure.is_ordered:
                        raise ValueError("CIF has partial site occupancy")
                    actual = Counter(structure.atomic_numbers)
                    row.update(
                        status="generated"
                        if not numbers or actual == Counter(numbers)
                        else "composition_mismatch",
                        atomic_numbers=structure.atomic_numbers,
                        frac_coords=structure.frac_coords.tolist(),
                        lattice=structure.lattice.matrix.tolist(),
                    )
                except (ValueError, TypeError, AttributeError, KeyError, IndexError) as error:
                    row.update(status="invalid_cif", reason=str(error))
                ledger.write(json.dumps(row) + "\n")
            ledger.flush()


if __name__ == "__main__":
    main()
