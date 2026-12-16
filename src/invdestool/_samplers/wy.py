import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
from pathlib import Path

p = Path(sys.argv[1])
p.mkdir()

os.environ["WANDB_MODE"] = "disabled"
os.environ.setdefault("TORCH_COMPILE_DISABLE", "1")
# This pinned upstream JSON contains two incomplete prefixes followed by a
# complete processor. Only repair the known byte stream in the private staging area.
from hashlib import sha256
import json
model = Path("weights/wyformer").resolve()
processor = model / "wyckoff_processor.json"
blob = processor.read_bytes()
if sha256(blob).hexdigest() == "880c1593a18e6433802295cd261fa2a6689a09554f463f03fa4f8f3f969114f3":
    payload = blob[9788389:]
    if set(json.loads(payload)) != {"config","tokenisers","token_engineers"}:
        raise ValueError("Unexpected WyFormer processor schema")
    staged = Path.cwd() / "wyformer-local"
    staged.mkdir()
    for entry in model.iterdir():
        if entry != processor:
            (staged / entry.name).symlink_to(entry)
    (staged / processor.name).write_bytes(payload)
    model = staged
os.execv(
    sys.executable,
    [
        "python3",
        "-c",
        "from wyckoff_transformer.cli.generate import main;main()",
        str(p / "genes.json.gz"),
        "--model-path",
        str(model),
        "--device",
        "cuda",
        "--sampler-seed",
        str(SEED),
        "--initial-n-samples",
        str(COUNT),
        "--firm-n-samples",
        str(COUNT),
    ],
)
