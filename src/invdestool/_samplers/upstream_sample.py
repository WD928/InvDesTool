import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
"""Run an upstream sampling entry point in the evaluation workspace."""
import json
from pathlib import Path
import collections
import inspect
import textwrap
import re
import subprocess

ROOT = Path(os.environ["IDT_ROOT"])
STAGED = ROOT / "sources/queued_20261211"
EXTENSION = ROOT / "deps/extension"
DEPS = ROOT / "deps/public_20261211"
PYTHON = sys.executable
OPAL = {
    "mp20": ("mp_20", 841),
    "mpts52": ("mpts_52", 562),
    "perov5": ("perov_5", 799),
    "carbon24": ("carbon_24", 780),
}


def opal(key, output):
    dataset, epoch = OPAL[key]
    source = STAGED / "opal_csp/OPAL-CSP"
    checkpoint = ROOT / f"weights/opal_csp/opalcsp_{key}_epoch={epoch}.ckpt"
    assert checkpoint.is_file()
    output.mkdir()
    (output / "py_files").symlink_to(source / "py_files", target_is_directory=True)
    data = output / "data" / dataset
    data.mkdir(parents=True)
    for split in ("train", "val", "test"):
        (data / f"{split}.csv").symlink_to(source / "data" / dataset / f"{split}.csv")
    original = (source / f"run_opalcsp_{key}.sh").read_text()
    script = original
    for name, value in {"NUM_WORKERS": "2", "NUM_GPUS": "1", "BATCH": "4"}.items():
        script, replacements = re.subn(rf"^{name}=.*$", f"{name}={value}", script, flags=re.M)
        if replacements != 1:
            raise ValueError(f"Unexpected OPAL launcher setting: {name}")
    invocation = 'CUDA_VISIBLE_DEVICES="${GPUS}" python py_files/scripts/run.py'
    if script.count(invocation) != 1:
        raise ValueError("Unexpected OPAL launcher invocation")
    import shlex

    entry = shlex.join([str(PYTHON), "-B", str(Path(__file__).resolve()), "opal_entry"])
    script = script.replace(invocation, entry)
    launcher = output / "sample.sh"
    launcher.write_text(script)
    env = dict(os.environ, TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD="1", WANDB_MODE="offline")
    subprocess.run(
        ["bash", str(launcher), "--just_sample", "--best_ckpt", str(checkpoint), "--wandb_mode", "offline"],
        cwd=output,
        env=env,
        check=True,
    )


def opal_entry():
    sys.path[:0] = [str(Path.cwd()), str(STAGED / "fairchem"), str(DEPS)]
    sys.path.append(str(EXTENSION))
    import torch
    from py_files.scripts import run
    from py_files.modules.equiformer import equiformer_v2_cell_adanorm as eq

    out = Path.cwd()
    args = run.get_args()
    assert (
        args.device == "cuda" and args.just_sample and args.num_gpus == 1 and torch.cuda.device_count() == 1
    )
    assert not args.use_cfg_sg and not args.use_cfg_atoms
    ref = json.loads((ROOT / "cases.json").read_text())[0]
    run.seed_everything(SEED)
    # OPAL removes the batch axis for singletons. Pad the native batch only.
    k = max(2, COUNT)

    def test_loader(dm):
        for i, sample in enumerate(dm.test_ds.cached_data):
            if collections.Counter(sample["crist_arrays"][1]) == collections.Counter(
                ref["atomic_numbers_input"]
            ):
                repeated = torch.utils.data.Subset(dm.test_ds, [i] * k)
                return torch.utils.data.DataLoader(repeated, batch_size=k, shuffle=False, num_workers=0)
        raise ValueError("No matching MP-20 test composition")

    run.CrystalDataModule.test_dataloader = test_loader

    def record(model, atoms, mask, ids, xyz, lattice):
        assert len(set(ids)) == 1 and len(ids) == k
        ref["material_id"] = str(ids[0])
        rows = []
        for j in range(COUNT):
            keep = mask[j].reshape(-1)
            z = atoms[j][keep].cpu().tolist()
            assert collections.Counter(z) == collections.Counter(ref["atomic_numbers_input"])
            x = xyz[j][keep].cpu()
            l = lattice[j].cpu()
            row = dict(
                ref, candidate_id=j, attempt_index=j, attempt_id=f"{ref['case_id']}_{j:02d}", atomic_numbers=z
            )
            if torch.isfinite(x).all() and torch.isfinite(l).all():
                row.update(status="generated", frac_coords=x.tolist(), lattice=l.tolist())
            else:
                row.update(status="nonfinite_structure")
            rows.append(json.dumps(row, allow_nan=False))
        with (out / "attempts.jsonl").open("a") as f:
            f.write("\n".join(rows) + "\n")
        print("OPAL saved", ref["case_id"], len(rows), model.device, model.generator.device, flush=True)

    # Keep the exact random draws, all integration steps and lattice conversion.
    sampler = textwrap.dedent(inspect.getsource(eq.EquiformerV2.flow_sampler))
    marker = "    for j in range(x_t.shape[0]):"
    assert sampler.count(marker) == 1
    sampler = sampler.split(marker)[0] + "    record(self, f_atoms, mask, mp_id, x_t, l_t)\n"
    scope = dict(vars(eq), record=record, tqdm=lambda seq: seq)
    exec(sampler, scope)
    eq.EquiformerV2.flow_sampler = scope["flow_sampler"]
    trainer = run.pl.Trainer

    def single_gpu(**kwargs):
        kwargs.update(accelerator="gpu", strategy="auto", logger=False, enable_progress_bar=False)
        return trainer(**kwargs)

    run.pl.Trainer = single_gpu

    class NoLogger:
        def log_hyperparams(self, *args, **kwargs):
            pass

    run.WandbLogger = lambda **kw: NoLogger()
    run.main(args)


def miad(output, prepare_only=False):
    import runpy
    import yaml

    source = ROOT / "sources/public_20261211/miad"
    weights = ROOT / "weights/miad/miad_mp20_epoch8000.pt"
    data = ROOT / "weights/miad/datasets/MP-20"
    workspace = output / "miad"
    workspace.mkdir(parents=True, exist_ok=True)
    if not (workspace / "lib").is_symlink():
        (workspace / "lib").symlink_to(source / "lib", target_is_directory=True)
    config = yaml.safe_load((source / "saved_configs/generate_miad_mp20.yaml").read_text())
    config["num_samples"] = COUNT
    config["data"]["batch_size"] = 16
    config["data"]["parts"] = ["train"]
    (workspace / "saved_configs").mkdir(exist_ok=True)
    (workspace / "saved_models").mkdir(exist_ok=True)
    if not (workspace / "saved_models" / weights.name).is_symlink():
        (workspace / "saved_models" / weights.name).symlink_to(weights)
    dataset = workspace / "datasets/MP-20"
    dataset.mkdir(parents=True, exist_ok=True)
    if not (dataset / "train.csv").is_symlink():
        (dataset / "train.csv").symlink_to(data / "train.csv")
    (workspace / "saved_configs/eval.yaml").write_text(yaml.safe_dump(config))
    for folder in ("saved_results", "logs/progress_logs", "logs/logs"):
        (workspace / folder).mkdir(parents=True, exist_ok=True)

    sys.path[:0] = [str(source / "lib"), str(DEPS)]
    sys.path.append(str(EXTENSION))
    os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
    os.chdir(workspace)
    train_cache = dataset / "train.pt"
    if prepare_only:
        from ml_collections import ConfigDict
        from data import crystal_data_storage
        from tqdm import tqdm

        pending = dataset / "train.incomplete.pt"
        pending.unlink(missing_ok=True)

        def serial_map(fn, rows, num_cpus=None):
            return [fn(row) for row in tqdm(rows)]

        crystal_data_storage.p_umap = serial_map
        data_config = ConfigDict(config["data"])
        train = crystal_data_storage.CrystalDataset.__new__(crystal_data_storage.CrystalDataset)
        train.properties = data_config.properties
        train.preprocess_config = data_config.crystal_preprocess
        train.preprocess_dataset_part(dataset / "train.csv", pending)
        pending.replace(train_cache)
        print(f"Prepared {train_cache}", flush=True)
        return

    from pymatgen.core import Structure
    import torch

    torch.manual_seed(SEED)

    if not train_cache.is_file():
        raise FileNotFoundError(train_cache)
    attempts = output / "attempts.jsonl"
    if attempts.exists():
        raise FileExistsError(attempts)
    sys.argv = ["lib/run.py", "-gpu", "0", "-config", "eval.yaml"]
    runpy.run_path(sys.argv[0], run_name="__main__")
    generated = workspace / "saved_results/generate_miad_mp20/generated_crystals_cif"
    count = config["num_samples"]
    crystals = [generated / f"crystal_0_{i}_tag.cif" for i in range(count)]
    if not all(crystal.is_file() for crystal in crystals):
        raise RuntimeError(
            f"MiAD exported {len(list(generated.glob('*.cif')))} structures out of {count} attempts"
        )
    with attempts.open("x") as stream:
        for index, crystal in enumerate(crystals):
            row = dict(attempt_index=index)
            try:
                structure = Structure.from_file(crystal)
                row.update(
                    status="generated",
                    atomic_numbers=list(structure.atomic_numbers),
                    frac_coords=structure.frac_coords.tolist(),
                    lattice=structure.lattice.matrix.tolist(),
                )
                line = json.dumps(row, allow_nan=False)
            except (ValueError, TypeError, IndexError) as error:
                line = json.dumps(dict(attempt_index=index, status="conversion_failed", reason=str(error)))
            stream.write(line + "\n")


def chemeleon(output, seed, count, dataset="mp_20", ldm=None):
    import typing
    from typing_extensions import Never

    if not hasattr(typing, "Never"):
        typing.Never = Never

    import numpy as np
    import torch
    from pymatgen.core import Structure
    from pymatgen.io.ase import AseAtomsAdaptor

    if not hasattr(Structure, "to_ase_atoms"):
        Structure.to_ase_atoms = AseAtomsAdaptor.get_atoms
    source = STAGED / "chemeleon2"
    sys.path[:0] = [str(source), str(DEPS)]
    sys.path.append(str(EXTENSION))
    os.chdir(source)
    from src.sample import sample

    weights = ROOT / "weights/chemeleon2/v0.0.1" / dataset
    vae = {"mp_20": "dng_m4owq4i5_v0", "alex_mp_20": "dng_j1jgz9t0_v1"}[dataset]
    ldm = ldm or "ldm_null_4tfw67aq"
    torch.manual_seed(seed)
    np.random.seed(seed)
    result = sample(
        num_samples=count,
        batch_size=16,
        num_atom_distribution="mp-20",
        ldm_ckpt_path=weights / f"ldm/{ldm}.ckpt",
        vae_ckpt_path=weights / f"vae/{vae}.ckpt",
        output_dir=str(output),
        device="cuda",
    )
    if len(result) != count:
        raise RuntimeError(f"Expected {count} attempted samples, received {len(result)}")


if __name__ == "__main__":
    mode = sys.argv.pop(1)
    if mode == "opal":
        opal(sys.argv[1], Path(sys.argv[2]).resolve())
    elif mode == "opal_entry":
        opal_entry()
    elif mode == "chemeleon":
        chemeleon(Path(sys.argv[1]).resolve(), int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:])
    elif mode in ("miad", "miad_prepare"):
        destination = Path(sys.argv[1]).resolve()
        miad(destination, prepare_only=True)
        if mode == "miad":
            miad(destination)
    else:
        raise ValueError(mode)
