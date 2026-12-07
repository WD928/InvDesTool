"""Run InvDesFlow crystal generation and property evaluation with local assets."""
import argparse
import csv
import inspect
from io import BytesIO
import json
import math
import os
from pathlib import Path
import random
import runpy
import subprocess
import sys
from types import SimpleNamespace
from zipfile import ZipFile


def generate(args):
    import numpy as np
    from pymatgen.core import Lattice, Structure
    import torch

    diffcsp = args.source / "DiffCSP"
    scripts = diffcsp / "scripts"
    sys.path[:0] = [str(scripts), str(diffcsp)]
    os.environ["PROJECT_ROOT"] = str(diffcsp)
    os.environ["HYDRA_JOBS"] = str(args.output)
    os.chdir(diffcsp)

    # The upstream generator writes into its model directory.
    generator = args.output / "generator"
    config = args.bundle / "hparams.yaml"
    checkpoints = sorted(path for path in args.bundle.glob("*.ckpt") if path.is_file())
    if not config.is_file() or not checkpoints:
        raise ValueError("generator_bundle requires hparams.yaml and at least one checkpoint")
    generator.mkdir()
    scalers = [args.bundle / name for name in ("lattice_scaler.pt", "prop_scaler.pt")]
    for path in [config, *checkpoints, *(path for path in scalers if path.is_file())]:
        (generator / path.name).symlink_to(path.resolve())

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    upstream = runpy.run_path(str(scripts / "generation.py"))
    upstream["main"](SimpleNamespace(
        model_path=str(generator), dataset=args.dataset, step_lr=args.step_lr,
        num_batches_to_samples=args.batches, batch_size=args.batch_size, label="invdestool",
    ))

    load_options = {"weights_only": False} if "weights_only" in inspect.signature(torch.load).parameters else {}
    results = torch.load(generator / "eval_gen_invdestool.pt", map_location="cpu", **load_options)
    keys = ("frac_coords", "atom_types", "lengths", "angles", "num_atoms")
    crystals = upstream["get_crystals_list"](*(results[key] for key in keys))
    if len(crystals) != args.batch_size * args.batches:
        raise ValueError("InvDesFlow returned an unexpected number of candidates")

    cif_dir = args.output / "cifs"
    cif_dir.mkdir()
    rows = []
    for index, crystal in enumerate(crystals):
        row = {"candidate": f"sample_{index:05d}"}
        try:
            numbers = np.asarray(crystal["atom_types"]).reshape(-1)
            coords = np.asarray(crystal["frac_coords"])
            cell = Lattice.from_parameters(*crystal["lengths"], *crystal["angles"])
            if (len(numbers) == 0 or not np.isin(numbers, np.arange(1, 119)).all()
                    or coords.shape != (len(numbers), 3) or not np.isfinite(coords).all()
                    or not math.isfinite(cell.volume) or cell.volume <= 1e-9):
                raise ValueError("Invalid generated crystal geometry")
            structure = Structure(cell, numbers.astype(int), coords)
            path = cif_dir / f"{row['candidate']}.cif"
            structure.to(filename=str(path), fmt="cif")
            row.update(status="generated", cif=str(path.relative_to(args.output)))
        except (ValueError, OSError) as error:
            row.update(status="conversion_failed", error=str(error))
        rows.append(row)
    (args.output / "structures.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    if not any(row["status"] == "generated" for row in rows):
        raise RuntimeError("No generated structures were converted to CIF")
    return rows


def score_formation_energy(path, cifs):
    from megnet.models import MEGNetModel
    from pymatgen.core import Structure

    model = MEGNetModel.from_file(str(path))
    return {cif.stem: float(model.predict_structure(Structure.from_file(cif)).ravel()[0]) for cif in cifs}


def score_critical_temperature(path, cifs):
    import torch
    from alignn.graphs import Graph
    from alignn.models.alignn import ALIGNN, ALIGNNConfig
    from jarvis.core.atoms import Atoms

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    with ZipFile(path) as archive:
        names = archive.namelist()
        config_files = [name for name in names if Path(name).name == "config.json"]
        checkpoints = [
            name for name in names
            if Path(name).name == "best_model.pt" or Path(name).name.startswith("checkpoint_") and name.endswith(".pt")
        ]
        if len(config_files) != 1 or not checkpoints:
            raise ValueError("The ALIGNN archive must contain config.json and a model checkpoint")
        checkpoint = next((name for name in checkpoints if Path(name).name == "best_model.pt"), checkpoints[-1])
        config = json.loads(archive.read(config_files[0]))
        state = torch.load(BytesIO(archive.read(checkpoint)), map_location="cpu")
    model = ALIGNN(ALIGNNConfig(**config["model"]))
    model.load_state_dict(state["model"])
    model.to(device).eval()
    scores = {}
    with torch.no_grad():
        for cif in cifs:
            graph, line_graph = Graph.atom_dgl_multigraph(Atoms.from_cif(str(cif)), cutoff=8.0, max_neighbors=12)
            scores[cif.stem] = float(model([graph.to(device), line_graph.to(device)]).item())
    return scores


def run_workflow(args):
    if not Path(f"{args.megnet_model}.json").is_file():
        raise FileNotFoundError(f"MEGNet model configuration missing: {args.megnet_model}.json")
    rows = generate(args)
    scores = {}
    script = str(Path(__file__).resolve())
    for stage, interpreter, model in (
        ("formation_energy", args.megnet_python, args.megnet_model),
        ("critical_temperature", args.alignn_python, args.alignn_archive),
    ):
        print(f"Running InvDesFlow {stage} predictor", flush=True)
        subprocess.run(
            [interpreter, script, stage, str(model), str(args.output)],
            cwd=args.output, check=True,
        )
        scores[stage] = json.loads((args.output / f"{stage}.json").read_text())

    with (args.output / "predictions.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("candidate", "cif", "formation_energy_eV_per_atom", "critical_temperature_K"))
        for row in rows:
            if row["status"] == "generated":
                name = row["candidate"]
                writer.writerow((name, row["cif"], scores["formation_energy"][name], scores["critical_temperature"][name]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    workflow = stages.add_parser("workflow")
    for name in ("source", "output", "bundle"):
        workflow.add_argument(name, type=Path)
    workflow.add_argument("dataset")
    for name in ("batch_size", "batches", "seed"):
        workflow.add_argument(name, type=int)
    for name in ("megnet_python", "megnet_model", "alignn_python", "alignn_archive"):
        workflow.add_argument(name, type=Path)
    workflow.add_argument("--step-lr", type=float, default=-1.0)
    predictors = {"formation_energy": score_formation_energy, "critical_temperature": score_critical_temperature}
    for stage in predictors:
        stage_parser = stages.add_parser(stage)
        stage_parser.add_argument("model", type=Path)
        stage_parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.stage == "workflow":
        run_workflow(args)
    else:
        cifs = sorted((args.output / "cifs").glob("*.cif"))
        scores = predictors[args.stage](args.model, cifs)
        if not all(math.isfinite(value) for value in scores.values()):
            raise ValueError(f"The {args.stage} predictor returned a non-finite value")
        (args.output / f"{args.stage}.json").write_text(json.dumps(scores), encoding="utf-8")


if __name__ == "__main__":
    main()
