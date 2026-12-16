import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
from common import init
from pathlib import Path

k = sys.argv[1]
init(k)
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
import torch
import numpy as np
import random
import json
from pymatgen.core import Lattice

torch.manual_seed(SEED)
np.random.seed(SEED)
random.seed(SEED)
test = len(sys.argv) == 2
device = "cpu" if test else "cuda"
if k == "a":
    from src.models.ldm_module import LatentDiffusionLitModule

    ck = "weights/adit/ldm.ckpt"
    h = torch.load(ck, map_location="cpu", weights_only=False, mmap=True)["hyper_parameters"]
    h["sampling"].data_dir = "extend16/retry/adata"
    model = LatentDiffusionLitModule.load_from_checkpoint(
        ck,
        autoencoder_ckpt="weights/adit/vae.ckpt",
        map_location="cpu",
        strict=True,
        sampling=h["sampling"],
        compile=False,
    )
elif k == "z":
    from zatom.models.zatom import Zatom

    ck = "weights/zatom/Zatom-1/zatom_1_joint_paper_weights.ckpt"
    c = torch.load(ck, map_location="cpu", weights_only=False, mmap=True)
    print(list(c)[:8])
    h = c["hyper_parameters"]
    print(h.keys(), h["sampling"])
    h["sampling"].data_dir = "extend16/retry/adata"
    for name, cfg in h["datasets"].items():
        cfg.proportion = float(name == "mp20")
    print(h["datasets"]["mp20"])
    h["compile"] = False
    model = Zatom(**h)
    model.load_state_dict(c["state_dict"], strict=True)
    del c
    model.num_nodes_bincount["mp20"] = torch.load(
        "extend16/retry/adata/mp_20/num_nodes_bincount.pt", map_location="cpu"
    )
    model.max_num_nodes = len(model.num_nodes_bincount["mp20"]) - 1
    if getattr(model.model, "jvp_attn", False):
        model.max_num_nodes = 1 << (max(model.max_num_nodes, 32) - 1).bit_length()
print("loaded", k)
model.eval().to(device)
if k == "a":
    model.interpolant.device = device
with torch.no_grad():
    for start in range(0, 1 if test else COUNT, 20):
        n = 1 if test else min(20, COUNT - start)
        out, batch, *_ = model.sample_and_decode(
            model.num_nodes_bincount["mp20"],
            model.spacegroups_bincount["mp20"],
            batch_size=n,
            cfg_scale=model.hparams.sampling.cfg_scale,
            dataset_idx=0,
        )
        print(out.keys(), batch["num_atoms"])
        j = 0
        if start == 0 and not test:
            dst = Path(sys.argv[2])
            dst.mkdir(exist_ok=True)
            f = (dst / "attempts.jsonl").open("x")
        for i, m in enumerate(batch["num_atoms"].tolist()):
            types = out["atom_types"][j : j + m]
            if k == "a":
                types = types.argmax(-1)
            types = types.clone()
            types[types == 0] = 1
            if k == "z":
                types[types == model.hparams.sampling.mask_token_index] = 1
            lengths = out["lengths" if k == "a" else "lengths_scaled"][i] * m ** (1 / 3)
            angles = torch.rad2deg(out["angles" if k == "a" else "angles_radians"][i])
            try:
                lat = Lattice.from_parameters(*lengths.tolist(), *angles.tolist())
                row = json.dumps(
                    dict(
                        attempt_index=start + i,
                        status="generated",
                        atomic_numbers=types.tolist(),
                        frac_coords=out["frac_coords"][j : j + m].tolist(),
                        lattice=lat.matrix.tolist(),
                    ),
                    allow_nan=False,
                )
            except ValueError:
                if test:
                    raise
                row = json.dumps(dict(attempt_index=start + i, status="invalid_structure"))
            print(row, file=None if test else f, flush=True)
            j += m
