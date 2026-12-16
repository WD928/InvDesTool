import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
from common import init
from pathlib import Path

init("l")
os.environ.update(HF_HUB_OFFLINE="1", TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD="1", WANDB_MODE="disabled")
a = Path("sources/public_20261211/alm/src/alm").resolve()
sys.path[:0] = [str(a / x) for x in ["", "utils", "eval/lib", "inference", "train"]] + [
    str(next(Path("extend16/retry").glob("mattergen-*")).resolve())
]
sys.modules["wandb"] = None
import torch
import generate_stage3 as g

print("imported")
import json
import functools
import loader

torch.manual_seed(SEED)
base = Path("weights/alm/alm-gen").resolve()
mg = str(Path("extend16/retry/mgbase").resolve())
mapper = base / "atoms_mapper.pt"
name, dim = loader._infer_from_projector(base, "")
print(name, dim)
assert name == "Qwen/Qwen3-8B"
if len(sys.argv) == 1:
    c = g._load_bridge_ckpt(mapper)
    pl = g.build_pl_module(
        mapper,
        "mattergen_base",
        4096,
        c.get("num_output_atom_tokens", 8),
        g._mid_dim_from_ckpt(c),
        torch.device("cpu"),
        model_path=mg,
        ckpt=c,
    )
    print("adapter loaded")
    sys.exit()
infer = loader._infer_from_projector
loader._infer_from_projector = lambda path, default: (
    str(Path("weights/alm/base/Qwen3-8B").resolve()),
    infer(path, default)[1],
)
g.load_alm = functools.partial(loader.load_alm, attn_implementation="sdpa")
dest = Path(sys.argv[1]).resolve()
dest.mkdir(exist_ok=True)
alm, tok, pl, K = g.load_alm_and_pl_module(str(base), str(mapper), device=torch.device("cuda"), model_path=mg)
with (dest / "attempts.jsonl").open("x") as f:
    for i in range(COUNT):
        try:
            batch = g.generate_for_prompts(
                prompts=["__unconditional__"],
                alm=alm,
                tokenizer=tok,
                pl_module=pl,
                out_root=dest / str(i),
                batch_size=1,
                num_batches=1,
                diffusion_guidance_factor=1.0,
            )[0]
            assert len(batch) == 1
            for j, s in enumerate(batch):
                print(
                    json.dumps(
                        dict(
                            attempt_index=i + j,
                            status="generated",
                            atomic_numbers=list(map(int, s.atomic_numbers)),
                            frac_coords=s.frac_coords.tolist(),
                            lattice=s.lattice.matrix.tolist(),
                        ),
                        allow_nan=False,
                    ),
                    file=f,
                    flush=True,
                )
        except Exception:
            raise
