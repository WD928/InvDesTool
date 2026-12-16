import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Run the verified native DNG samplers with an explicit attempt budget."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd()
PYTHON = sys.executable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("orbitol", "crystalrepa", "matinvent_mattergen_base"))
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--batch-size", type=int, default=1)
    repa_dir = ROOT / "weights/crystalrepa/mattergen"
    parser.add_argument(
        "--variant",
        choices=sorted(p.name for p in repa_dir.iterdir() if p.is_dir()) if repa_dir.exists() else [],
    )
    parser.add_argument("--baseline", action="store_true", help="Use the paired CrystalREPA baseline")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--padded", action="store_true", help="Use eager padded Orbitol sampling")
    args = parser.parse_args()
    if args.count < 1 or args.batch_size < 1 or args.count % args.batch_size or not 0 <= args.seed < 2**32:
        parser.error("Use a positive count divisible by batch size and a 32-bit seed")
    if (args.baseline or args.variant) and args.model != "crystalrepa":
        parser.error("--baseline and --variant apply to CrystalREPA")
    if args.baseline and args.variant:
        parser.error("Select one CrystalREPA variant")

    out = args.out.resolve()
    source = ROOT / "sources" / ("orbitol" if args.model == "orbitol" else "crystalrepa")
    weights = ROOT / "weights" / args.model
    env = dict(os.environ, OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", HF_HUB_OFFLINE="1")
    if args.cpu:
        env["CUDA_VISIBLE_DEVICES"] = ""
        env["TORCH_COMPILE_DISABLE"] = "1"
    elif not env.get("CUDA_VISIBLE_DEVICES"):
        parser.error("Set CUDA_VISIBLE_DEVICES to an allocated GPU, or pass --cpu")

    if args.model == "orbitol":
        env["ORBITOL_DATA_HOME"] = str(weights)
        command = [
            str(PYTHON),
            "-B",
            "-u",
            "-m",
            "orbitol.sample",
            str(weights / "checkpoints/mp20_x_postper_2500k/step_1500000.pt"),
            "--out",
            str(out / "samples.pt"),
            "--cif-dir",
            str(out / "cifs"),
            "--n",
            str(args.count),
            "--chunk",
            str(args.batch_size),
            "--seed",
            str(args.seed),
            "--device",
            "cpu" if args.cpu else "cuda",
            "--sample-num-steps",
            "25",
            "--S-churn",
            "10",
            "--sigma-min",
            "0.01",
            "--sigma-max",
            "3",
            "--compile-trunk",
            "none",
        ]
        if args.cpu or args.padded:
            env["TORCH_COMPILE_DISABLE"] = "1"
            command.extend(["--sample-token-budget", "0"])
        subprocess.run([str(PYTHON), "-B", "-m", "orbitol.core"], cwd=source, env=env, check=True)
    else:
        variant = args.variant or ("baseline" if args.baseline else "dpa_3_1_3m")
        model_path = weights / "mattergen" / variant
        checkpoint, epoch = "checkpoints/epoch=1899.ckpt", "1899"
        if args.model == "matinvent_mattergen_base":
            model_path = ROOT / "weights/matinvent/zenodo_22770457/mattergen_base"
            checkpoint, epoch = "last.ckpt", "last"
        if not (model_path / checkpoint).is_file():
            parser.error(f"Missing checkpoint in {model_path}")
        command = [
            str(PYTHON),
            "-B",
            "-c",
            (
                "import random,runpy,sys; from pathlib import Path; import numpy as np; import torch; "
                "deps,seed=sys.argv[1:3]; sys.path.insert(0,deps); seed=int(seed); "
                "random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); "
                'sys.argv=sys.argv[3:]; runpy.run_path(sys.argv[0],run_name="__main__")'
            ),
            str(ROOT / "deps/crystalrepa"),
            str(args.seed),
            str(source / "scripts/mattergen.py"),
            "generate",
            f"--model_path={model_path}",
            f"--checkpoint_epoch={epoch}",
            f"--output_path={out}",
            f"--batch_size={args.batch_size}",
            f"--num_batches={args.count // args.batch_size}",
            "--record_trajectories=False",
        ]
    receipt = {
        "model": args.model,
        "attempt_budget": args.count,
        "seed": args.seed,
        "batch_size": args.batch_size,
        "device": "cpu" if args.cpu else "cuda",
        "command": command,
    }
    out.mkdir(parents=True, exist_ok=False)
    (out / "request.json").write_text(json.dumps(receipt, indent=2) + "\n")
    with (out / "generation.log").open("xb") as log:
        subprocess.run(command, cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)


if __name__ == "__main__":
    main()
