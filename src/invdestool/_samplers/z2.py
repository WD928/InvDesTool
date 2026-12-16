import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
from pathlib import Path
import json
import random
from zatom2.cli import app

if sys.argv[1] == "check":
    sys.exit()
out = Path(sys.argv[1])
out.mkdir()
lengths = json.load(open("extend16/mp20_train_counts.json"))
rng = random.Random(SEED)
inputs = out / "mp20.json"
inputs.write_text(json.dumps({f"mp20_{i}": dict(contig=f"{rng.choice(lengths)}M") for i in range(COUNT)}))
ck = next(Path("weights/zatom/Zatom-2").rglob("epoch-9925.ckpt")).resolve()
sys.argv = [
    "zatom2",
    "design",
    f"inputs={inputs.resolve()}",
    f"out_dir={out.resolve()}",
    f"ckpt_path={ck}",
    "save_cifs=true",
    "diffusion_batch_size=1",
    "n_batches=1",
]
app()
