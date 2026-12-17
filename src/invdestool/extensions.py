"""Isolated adapters for local source trees and manually provisioned model assets."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from copy import deepcopy

from .errors import ConfigurationError, InferenceError
from .inputs import composition, positive_int
from ._io import write_json

_PUBLIC = "sources/public_20261211/"
_QUEUE = "sources/queued_20261211/"
_TRAIN = "weights/miad/datasets/MP-20/train.csv"
_MODELS = {}


def _add(key, family, runner, args, weights, source="", extra="", task="DNG", output="ledger"):
    _MODELS[key] = dict(
        id=key,
        family=family,
        task=task,
        runner=runner,
        arguments=args.split(),
        weights="weights/" + weights,
        source=source,
        assets=extra.split(),
        output=output,
        integration="extension",
        download="manual",
    )


_add(
    "diffcsp_pp",
    "DiffCSP++",
    "diffcsp_pp_dng",
    "mp_gen OUT --count N --seed S",
    "diffcsp_pp/mp_gen",
    _QUEUE + "diffcsp_pp",
    _TRAIN,
)
_add("unigenx", "UniGenX", "unigenx_csp", "csp OUT", "unigenx", _PUBLIC + "unigenx", task="CSP")
_add(
    "crystalgrw",
    "CrystalGRW",
    "crystalgrw_dng",
    "base OUT --batches 1",
    "crystalgrw/pretrained_mp20_2024-09-24",
    _PUBLIC + "crystalgrw_194923a",
)
_add(
    "sgequidiff",
    "SGEquiDiff",
    "sgequidiff_dng",
    "mp_20 OUT --count N",
    "sgequidiff/checkpoints/mp_20",
    _PUBLIC + "sgequidiff_min",
)
_add("sgfm", "SGFM", "sgfm_sample", "dng OUT --count N", "sgfm/mp20/dng", _PUBLIC + "sgfm_min", _TRAIN)
_add(
    "opal_csp",
    "OPAL-CSP",
    "upstream_sample",
    "opal mp20 OUT",
    "opal_csp",
    _QUEUE + "opal_csp/OPAL-CSP",
    _QUEUE + "fairchem",
    "CSP",
    "ledger",
)
_add("crystalreasoner", "CrystalReasoner", "crystalreasoner", "OUT", "crystalreasoner", task="CSP")
_add("miad", "MiAD", "upstream_sample", "miad OUT", "miad", _PUBLIC + "miad")
for track in ["csp", "dng"]:
    _add(
        "crystallm_pi_" + track,
        "CrystaLLM-π",
        "pi",
        track + " OUT --weights weights/crystallm_pi_mp20",
        "crystallm_pi_mp20",
        _PUBLIC + "crystallm_pi",
        task=track.upper(),
    )
_add(
    "alm",
    "ALM",
    "almrun",
    "OUT",
    "alm",
    _PUBLIC + "alm",
    "extend16/retry/mattergen-a245cf2b7538eea6d873e6430b0e30c56d26c60e extend16/retry/mgbase",
)
_add("wyformer", "WyFormer", "wy", "OUT", "wyformer", output="genes")
_add("zatom_1", "Zatom-1", "run", "z OUT", "zatom/Zatom-1", "extend16/Zatom", "extend16/retry/adata")
_add(
    "zatom_2", "Zatom-2", "z2", "OUT", "zatom/Zatom-2", extra="extend16/mp20_train_counts.json", output="cifs"
)
for version in ("2", "3"):
    name = "llamat-" + version + "-cif"
    _add(name.replace("-", "_"), "LLaMat-" + version + "-CIF", "text", name + " OUT", "llamat/" + name)
_add(
    "omatgrpo",
    "OMatGRPO",
    "omat",
    "OUT",
    "omatgrpo",
    "extend16/OMatGRPO-main",
    "weights/crys_jepa/data/base/mp_20/val.csv.gz",
)
_add("crystext", "CrysText", "text", "crystext OUT", "crystext", "extend16/CrysText", task="CSP")
_add("mattergpt", "MatterGPT", "text", "mattergpt OUT", "mattergpt", output="slices")
_add("crys_jepa", "Crys-JEPA", "jepa_run", "OUT", "crys_jepa", "extend16/Crys_JEPA-main", "extend16/jepa")
_add("diffcrysgen", "DiffCrysGen", "diff", "OUT", "diffcrysgen", "extend16/DiffCrysGen")
_add(
    "mattergen_e",
    "MatterGen-E",
    "mge",
    "atomic_dos_joint_model_mp_20 ados-joint OUT",
    "mattergen_e/atomic_dos_joint_model_mp_20",
    "extend16/mattergen-e-",
    output="mattergen",
)
for key, family, src, mode in [
    ("orbitol", "Orbitol", "orbitol", "orbitol"),
    ("crystalrepa", "CrystalREPA", "crystalrepa", "crystalrepa"),
    ("matinvent", "MatInvent", "crystalrepa", "matinvent_mattergen_base"),
]:
    _add(
        key,
        family,
        "run_dng",
        mode + " --count N --batch-size 1 --seed S --out OUT",
        key,
        "sources/" + src,
        output="cifs" if key == "orbitol" else "mattergen",
    )
_add(
    "tfmat",
    "TFMat",
    "run_tfmat_formula",
    "--requests cases.json --out OUT --seed S",
    "tfmat",
    "sources/tfmat",
    task="CSP",
)
_add(
    "chemeleon2",
    "Chemeleon2",
    "upstream_sample",
    "chemeleon OUT S N",
    "chemeleon2",
    _QUEUE + "chemeleon2",
    output="cifs",
)
_add(
    "plaid_pp",
    "PLaID++",
    "run_plaid",
    "--count N --seed S --out OUT",
    "plaid",
    "sources/plaid_model",
    "weights/qwen2_5_7b qwen_assets.json",
)
_add("adit", "ADiT", "run", "a OUT", "adit", _PUBLIC + "adit", "extend16/retry/adata")
_add(
    "symmcd",
    "SymmCD",
    "s",
    "OUT",
    "symmetric_cd",
    "extend16/SymmCD-master",
    "extend16/retry/atom.alt extend16/retry/site.alt extend16/retry/stats.csv",
)
_add(
    "flowmm_community",
    "FlowMM",
    "flow",
    "OUT",
    "flowmm_essflow",
    "extend16/flowmm",
    "extend16/riemannian-fm extend16/Zatom extend16/mp20_train_counts.json",
)


def list_extensions():
    return [extension_info(key) for key in _MODELS]


def extension_info(model):
    try:
        card = deepcopy(_MODELS[model])
        key = card["weights"].split("/")[1]
        if key in ("llamat", "zatom"):
            key = card["weights"].split("/")[2]
        from importlib.resources import files

        refs = json.loads(files("invdestool").joinpath("data/extension_links.json").read_text())
        card["sources"] = refs.get(key, [])
        card["files"] = json.loads(files("invdestool").joinpath("data/extension_assets.json").read_text()).get(model, [])
        if card["files"]:
            card["download"]="weights"

        from .runtime_recipes import recipe
        card["runtime"] = recipe(model)
        card["required_conditions"] = {"tfmat": ["material_id"], "crystext": ["space_group"]}.get(model, [])
        return card
    except KeyError:
        raise ConfigurationError(f"Unknown extension {model}") from None


def _inputs(key, formula, conditions, count):
    card = _MODELS[key]
    required = {"crystext": "space_group", "tfmat": "material_id"}.get(key)
    if set(conditions) != ({required} if required else set()):
        raise ConfigurationError(f"{key} requires {required or 'no conditions'}")
    if key == "crystext":
        sg = conditions["space_group"]
        if type(sg) is not int or not 1 <= sg <= 230:
            raise ConfigurationError("space_group must be an integer from 1 to 230")
    if key == "tfmat" and (not isinstance(conditions["material_id"], str) or not conditions["material_id"]):
        raise ConfigurationError("Expected a material_id from the TFMat embedding archive")
    if card["task"] == "DNG":
        if formula is not None:
            raise ConfigurationError(f"{key} does not accept a user composition")
        return []
    counts = composition(formula)
    numbers = [int(z) for z, n in counts.items() for _ in range(n)]
    return [
        dict(
            case_id="input", material_id=conditions.get("material_id", "input"), atomic_numbers_input=numbers
        )
    ] * (count if key == "tfmat" else 1)


def download_extension(model, *, data_path=None, model_path=None, dry_run=False, timeout=60):
    """Retrieve the pinned weight files. External code and preprocessing remain separate."""
    from .download import fetch_file
    card=extension_info(model)
    root=Path(data_path or os.getenv("INVDES_ASSETS") or ".").expanduser().resolve()
    dest=Path(model_path or root/card["weights"]).expanduser().resolve()
    endpoint=os.getenv("HF_ENDPOINT","https://huggingface.co").rstrip("/")
    plan={"model":model,"model_path":str(dest),"sources":card["sources"],"files":card["files"],
          "source_path":card["source"],"additional_assets":card["assets"]}
    for item in plan["files"]:
        item["url"]=item["url"].replace("https://huggingface.co/", endpoint+"/",1)
    if dry_run:
        return plan
    if not plan["files"]:
        raise ConfigurationError(f"Manual download required from {card['sources']}. Set model_path to the prepared folder.")
    for item in plan["files"]:
        path=dest/item["path"]
        if not path.resolve().is_relative_to(dest):
            raise ConfigurationError("File outside weight directory")
        fetch_file(item,path,timeout=timeout)
    return plan


def generate_extension(
    model,
    compositions=None,
    *,
    num_samples=1,
    conditions=None,
    seed=0,
    gpu=None,
    output_dir=None,
    dry_run=False,
    python=None,
    data_path=None,
    source_path=None,
    model_path=None,
    timeout=None,
    download=False,
    extra_env=None,
    write_cifs=True,
):
    from .client import GenerationResult

    card = extension_info(model)
    n = positive_int(num_samples, "num_samples")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ConfigurationError("Expected a 32-bit unsigned seed")
    if conditions is not None and not isinstance(conditions, dict):
        raise ConfigurationError("Conditions must be a dictionary")
    cases = _inputs(model, compositions, conditions or {}, n)
    root = Path(data_path or os.getenv("INVDES_ASSETS") or ".").expanduser().resolve()
    paths = {card["weights"]: model_path}
    if card["source"]:
        paths[card["source"]] = source_path
    elif source_path:
        raise ConfigurationError("Install this backend in the selected interpreter")
    for key in card["assets"]:
        paths[key] = None
    paths = {k: str(Path(v).expanduser().resolve() if v else root / k) for k, v in paths.items()}
    if download and not dry_run:
        if not str(gpu).isdecimal():
            raise ConfigurationError("Select a GPU explicitly")
        download_extension(model,data_path=root,model_path=model_path)
    missing = [k for k, v in paths.items() if not Path(v).exists()]
    plan = dict(
        model=model,
        task=card["task"],
        seed=seed,
        cases=cases,
        conditions=conditions or {},
        planned_attempts=n,
        assets=paths,
        missing=missing,
        python=str(python or sys.executable),
        output=card["output"],
    )
    plan["sources"] = card["sources"]
    if download:
        plan["download"]=download_extension(model,data_path=root,model_path=model_path,dry_run=True)
    if dry_run:
        return plan
    if missing:
        raise ConfigurationError("Missing local assets: " + ", ".join(missing))
    if not str(gpu).isdecimal():
        raise ConfigurationError("Select a GPU explicitly")
    dest = (
        Path(output_dir).expanduser().resolve()
        if output_dir
        else Path(tempfile.mkdtemp(prefix="invdestool-"))
    )
    if output_dir:
        dest.mkdir(parents=True, exist_ok=False)
    native = dest / "native"
    scripts = Path(__file__).with_name("_samplers")
    env = dict(os.environ, **(extra_env or {}))
    env.update(
        IDT_COUNT=str(n),
        IDT_SEED=str(seed),
        IDT_SG=str((conditions or {}).get("space_group", 1)),
        CUDA_VISIBLE_DEVICES=str(gpu),
        WANDB_MODE="disabled",
    )
    tokens = {"OUT": str(native), "N": str(n), "S": str(seed)}
    cmd = [plan["python"], "-B", str(scripts / (card["runner"] + ".py"))] + [
        tokens.get(i, i) for i in card["arguments"]
    ]
    write_json(dest / "request.json", plan)
    try:
        with tempfile.TemporaryDirectory(dir=dest) as tmp, (dest / "runtime.log").open("wb") as log:
            work = Path(tmp)
            if os.environ.get("IDT_LOCAL_DEPS"):
                for rel in ("deps","extend16/lib","extend16/retry/lib","extend16/retry/gdep","extend16/retry/almdep"):
                    if (root/rel).exists():
                        (work/rel).parent.mkdir(parents=True,exist_ok=True)
                        (work/rel).symlink_to(root/rel)
            env["IDT_ROOT"] = tmp
            for key, value in paths.items():
                link = work / key
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(value)
            write_json(work / "cases.json", cases)
            subprocess.run(
                cmd, cwd=tmp, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=timeout, check=True
            )
            subprocess.run(
                [plan["python"], "-B", str(scripts / "collect.py"), str(dest), str(int(write_cifs))],
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                check=True,
            )
    except Exception as error:
        write_json(dest / "manifest.json", dict(plan, status="failed", error=str(error)))
        if not (dest / "attempts.json").exists():
            write_json(
                dest / "attempts.json",
                [
                    dict(attempt_id=str(i), status="backend_failed")
                    for i in range(plan["planned_attempts"] or 0)
                ],
            )
        raise InferenceError(f"{model} failed, see {dest}/runtime.log", dest) from error
    result = GenerationResult(dest)
    write_json(dest / "manifest.json", dict(plan, status="completed", generated=len(result.structures)))
    return result
