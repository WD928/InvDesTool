import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))

ROOT = __import__("os").getcwd()
import os

os.environ.update(WABDB_DIR="/tmp", TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD="1")
import common

common.init("s")
from symmcd.common.data_utils import get_spacegroup_binary_repr
import torch
import hydra
from omegaconf import OmegaConf

c = OmegaConf.load("weights/symmetric_cd/hparams.yaml")
c.data.datamodule.atom_marginals_path = os.path.abspath("extend16/retry/atom.alt")
c.data.datamodule.ss_marginals_path = os.path.abspath("extend16/retry/site.alt")
model = hydra.utils.instantiate(c.model, optim=c.optim, data=c.data, logging=c.logging, _recursive_=False)
os.chdir(ROOT)
state = torch.load("weights/symmetric_cd/model_state_dict.bin", map_location="cpu", weights_only=False)
print(list(state)[:4])
model.load_state_dict(state, strict=True)
print("loaded", get_spacegroup_binary_repr(62).shape)
import numpy as np
import json
from pathlib import Path
from torch_geometric.data import Data, Batch
from functools import lru_cache

encode = lru_cache(None)(get_spacegroup_binary_repr)
test = sys.argv[1] == "load"
stats = np.loadtxt("extend16/retry/stats.csv", dtype=int)
if not test:
    assert stats.shape == (27136, 2)
    dst = Path(sys.argv[1])
    dst.mkdir(exist_ok=True)
    f = (dst / "attempts.jsonl").open("x")
np.random.seed(SEED)
torch.manual_seed(SEED)
dev = "cpu" if test else "cuda"
model.eval().to(dev)
with torch.no_grad():
    for start in range(0, 1 if test else COUNT, 10):
        data = []
        for sg, n in [(62, 3)] if test else stats[np.random.randint(len(stats), size=min(10, COUNT - start))]:
            data.append(
                Data(
                    num_atoms=torch.LongTensor([int(n)]),
                    num_nodes=int(n),
                    spacegroup=int(sg),
                    sg_condition=encode(int(sg)),
                )
            )
        batch = Batch.from_data_list(data).to(dev)
        out, _ = model.sample(batch, step_lr=1e-5)
        j = 0
        counts = out["num_atoms"].tolist()
        assert len(counts) == len(out["lattices"]) and sum(counts) == len(out["atom_types"])
        for i in range(len(data)):
            row = dict(attempt_index=start + i, status="empty")
            if i < len(counts):
                m = counts[i]
                row.update(
                    status="generated",
                    atomic_numbers=(out["atom_types"][j : j + m].argmax(-1) + 1).tolist(),
                    frac_coords=out["frac_coords"][j : j + m].tolist(),
                    lattice=out["lattices"][i].tolist(),
                )
                j += m
            print(json.dumps(row, allow_nan=False), file=None if test else f, flush=True)
