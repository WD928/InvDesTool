import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Run the upstream SGEquiDiff sampler and preserve each attempted candidate."""
import argparse
import json
from pathlib import Path
import runpy

ROOT = Path.cwd()
SOURCE = ROOT / "sources/public_20261211/sgequidiff_min"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("mp_20", "mpts_52"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--count", type=int, default=1000)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir()
    checkpoint = ROOT / "weights/sgequidiff/checkpoints" / args.dataset
    for asset in checkpoint.iterdir():
        (output / asset.name).symlink_to(asset)
    sys.path.insert(0, str(SOURCE / "src"))
    sys.path.extend(str(ROOT / rel) for rel in ("deps/extension", "deps/public_20261211"))
    os.chdir(SOURCE)
    os.environ["PROJECT_ROOT"] = str(SOURCE)
    os.environ["WANDB_MODE"] = "offline"
    import torch
    from model.diffusion.diffusion_model import NoiseScheduler

    torch.manual_seed(SEED)
    state = torch.load(checkpoint / "best_diffusion_snapshot.pt", map_location="cpu", weights_only=True)
    sigma_norms = state["noise_scheduler.sigma_norms"][..., 1:]

    def checkpoint_sigma_norms(self, sigmas, num_monte_carlo_samples):
        if sigma_norms.shape[-1] != sigmas.numel():
            raise ValueError("Checkpoint sigma normalization has a different number of timesteps")
        return sigma_norms.to(sigmas)

    NoiseScheduler._sigma_norm_asu_wrapped = checkpoint_sigma_norms
    entry = SOURCE / "scripts/generate_crystals.py"
    sys.argv = [
        str(entry),
        "--ckpt_dir",
        str(output),
        "--num_samples",
        str(args.count),
        "--batch_size",
        "16",
        "--load_best_submodules",
    ]
    runpy.run_path(str(entry), run_name="__main__")

    from utils.data_utils import asu_to_pymatgen_structure, unpack

    (raw,) = output.glob("*.npz")
    crystals = unpack(raw)
    if len(crystals) != args.count:
        raise ValueError(f"Expected {args.count} structures, received {len(crystals)}")
    with (output / "attempts.jsonl").open("x") as stream:
        for index, crystal in enumerate(crystals):
            row = dict(attempt_index=index, num_atoms_input=int(crystal.num_atoms))
            try:
                structure = asu_to_pymatgen_structure(crystal)
                row.update(
                    status="generated",
                    atomic_numbers=list(structure.atomic_numbers),
                    frac_coords=structure.frac_coords.tolist(),
                    lattice=structure.lattice.matrix.tolist(),
                )
                record = json.dumps(row, allow_nan=False)
            except (TypeError, ValueError, OverflowError) as error:
                record = json.dumps(
                    dict(
                        attempt_index=index,
                        num_atoms_input=int(crystal.num_atoms),
                        status="conversion_failed",
                        reason=str(error),
                    )
                )
            stream.write(record + "\n")


if __name__ == "__main__":
    main()
