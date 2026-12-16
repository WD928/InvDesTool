import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Run the published CrystalGRW generation entry point."""
import argparse
import json
from pathlib import Path
import random
from types import SimpleNamespace

ROOT = Path.cwd()
SOURCE = ROOT / "sources/public_20261211/crystalgrw_194923a"
VARIANTS = {
    "base": ("pretrained_mp20_2024-09-24", None),
    "pointgroup": ("pretrained_mp20_cond_2024-12-01", "cpg_m-3m"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--batches", type=int, default=125)
    args = parser.parse_args()
    output = args.output.resolve()
    model_dir, label = VARIANTS[args.variant]
    checkpoint_dir = ROOT / "weights/crystalgrw" / model_dir
    (checkpoint,) = checkpoint_dir.glob("*.ckpt")
    output.mkdir()
    (output / checkpoint.name).symlink_to(checkpoint)
    sys.path.insert(0, str(SOURCE / "src"))
    sys.path.extend(str(ROOT / p) for p in ("deps/public_20261211", "deps/extension"))
    os.chdir(SOURCE)
    import numpy as np
    import torch
    from omegaconf import OmegaConf
    from pymatgen.core import Lattice
    from crystalgrw.cli.evaluate import run_eval

    config = OmegaConf.load(checkpoint_dir / "hparams.yaml")
    config.PROJECT_ROOT = str(SOURCE)
    config.output_dir = str(output)
    OmegaConf.save(config, output / "hparams.yaml")
    seed = SEED
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    # The verified 2024 checkpoints contain OmegaConf objects.
    os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
    run_eval(
        SimpleNamespace(
            model_path=str(output),
            tasks=["gen"],
            adaptive_timestep=1.0,
            step_lr=1e-4,
            min_sigma=0,
            save_traj=False,
            disable_bar=False,
            num_evals=1,
            num_batches_to_samples=args.batches,
            batch_size=COUNT,
            suffix="",
            force_num_atoms=False,
            force_atom_types=False,
            down_sample_traj_step=10,
            sample_num_atoms="random",
            labels=None,
            label_string=label,
            guidance_strength=0.5 if label else 1.0,
            load_data=False,
            dataset_path=None,
            save_xyz=False,
        )
    )
    data = torch.load(output / "gen_samples.pt", map_location="cpu", weights_only=False)
    counts = data["num_atoms"].reshape(-1).tolist()
    if len(counts) != args.batches * COUNT:
        raise ValueError(f"Unexpected attempt count {len(counts)}")
    numbers = data["atom_types"].reshape(-1).tolist()
    coords = data["frac_coords"].reshape(-1, 3).tolist()
    lengths = data["lengths"].reshape(-1, 3).tolist()
    angles = data["angles"].reshape(-1, 3).tolist()
    if len(numbers) != sum(counts) or len(coords) != len(numbers):
        raise ValueError("Unexpected atom count in the generated output")
    offset = 0
    with (output / "attempts.jsonl").open("x") as stream:
        for i, n in enumerate(counts):
            record = dict(attempt_index=i, num_atoms_input=n)
            if label:
                record["point_group_condition"] = label
            try:
                lattice = Lattice.from_parameters(*lengths[i], *angles[i])
                geometry = dict(
                    atomic_numbers=numbers[offset : offset + n],
                    frac_coords=coords[offset : offset + n],
                    lattice=lattice.matrix.tolist(),
                )
                line = json.dumps(dict(record, status="generated", **geometry), allow_nan=False)
            except (ValueError, TypeError, OverflowError) as error:
                line = json.dumps(dict(record, status="conversion_failed", reason=str(error)))
            stream.write(line + "\n")
            offset += n


if __name__ == "__main__":
    main()
