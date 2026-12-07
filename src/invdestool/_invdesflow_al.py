"""Experimental inference bridge for InvDesFlow-AL checkpoint-compatible source."""
import argparse
import importlib
import os
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from invdestool._io import write_json
from invdestool.inputs import composition
from invdestool._worker import validate_geometry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("csp", "dng"))
    parser.add_argument("source", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("target")
    parser.add_argument("count", type=int)
    parser.add_argument("batch_size", type=int)
    parser.add_argument("seed", type=int)
    parser.add_argument("--step-lr", type=float, default=1e-5)
    args = parser.parse_args()

    os.environ["PROJECT_ROOT"] = str(args.source)
    sys.path.insert(0, str(args.source))
    import numpy as np
    import torch
    from torch_geometric.data import Batch, Data

    random.seed(args.seed)
    np.random.seed(args.seed % 2**32)
    torch.manual_seed(args.seed)
    module = "diffusion" if args.mode == "csp" else "diffusion_w_type"
    spec = importlib.import_module(f"diffcsp.pl_modules.{module}")
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    csp = args.mode == "csp"
    counts = composition(args.target) if csp else {}
    atomic_numbers = [int(z) for z, count in sorted(counts.items(), key=lambda item: int(item[0]))
                      for _ in range(count)]
    num_atoms = len(atomic_numbers) if csp else int(args.target)
    attempts = [dict(attempt_id=f"sample_{index:05d}", status="planned", num_atoms=num_atoms, counts=counts)
                for index in range(args.count)]
    ledger = args.output / "attempts.json"
    write_json(ledger, attempts)
    try:
        model = spec.CSPDiffusion.load_from_checkpoint(str(args.checkpoint), map_location="cpu", strict=True)
        model = model.eval().to(device)
        if model.keep_coords or model.keep_lattice:
            raise ValueError("This checkpoint requires reference geometry")
        for start in range(0, args.count, args.batch_size):
            selected = attempts[start:start + args.batch_size]
            data = {"num_atoms": num_atoms, "num_nodes": num_atoms}
            if csp:
                data["atom_types"] = torch.tensor(atomic_numbers, dtype=torch.long)
            batch = Batch.from_data_list([Data(**data) for _ in selected]).to(device)
            with torch.no_grad():
                generated, _ = model.sample(batch, step_lr=args.step_lr)
            lengths = generated["num_atoms"].reshape(-1).cpu().tolist()
            if lengths != [num_atoms] * len(selected):
                raise RuntimeError("Sampler returned unexpected candidate or atom counts")
            offset = 0
            for index, row in enumerate(selected):
                end = offset + lengths[index]
                value = {"atomic_numbers": generated["atom_types"][offset:end].reshape(-1).cpu().tolist(),
                         "frac_coords": generated["frac_coords"][offset:end].cpu().tolist(),
                         "lattice": generated["lattices"][index].cpu().tolist()}
                offset = end
                try:
                    structure = validate_geometry(value, row, dict(task=args.mode.upper(),
                                                  family="InvDesFlow-AL", inputs={"num_atoms": True}))
                    path = args.output / "cifs" / (row["attempt_id"] + ".cif")
                    path.parent.mkdir(exist_ok=True)
                    structure.to(filename=str(path), fmt="cif")
                    row.update(value, status="generated", cif_path=str(path.relative_to(args.output)))
                except (ValueError, OSError) as error:
                    row.update(status="conversion_failed", error=str(error))
            write_json(ledger, attempts)
    except Exception as error:
        for row in attempts:
            if row["status"] == "planned":
                row.update(status="runtime_unknown", error=str(error))
        write_json(ledger, attempts)
        raise


if __name__ == "__main__":
    main()
