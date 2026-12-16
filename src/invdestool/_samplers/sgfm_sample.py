import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Generate crystals using the published SGFM symmetry-conditioned sampler."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path.cwd()
SOURCE = ROOT / "sources/public_20261211/sgfm_min"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dng", "csp"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    if args.prepare_only and args.mode != "csp":
        parser.error("--prepare-only requires CSP mode")
    args.output.mkdir(exist_ok=args.mode == "csp")
    os.environ.update(PROJECT_ROOT=str(SOURCE), TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD="1", WANDB_MODE="offline")
    sys.path[:0] = [str(SOURCE / "src"), str(ROOT / "deps/public_20261211")]
    sys.path.append(str(ROOT / "deps/extension"))

    import hydra
    import numpy as np
    from pymatgen.analysis.graphs import StructureGraph
    from pymatgen.core import Lattice
    from sgfm.common import data_utils
    from sgfm.common.eval_utils import load_model, sample
    from tqdm import tqdm
    from sgfm.pl_data.dataset import cryst_collate_fn
    import torch
    from torch.utils.data import DataLoader, Subset

    if not hasattr(StructureGraph, "from_local_env_strategy"):
        StructureGraph.from_local_env_strategy = StructureGraph.with_local_env_strategy
    model_path = ROOT / "weights/sgfm/mp20" / args.mode
    with hydra.initialize_config_dir(config_dir=str(model_path), version_base="1.1"):
        config = hydra.compose(config_name="hparams")
    dataset = ROOT / "weights/miad/datasets/MP-20"
    cache = args.output
    shared = dict(preprocess_workers=int(os.getenv("INVDESTOOL_PREPROCESS_WORKERS", "4")), mean_path=str(cache / "k_mean.pt"), std_path=str(cache / "k_std.pt"))
    training = hydra.utils.instantiate(
        config.data.datamodule.datasets.train,
        **shared,
        path=str(dataset / "train.csv"),
        save_path=str(cache / "train_sym.pt"),
    )
    if args.mode == "dng":
        indices = np.random.RandomState(SEED).choice(len(training), args.count)
        task = training
    else:
        test_cache = cache / "test_sym.pt"
        staging = cache / "test_sym.incomplete.pt"
        if test_cache.exists():
            staging = test_cache
        else:
            staging.unlink(missing_ok=True)

        # The multiprocessing pool can hang when forked after training normalization.
        def serial_map(fn, *inputs, num_cpus):
            return [fn(*values) for values in tqdm(zip(*inputs), total=len(inputs[0]))]

        parallel_map = data_utils.p_umap
        data_utils.p_umap = serial_map
        try:
            task = hydra.utils.instantiate(
                config.data.datamodule.datasets.test[0],
                **shared,
                path=str(dataset / "test.csv"),
                save_path=str(staging),
            )
        finally:
            data_utils.p_umap = parallel_map
        if staging != test_cache:
            staging.replace(test_cache)
        if args.prepare_only:
            return
        references = json.loads(ROOT / "cases.json".read_text())
        index_by_id = {str(row["mp_id"]): i for i, row in enumerate(task.cached_data)}
        references = [row for row in references if str(row["material_id"]) in index_by_id]
        indices = np.repeat([index_by_id[str(row["material_id"])] for row in references], 20)
    torch.manual_seed(SEED)
    model = load_model(model_path / "model.ckpt").cuda().eval()
    loader = DataLoader(Subset(task, [int(i) for i in indices]), batch_size=1, collate_fn=cryst_collate_fn)
    with (args.output / "attempts.jsonl").open("x") as stream, torch.inference_mode():
        for i, (batch, source_index) in enumerate(zip(loader, indices)):
            prediction, _ = sample([batch], model, num_steps=200)
            result = prediction[0]
            row = dict(
                attempt_index=i, template_index=int(source_index), num_atoms_input=int(batch.num_atoms[0])
            )
            if args.mode == "csp":
                request = references[i // 20]
                row.update(
                    request,
                    candidate_id=i % 20,
                    attempt_index=i % 20,
                    attempt_id=f"{request['case_id']}_{i % 20:02}",
                    reference_symmetry=True,
                )
            try:
                lattice = Lattice.from_parameters(*result["lengths"].tolist(), *result["angles"].tolist())
                row.update(
                    status="generated",
                    atomic_numbers=result["atom_types"].tolist(),
                    frac_coords=result["frac_coords"].tolist(),
                    lattice=lattice.matrix.tolist(),
                )
                if args.mode == "csp" and Counter(row["atomic_numbers"]) != Counter(
                    row["atomic_numbers_input"]
                ):
                    row["status"] = "composition_mismatch"
                record = json.dumps(row, allow_nan=False)
            except (ValueError, TypeError, OverflowError) as error:
                for key in ("atomic_numbers", "frac_coords", "lattice"):
                    row.pop(key, None)
                record = json.dumps(dict(row, status="conversion_failed", reason=str(error)))
            stream.write(record + "\n")
            stream.flush()


if __name__ == "__main__":
    main()
