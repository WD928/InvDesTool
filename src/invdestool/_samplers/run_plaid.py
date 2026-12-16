import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Run PLaID++ native DNG and retain every generation attempt."""

import argparse
import json
import random
import runpy
from pathlib import Path


ROOT = Path.cwd()
PROMPT = (
    "Below is a description of a bulk material. "
    "Generate a description of the lengths and angles of the lattice vectors "
    "and then the element type and coordinates for each atom within the lattice:\n"
)
SAMPLING = {"max_new_tokens": 500, "temperature": 0.9, "top_p": 0.9}


def load_wyckoff_parser():
    from pymatgen.core.operations import SymmOp
    from pyxtal.crystal import random_crystal

    if not hasattr(SymmOp, "from_xyz_str"):
        SymmOp.from_xyz_str = staticmethod(SymmOp.from_xyz_string)
        SymmOp.as_xyz_str = SymmOp.as_xyz_string

    # PyXtal 1.0.6 accepts (label, x, y, z) in set_sites, but its preceding
    # multiplicity check expects labels. Normalize only the check's input.
    check = random_crystal._check_consistency

    def check_sites(self, sites, num_ions):
        labels = [site[0] if isinstance(site, tuple) else site for site in sites]
        return check(self, labels, num_ions)

    random_crystal._check_consistency = check_sites
    return runpy.run_path(str(ROOT / "sources/plaid_model"))["parse_fn_wyckoff"]


def parse_attempt(parse_wyckoff, continuation):
    from pymatgen.core import Structure

    material = continuation.replace("<crystal>\n", "").replace("\n</crystal>", "")
    cif = parse_wyckoff(material)
    structure = Structure.from_str(cif, fmt="cif")
    return {
        "status": "generated",
        "atomic_numbers": list(structure.atomic_numbers),
        "frac_coords": structure.frac_coords.tolist(),
        "lattice": structure.lattice.matrix.tolist(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.count < 1 or args.batch_size < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use a positive count and batch size and a 32-bit seed")

    base = ROOT / "weights/qwen2_5_7b"
    plaid = ROOT / "weights/plaid"
    manifests = json.loads((ROOT / "qwen_assets.json").read_text())
    missing = [item["name"] for item in manifests if not (ROOT / "weights" / item["name"]).is_file()]
    if missing:
        parser.error(f"Incomplete local Qwen base: {', '.join(missing)}")
    if not os.environ.get("CUDA_VISIBLE_DEVICES"):
        parser.error("Set CUDA_VISIBLE_DEVICES to an allocated GPU")

    sys.path[:0] = [str(ROOT / "deps/plaid_peft"), str(ROOT / "deps/plaid")]
    import numpy as np
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
        parser.error("PLaID++ needs exactly one visible CUDA GPU")
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    parse_wyckoff = load_wyckoff_parser()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    request = {
        "model": "plaid_pp_mp20",
        "track": "native DNG",
        "attempt_budget": args.count,
        "seed": args.seed,
        "batch_size": args.batch_size,
        "prompt": PROMPT,
        "sampling": SAMPLING,
        "base": str(base),
        "adapter": str(plaid / "train_dpo"),
    }
    (out / "request.json").write_text(json.dumps(request, indent=2) + "\n")
    tokenizer = AutoTokenizer.from_pretrained(plaid, use_fast=False, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        base,
        device_map={"": 0},
        torch_dtype=torch.bfloat16,
        local_files_only=True,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True),
    )
    model.resize_token_embeddings(len(tokenizer))
    model = PeftModel.from_pretrained(model, plaid / "train_dpo", local_files_only=True)
    model.eval()

    with (out / "attempts.jsonl").open("x") as output, torch.inference_mode():
        for start in range(0, args.count, args.batch_size):
            size = min(args.batch_size, args.count - start)
            batch = tokenizer([PROMPT] * size, return_tensors="pt").to("cuda:0")
            ids = model.generate(**batch, do_sample=True, **SAMPLING)
            continuations = tokenizer.batch_decode(
                ids[:, batch.input_ids.shape[1] :],
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False,
            )
            if len(continuations) != size:
                raise RuntimeError("PLaID++ returned a different number of attempts")
            for index, continuation in enumerate(continuations, start):
                row = {
                    "attempt_id": f"plaid_pp_mp20_{index:05d}",
                    "attempt_index": index,
                    "num_atoms_input": None,
                    "continuation": continuation,
                }
                try:
                    row.update(parse_attempt(parse_wyckoff, continuation))
                except Exception as error:
                    row.update(status="conversion_failed", error_type=type(error).__name__, error=str(error))
                output.write(json.dumps(row) + "\n")
            output.flush()


if __name__ == "__main__":
    main()
