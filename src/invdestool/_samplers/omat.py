import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
import torch
import yaml
import importlib
import json
import gzip
import csv
import types
from pathlib import Path

sys.path[:0] = ["extend16/OMatGRPO-main", "extend16/lib", "deps/plaid", "deps/public_20261211"]
from scripts.eval.generate import generate_chunk
from omg.grpo.checkpoints import load_policy_weights


def construct(x):
    if isinstance(x, str) and x.startswith("omg."):
        x = dict(class_path=x)
    if isinstance(x, list):
        return list(map(construct, x))
    if not isinstance(x, dict) or "class_path" not in x:
        return x
    mod, cls = x["class_path"].rsplit(".", 1)
    return getattr(importlib.import_module(mod), cls)(
        **{k: construct(v) for k, v in x.get("init_args", {}).items()}
    )


conf = yaml.safe_load(open("extend16/OMatGRPO-main/configs/prior/train.yaml"))["model"]
si, sampler, m = [construct(conf[k]) for k in ["si", "sampler", "model"]]
si._integration_time_steps = 64
si._stochastic_interpolants[0]._noise = 0.0
if si._stochastic_interpolants[0].uses_masked_species():
    m.enable_masked_species()
print(load_policy_weights(m, "weights/omatgrpo/models/canonical/final_model.safetensors"))
from pymatgen.core import Structure
import warnings

warnings.filterwarnings("ignore")
out = Path(sys.argv[1])
check = str(out) == "check"
device = "cpu" if check else "cuda"
m = m.eval().to(device)
with gzip.open("weights/crys_jepa/data/base/mp_20/val.csv.gz", "rt") as f:
    import itertools

    counts = [
        len(Structure.from_str(r["cif"], fmt="cif"))
        for r in itertools.islice(csv.DictReader(f), 2 if check else COUNT)
    ]
if not check:
    out.mkdir()
with open("/dev/null" if check else out / "attempts.jsonl", "w") as f:
    for k in range(0, len(counts), 100):
        b = types.SimpleNamespace(
            pos=torch.empty(0), cell=torch.empty(0), n_atoms=torch.tensor(counts[k : k + 100], device=device)
        )
        g = generate_chunk(si, sampler, m, b, SEED, k // 100, device).cpu()
        a = 0
        for i, n in enumerate(g.n_atoms.tolist()):
            z = g.species[a : a + n].long().tolist()
            print(
                json.dumps(
                    dict(
                        status="generated" if min(z) > 0 else "invalid_species",
                        attempt_index=k + i,
                        atomic_numbers=z,
                        lattice=g.cell[i].tolist(),
                        frac_coords=g.pos[a : a + n].tolist(),
                    )
                ),
                file=f,
            )
            a += n
        f.flush()
print(len(counts))
