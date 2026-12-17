"""Offline installation plans and checks for user-managed interpreters."""
import hashlib
import json
import os
from pathlib import Path
from functools import lru_cache
from importlib.resources import files
import subprocess
import sys

from .errors import ConfigurationError

GRAPH = "torch-geometric==2.5.3 torch-scatter torch-sparse"
HYDRA = "hydra-core omegaconf python-dotenv PyYAML"
LEGACY = f"{GRAPH} {HYDRA} pytorch-lightning==1.9.5 torchmetrics==0.11.4 pandas joblib"
LANG = "transformers==4.48.0 tokenizers==0.21.4 accelerate safetensors"
MATTER = f"{GRAPH} {HYDRA} pytorch-lightning lmdb fire cachetools huggingface-hub"
GROUPS = {
    "diffcsp_pp": f"{LEGACY} pyxtal==0.6.0 p_tqdm networkx",
    "unigenx": f"{GRAPH} {HYDRA} transformers==4.40.1 tokenizers==0.19.1 peft==0.13.2 accelerate rdkit lmdb loguru e3nn dm-tree wandb tensorboard",
    "crystalgrw": f"{LEGACY} torch-cluster einops p_tqdm",
    "sgequidiff": f"{GRAPH} torch-cluster e3nn einops spglib pyxtal omegaconf cloudpickle",
    "sgfm": f"{LEGACY} pyxtal==0.6.0 p_tqdm torchdiffeq smact==2.5.5 matminer==0.9.2 plotly",
    "opal_csp": f"{GRAPH} torch-cluster ml-collections PyYAML einops lmdb e3nn pyxtal p_tqdm pytorch-lightning",
    "crystalreasoner": LANG,
    "miad": f"{GRAPH} torch-cluster ml-collections einops wandb natsort PyYAML",
    "crystallm_pi_csp crystallm_pi_dng": f"{LANG} pandas matplotlib joblib commentjson PyYAML",
    "alm": "transformers==4.53.3 tokenizers==0.21.4 peft==0.16.0 accelerate polars scikit-learn hydra-core wandb",
    "wyformer": "wyckoff-transformer==2.4.0",
    "zatom_1": f"{GRAPH} {HYDRA} lightning torchmetrics torchvision==0.22.1 lovely-tensors einops jaxtyping beartype environs rdkit",
    "zatom_2": "zatom-nucleus==1.0.6",
    "llamat_2_cif llamat_3_cif": f"{LANG} peft==0.15.2",
    "omatgrpo": f"{GRAPH} lightning torchdiffeq torchsde lmdb loguru smact wandb matminer PyYAML",
    "crystext": f"{LANG} peft==0.15.2 bitsandbytes",
    "mattergpt": "transformers==4.48.0 tokenizers==0.21.4",
    "crys_jepa": f"{GRAPH} einops timm lightning easydict lmdb PyYAML pandas p_tqdm",
    "diffcrysgen": f"{GRAPH} {HYDRA} einops",
    "mattergen_e crystalrepa matinvent": MATTER,
    "orbitol": "pyxtal smact spglib numba joblib lightning-utilities wandb",
    "tfmat": f"{LEGACY} torch-cluster torchdiffeq p_tqdm pyxtal chemparse",
    "chemeleon2": f"{GRAPH} {HYDRA} lightning torchmetrics torch-ema timm wandb fire h5py",
    "plaid_pp": f"{LANG} peft==0.15.2 bitsandbytes pyxtal==0.6.0",
    "adit": f"{GRAPH} {HYDRA} lightning torchmetrics einops wandb torch-cluster e3nn rootutils rich lovely-tensors rdkit",
    "symmcd": f"{LEGACY} pyxtal==0.6.0 torch-cluster p_tqdm smact==2.5.5 chemparse",
    "flowmm_community": f"{LEGACY} geoopt torchdiffeq torch-cluster wandb toolz",
}
RECIPES = {k: deps for names, deps in GROUPS.items() for k in names.split()}
MODULES = dict(zip(
    "hydra-core python-dotenv PyYAML dm-tree biopython scikit-learn p_tqdm zatom-nucleus".split(),
    "hydra dotenv yaml tree Bio sklearn p_tqdm zatom2".split()))


@lru_cache(maxsize=1)
def groups():
    return json.loads(files("invdestool").joinpath("data/extension_groups.json").read_text())


def recipe(model):
    modern = model in {"wyformer", "zatom_2", "orbitol"}
    version = "3.12" if modern else "3.10"
    torch = {"wyformer": "2.15.0", "zatom_2": "2.13.0"}.get(model, "2.7.1")
    base = "numpy scipy pymatgen ase tqdm" if modern else (
        "numpy==1.26.4 scipy==1.13.1 pymatgen==2023.8.10 ase tqdm")
    packages = list(dict.fromkeys([f"torch=={torch}", *base.split(), *RECIPES[model].split()]))
    flags = []
    if torch == "2.7.1":
        flags.append("--extra-index-url https://download.pytorch.org/whl/cu128")
    if "torch-scatter" in packages:
        flags.append("--find-links https://data.pyg.org/whl/torch-2.7.0+cu128.html")
    group = next(k for k, v in groups().items() if model in v["models"])
    exe = f".venv-{model}/bin/python"
    return dict(group=group, python=version, platform="Linux x86_64", pip_requirements=flags + packages,
                packages=packages, install=[
                    f"python{version} -m venv .venv-{model}",
                    f"{exe} -m pip install --upgrade pip",
                    f"{exe} -m pip install {' '.join(flags + packages)}",
                    f"{exe} -m pip check"],
                status="Inference dependency baseline. Clean installation and GPU compatibility are unverified.")


_PROBE = """
import importlib.metadata as md, importlib.util, json, sys
result = {}
for name, module in json.loads(sys.argv[1]).items():
    try:
        version = md.version(name)
    except md.PackageNotFoundError:
        version = None
    result[name] = [version, importlib.util.find_spec(module) is not None]
print(json.dumps([sys.version.split()[0], result]))
"""


def inspect_runtime(packages, python, pythonpath=None):
    specs = {p.split("==")[0].split("[")[0]: p for p in packages if not p.startswith("--")}
    modules = {k: MODULES.get(k, k.replace("-", "_")) for k in specs}
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    if pythonpath:
        env["PYTHONPATH"] = str(pythonpath)
    try:
        proc = subprocess.run([str(python), "-B", "-c", _PROBE, json.dumps(modules)],
                              env=env, text=True, capture_output=True, timeout=30, check=True)
        version, installed = json.loads(proc.stdout.strip().splitlines()[-1])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError) as exc:
        raise ConfigurationError(f"Cannot inspect interpreter {python}. Check --python and --pythonpath.") from exc
    missing, conflicts = [], {}
    for name, spec in specs.items():
        actual, found = installed[name]
        pin = spec.partition("==")[2]
        if not found:
            missing.append(spec)
        elif pin and (not actual or (actual if "+" in pin else actual.split("+")[0]) != pin):
            conflicts[name] = dict(expected=pin, installed=actual)
    return dict(python_version=version, missing_packages=missing, version_conflicts=conflicts)


def doctor_extension(model, *, python=None, data_path=None, source_path=None,
                     model_path=None, pythonpath=None, verify_hashes=False, check_runtime=False):
    from .extensions import extension_info
    card = extension_info(model)
    runtime = card["runtime"]
    exe = str(python or sys.executable)
    root = Path(data_path or os.getenv("INVDES_ASSETS") or ".").expanduser().resolve()
    weights = Path(model_path or root / card["weights"]).expanduser()
    paths = [root / key for key in card["assets"]]
    if card["source"]:
        paths.append(Path(source_path or root / card["source"]).expanduser())
    elif source_path:
        raise ConfigurationError("Install this backend in the selected interpreter")
    missing = [str(p) for p in paths if not p.exists() or (p.is_dir() and not any(p.iterdir()))]
    if not weights.is_dir() or not any(weights.iterdir()):
        missing.append(str(weights))
    corrupt = []
    for item in card["files"]:
        path = weights / item["path"]
        if not path.is_file():
            missing.append(str(path))
        elif verify_hashes:
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != item["sha256"]:
                corrupt.append(str(path))
    result = dict(model=model, python=exe, missing_assets=missing, corrupt_files=corrupt,
                  hashes_checked=bool(verify_hashes and card["files"] and not missing),
                  runtime_checked=check_runtime, gpu_checked=False, ready=not (missing or corrupt),
                  install=runtime["install"], sources=card["sources"],
                  note="Checks declared paths and optional module metadata. No inference or GPU test.")
    if check_runtime:
        report = inspect_runtime(runtime["packages"], exe, pythonpath)
        report["recommended_python"] = runtime["python"]
        report["python_matches_recipe"] = report["python_version"].startswith(runtime["python"] + ".")
        if report["missing_packages"] or report["version_conflicts"] or not report["python_matches_recipe"]:
            result["ready"] = False
        result.update(report)
        result["runtime_ready"] = bool(report["python_matches_recipe"] and
                                       not report["missing_packages"] and not report["version_conflicts"])
        result["group"] = runtime["group"]
    return result
