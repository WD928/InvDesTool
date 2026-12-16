import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
import torch
from pathlib import Path

sys.path[:0] = ["extend16/mattergen-e-", "deps/crystalrepa", "extend16/lib"]
from mattergen.scripts.generate import main

torch.manual_seed(SEED)
name, conf, out = sys.argv[1:]
main(
    output_path=str(Path(out).resolve()),
    model_path=str(Path("weights/mattergen_e", name).resolve()),
    batch_size=1,
    num_batches=COUNT,
    checkpoint_epoch="last",
    sampling_config_path=str(Path("extend16/mattergen-e-/sampling_conf").resolve()),
    sampling_config_name=conf,
    record_trajectories=False,
)
