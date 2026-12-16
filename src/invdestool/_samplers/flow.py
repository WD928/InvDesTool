import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
import json
import torch
import random
from pathlib import Path

sys.path[:0] = [
    "extend16/flowmm/src",
    "extend16/lib",
    "extend16/riemannian-fm",
    "extend16/Zatom",
    "extend16/Zatom/forks/flowmm/remote/diffcsp_official",
    "deps/public_20261211",
    "deps/plaid",
]
from flowmm.model.eval_utils import register_omega_conf_resolvers
from flowmm.model.model_pl import MaterialsRFMLitModule
from omegaconf import OmegaConf
from torch_geometric.data import Data

register_omega_conf_resolvers()
cfg = OmegaConf.load("weights/flowmm_essflow/.hydra/config.yaml")
m = MaterialsRFMLitModule(cfg)
m.load_state_dict(
    torch.load("weights/flowmm_essflow/checkpoints/flowmm_mp20.ckpt", map_location="cpu", weights_only=False)[
        "state_dict"
    ]
)
check = sys.argv[1] == "check"
dev = "cpu" if check else "cuda"
m = m.eval().to(dev)
torch.manual_seed(SEED)
lengths = json.load(open("extend16/mp20_train_counts.json"))
counts = random.Random(SEED).choices(lengths, k=2 if check else COUNT)
if not check:
    Path(sys.argv[1]).mkdir()
with torch.no_grad(), open("/dev/null" if check else Path(sys.argv[1]) / "attempts.jsonl", "w") as f:
    for j in range(0, len(counts), 50):
        n = torch.tensor(counts[j : j + 50], device=dev)
        b = Data(batch=torch.repeat_interleave(torch.arange(len(n), device=dev), n), num_atoms=n)
        o = m.compute_generation(b, num_steps=2 if check else cfg.integrate.num_steps)
        print([(k, v.shape) for k, v in o.items() if torch.is_tensor(v)])
        a = 0
        for i, num in enumerate(n.tolist()):
            z = o["atom_types"][a : a + num]
            from flowmm.rfm.manifolds.analog_bits import analog_bits_to_int

            z = analog_bits_to_int(z.cpu()) + 1
            assert z.ndim == 1
            print(
                json.dumps(
                    dict(
                        attempt_index=i + j,
                        atomic_numbers=z.tolist(),
                        frac_coords=o["frac_coords"][a : a + num].tolist(),
                        lattice=o["lattices"][i].tolist(),
                        status="generated",
                    )
                ),
                file=f,
            )
            a += num
        f.flush()
