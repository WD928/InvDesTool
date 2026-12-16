import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
import json
import torch
from pathlib import Path

here = Path.cwd() / "extend16"
sys.path[:0] = [str(here / "lib"), str(here / "Crys_JEPA-main"), str(here.parent / "deps/public_20261211")]
os.chdir(here / "jepa")
from components.base.dataloader import CrystalDataset
from utils.utils import get_scaler_min_max, dict2namespace
from utils.config import parse_cfg

if sys.argv[1] == "prep":
    cfg = dict2namespace(parse_cfg("logs/base/mp_20/backup-config.yaml"))
    cfg.dataset.num_workers = 3
    data = CrystalDataset("base", "mp_20", cfg)
    get_scaler_min_max("base", "mp_20", data.data["scaled_matrix"])
else:
    out = Path(sys.argv[1])
    out.mkdir()
    torch.manual_seed(SEED)
    src = (
        (here / "Crys_JEPA-main/III_base_gen.py")
        .read_text()
        .replace("num = 400_000", f"num = {COUNT}")
        .replace("torch.load(ckpt)", 'torch.load(ckpt,map_location="cpu",weights_only=False)')
    )
    sys.argv = ["III_base_gen.py", "--dataset", "mp_20"]
    if "b = 1000" not in src or f"num = {COUNT}" not in src:
        raise ValueError("Unsupported Crys-JEPA source revision")
    src = src.replace("b = 1000", f"b = {COUNT}").replace(
        'os.path.join(args.log, "gen")', repr(str(out / "gen"))
    )
    scope = dict(__name__="__main__", __file__=str(here / "Crys_JEPA-main/III_base_gen.py"))
    exec(compile(src, "III_base_gen.py", "exec"), scope)
    gen_crys = scope["gen_crys"]
    with (out / "attempts.jsonl").open("x") as f:
        for i, g in enumerate(gen_crys):
            print(
                json.dumps(
                    dict(
                        attempt_index=i,
                        status="generated",
                        atomic_numbers=g["atom_types"].tolist(),
                        frac_coords=g["frac_coords"].tolist(),
                        lattice=g["matrices"].tolist(),
                    )
                ),
                file=f,
            )
    assert len(gen_crys) == COUNT
