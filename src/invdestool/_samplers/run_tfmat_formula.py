import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Sample TFMat using MP-20 compositions and the published formula-only embeddings."""

import argparse
import csv
import io
import json
import random
import shutil
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


ROOT = Path.cwd()
SOURCE = ROOT / "sources/tfmat"
MODEL = "repo/hydra_jobs/singlerun/CSP-mp20-text-gpu3-offline-emb"
CHECKPOINT = f"{MODEL}/epoch=1385-step=146916.ckpt"
CONFIG = f"{MODEL}/hparams.yaml"
EMBEDDINGS = "repo/data_text/mp_20/precomputed_embeddings/test_formula_only_matscibert_mean.pt"
FORMULAS = "repo/data_text/mp_20/test_prompt_ablation.csv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--requests",
        type=Path,
        required=True,
        help="JSON list with material_id and atomic_numbers_input for each attempt",
    )
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()
    archive = ROOT / "weights/tfmat/repo.zip"
    if not archive.is_file():
        parser.error("The verified TFMat archive is not available")
    if not 0 <= args.seed < 2**32:
        parser.error("Use a 32-bit seed")
    if args.cpu:
        os.environ["CUDA_VISIBLE_DEVICES"] = ""
    elif not os.environ.get("CUDA_VISIBLE_DEVICES"):
        parser.error("Set CUDA_VISIBLE_DEVICES to an allocated GPU, or pass --cpu")

    requests = json.loads(args.requests.read_text())
    if not requests or any(
        not isinstance(row["material_id"], str)
        or not row["atomic_numbers_input"]
        or any(type(z) is not int or not 1 <= z <= 118 for z in row["atomic_numbers_input"])
        for row in requests
    ):
        parser.error("Each request needs an MP-20 material ID and a nonempty list of atomic numbers")

    os.environ["PROJECT_ROOT"] = str(SOURCE)
    sys.path[:0] = [str(ROOT / "deps/tfmat"), str(SOURCE)]
    import numpy as np
    import torch
    from hydra.utils import instantiate
    from omegaconf import OmegaConf
    from pymatgen.core import Composition, Element, Structure
    from torch_geometric.data import Batch, Data

    device = torch.device("cpu" if args.cpu else "cuda:0")
    if not args.cpu and (not torch.cuda.is_available() or torch.cuda.device_count() != 1):
        parser.error("Select exactly one CUDA GPU")
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)

    with ZipFile(archive) as release:
        with release.open(FORMULAS) as table:
            prompts = {
                row["material_id"]: row["text_formula_only"]
                for row in csv.DictReader(io.TextIOWrapper(table, encoding="utf-8"))
            }
        for row in requests:
            material_id = row["material_id"]
            if material_id not in prompts:
                parser.error(f"Material ID absent from the formula-only release: {material_id}")
            supplied = Composition(Counter(Element.from_Z(z).symbol for z in row["atomic_numbers_input"]))
            expected = Composition(prompts[material_id].removesuffix("."))
            if supplied.reduced_composition != expected.reduced_composition:
                parser.error(f"Supplied composition differs from the formula-only prompt for {material_id}")

        out = args.out.resolve()
        out.mkdir(parents=True, exist_ok=False)
        stage = out / "release_files"
        stage.mkdir()
        for member in (CHECKPOINT, CONFIG, EMBEDDINGS):
            with release.open(member) as data, (stage / Path(member).name).open("xb") as local:
                shutil.copyfileobj(data, local, length=1024 * 1024)

    payload = torch.load(stage / Path(EMBEDDINGS).name, map_location="cpu", weights_only=False)
    id_to_vec = dict(zip(map(str, payload["material_id"]), payload["embeddings"], strict=True))
    if len(id_to_vec) != len(payload["material_id"]):
        raise ValueError("Duplicate material IDs in the TFMat formula embeddings")
    missing = sorted({row["material_id"] for row in requests} - id_to_vec.keys())
    if missing:
        raise ValueError(f"IDs missing from the TFMat formula embeddings: {missing[:10]}")

    cfg = OmegaConf.load(stage / Path(CONFIG).name)
    model = instantiate(cfg.model, optim=cfg.optim, data=cfg.data, logging=cfg.logging, _recursive_=False)
    checkpoint = torch.load(stage / Path(CHECKPOINT).name, map_location="cpu", weights_only=False)
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    del checkpoint
    model.to(device).eval()
    if (
        model.pred_type
        or model.keep_coords
        or model.keep_lattice
        or model.symmetrize_anchor
        or model.symmetrize_rotavg
        or model.text_encoder is not None
        or model.cond_emb is None
        or list(model.cond_emb.cond_keys) != ["text_embedding"]
    ):
        raise ValueError("Checkpoint requests inputs outside the formula-only track")

    sampling = {"N": 100, "anneal_coords": True, "anneal_slope": 5.0, "guide_factor": 1.0}
    for name, value in {
        "requests": requests,
        "sampling": sampling,
        "seed": args.seed,
        "checkpoint": CHECKPOINT,
        "embeddings": EMBEDDINGS,
    }.items():
        (out / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n")

    with (out / "attempts.jsonl").open("x") as ledger, torch.inference_mode():
        for index, request in enumerate(requests):
            material_id = request["material_id"]
            nums = request["atomic_numbers_input"]
            data = Data(
                num_nodes=len(nums),
                num_atoms=torch.tensor([len(nums)]),
                atom_types=torch.tensor(nums),
                text_embedding=id_to_vec[material_id].view(1, -1),
            )
            batch = Batch.from_data_list([data]).to(device)
            row = dict(request, attempt_index=index)
            try:
                sampled, _ = model.sample(batch, **sampling)
                numbers = sampled["atom_types"].tolist()
                coords = sampled["frac_coords"].cpu().numpy()
                cell = sampled["lattices"][0].cpu().numpy()
                if numbers != nums or not np.isfinite(coords).all() or not np.isfinite(cell).all():
                    raise ValueError("Invalid coordinates, lattice or composition")
                Structure(cell, numbers, coords)
                row.update(
                    status="generated",
                    atomic_numbers=numbers,
                    frac_coords=coords.tolist(),
                    lattice=cell.tolist(),
                )
            except Exception as error:
                row.update(status="failed", error_type=type(error).__name__, error=str(error))
            ledger.write(json.dumps(row, allow_nan=False) + "\n")
            ledger.flush()


if __name__ == "__main__":
    main()
