import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
from pathlib import Path
import json
import torch
import numpy as np

np.random.seed(SEED)
sys.path.insert(0, "extend16/DiffCrysGen")
from diffcrysgen.sampler import generate_samples
from diffcrysgen.invert_pcr import InvertPCR

torch.manual_seed(SEED)
out = Path(sys.argv[1])
out.mkdir()
n = COUNT
a = generate_samples(n, n, "weights/diffcrysgen/sdm.pt")
np.save(out / "ircr.npy", a)
with (out / "attempts.jsonl").open("x") as f:
    for i, x in enumerate(a):
        try:
            s = InvertPCR(x, 94, 20).get_atoms_object()
            row = dict(
                atomic_numbers=s.get_atomic_numbers().tolist(),
                frac_coords=s.get_scaled_positions().tolist(),
                lattice=s.cell.array.tolist(),
                status="generated",
            )
        except Exception as e:
            row = dict(status="invalid_structure", reason=str(e))
        print(json.dumps(dict(row, attempt_index=i)), file=f)
