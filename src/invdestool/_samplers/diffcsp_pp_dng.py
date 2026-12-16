import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Sample DiffCSP++ DNG from training-set symmetry templates."""

import argparse
import json
from pathlib import Path

ROOT = Path.cwd()
SOURCE = ROOT / "sources/queued_20261211/diffcsp_pp"
VARIANTS = {
    "mp_gen": ("MP-20", 5e-6),
    "perov_gen": ("Perov-5", 1e-6),
    "carbon_gen": ("Carbon-24", 1e-5),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ.update(
        PROJECT_ROOT=str(SOURCE),
        HYDRA_JOBS=str(args.output),
        WANDB_DIR=str(args.output),
        USE_WANDB_LOGGING="0",
        TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD="1",
    )
    sys.path[:0] = [str(SOURCE), str(SOURCE / "scripts"), str(ROOT / "deps/public_20261211")]
    sys.path.append(str(ROOT / "deps/extension"))
    os.chdir(SOURCE)

    import hydra
    import numpy as np
    import torch
    from pymatgen.analysis.graphs import StructureGraph
    from torch_geometric.data import Batch
    from eval_utils import load_model

    if not hasattr(StructureGraph, "from_local_env_strategy"):
        StructureGraph.from_local_env_strategy = StructureGraph.with_local_env_strategy

    dataset, step_lr = VARIANTS[args.variant]
    model, _, settings = load_model(ROOT / "weights/diffcsp_pp" / args.variant)
    torch.manual_seed(args.seed)
    learning_split = settings.data.datamodule.datasets.train
    training = hydra.utils.instantiate(
        learning_split,
        path=str(ROOT / "weights/miad/datasets" / dataset / "train.csv"),
        preprocess_workers=int(os.getenv("INVDESTOOL_PREPROCESS_WORKERS", "4")),
        save_path=str(args.output / "train_symmetry.pt"),
    )
    if not len(training):
        raise RuntimeError(f"No symmetry templates could be prepared for {dataset}")
    templates = np.random.RandomState(args.seed).choice(len(training), args.count)
    model = model.cuda().eval()
    print(f"{args.variant}: {len(training)} training templates, {args.count} attempts", flush=True)
    with (args.output / "attempts.jsonl").open("x") as ledger, torch.no_grad():
        for start in range(0, args.count, 8):
            selected = templates[start : start + 8]
            graphs = Batch.from_data_list([training[int(i)] for i in selected]).cuda()
            generated, _ = model.sample(graphs, step_lr=step_lr)
            counts = generated["num_atoms"].cpu().tolist()
            assert len(counts) == len(selected)
            values = {key: generated[key].cpu().numpy() for key in ("atom_types", "frac_coords", "lattices")}
            offset = 0
            for position, (n, template) in enumerate(zip(counts, selected)):
                coords = values["frac_coords"][offset : offset + n]
                numbers = values["atom_types"][offset : offset + n]
                lattice = values["lattices"][position]
                row = dict(
                    attempt_index=start + position,
                    num_atoms_input=n,
                    template_id=str(training.cached_data[int(template)]["mp_id"]),
                )
                if (
                    np.isfinite(coords).all()
                    and np.isfinite(lattice).all()
                    and abs(np.linalg.det(lattice)) > 1e-8
                    and ((numbers > 0) & (numbers <= 118)).all()
                ):
                    row.update(
                        status="generated",
                        atomic_numbers=numbers.tolist(),
                        frac_coords=coords.tolist(),
                        lattice=lattice.tolist(),
                    )
                else:
                    row["status"] = "conversion_failed"
                ledger.write(json.dumps(row, allow_nan=False) + "\n")
                offset += n
            ledger.flush()


if __name__ == "__main__":
    main()
