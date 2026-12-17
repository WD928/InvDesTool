# InvDesTool

<img src="https://raw.githubusercontent.com/WD928/InvDesTool/main/logo.png" alt="InvDesTool logo" width="300">

InvDesTool is a Python toolkit for inverse materials design. It provides a common interface to pretrained inorganic crystal generators for crystal structure prediction (CSP) and de novo generation (DNG).

**InvDesToolTeam** at the School of Physics, Renmin University of China, develops and maintains InvDesTool. CSP generates candidate crystal structures for a specified composition. DNG generates new structures using the inputs and conditions supported by the selected model. Both tasks use the same Python API and command-line interface.

## Install from PyPI

Use Python 3.10 or later for the InvDesTool front end. Each model can use its own Python interpreter.

```bash
python -m pip install --upgrade InvDesTool
```

**0.3.2 dependency fix.** The LLaMat-2-CIF and LLaMat-3-CIF recipes include `peft==0.15.2`. MatterGPT can load without PEFT. Re-export old recipes to pick up the changes.

## Check a model's environment

Before downloading weights, check the recommended Python version and dependencies for your model. These commands run on a CPU with InvDesTool 0.3.1 or later.

```bash
# Look up the requirements
invdestool envs --model unigenx

# Check the Python environment running InvDesTool
invdestool doctor unigenx --runtime
```

Replace `unigenx` with the model ID. Find IDs with `invdestool models --runnable` and `invdestool extensions`. To check another interpreter, append `--python /path/to/bin/python` to the doctor command.

- **Extension entries** — Check `missing_packages`, `version_conflicts` and `python_matches_recipe`. If `runtime_ready` is true but `ready` is false, inspect `missing_assets` and `corrupt_files`. The `install` field lists setup commands.
- **Core configurations** — Review `checks` for model-specific issues. Differences in `shared_profile_comparison` are advisory because the profile includes packages for other models.

A missing checkpoint can cause exit code 1 even when the environment checks pass. These checks do not run GPU inference.

### Set up UniGenX in a new environment

Look up the packages for a model before downloading its weights. The 62 core configurations have two shared profiles. The 31 extension entries have individual dependency lists and eight candidate groups for users who want to share environments.

```bash
invdestool envs --export ./runtime-recipes
python3.10 -m venv .venv-unigenx
.venv-unigenx/bin/python -m pip install --upgrade pip
.venv-unigenx/bin/python -m pip install -r runtime-recipes/unigenx.requirements.txt -c runtime-recipes/transformers440.constraints.txt
.venv-unigenx/bin/python -m pip check
invdestool doctor unigenx --runtime --python .venv-unigenx/bin/python
```

Use a new export directory. The last command reports missing source and weight paths until you supply the assets. Check `runtime_ready` separately. Pass the same `--python`, `--source-path`, `--model-path` and `--data-path` to doctor and generate. The [runtime guide](https://github.com/WD928/InvDesTool/blob/main/docs/runtime-setup.md) lists the groups, prerequisites and verification limits.

## Model coverage

InvDesTool 0.3.0 brings **49 model families** to the same Python and command-line generation interface. Researchers can now try UniGenX and OPAL-CSP on a chosen composition or sample new crystals with DiffCSP++ and SGFM using the same `generate` command.

- **21 newly listed models** — DiffCSP++, UniGenX, CrystalGRW, SGEquiDiff, SGFM, OPAL-CSP, CrystalReasoner, MiAD, CrystaLLM-π, ALM, WyFormer, Zatom-1, Zatom-2, LLaMat-2-CIF, LLaMat-3-CIF, OMatGRPO, CrysText, MatterGPT, Crys-JEPA, DiffCrysGen and MatterGen-E.
- **6 projects with existing upstream launchers** now support `generate` directly — Orbitol, CrystalREPA, TFMat, Chemeleon2, PLaID++ and MatInvent.
- **3 previously catalogued candidates** now have generation adapters — ADiT, SymmCD and FlowMM with community weights.

| Generation interface | Families | CSP | DNG | Total entries |
|---|---:|---:|---:|---:|
| Core registry | 19 | 31 | 31 | 62 |
| New adapters | 30 | 6 | 25 | 31 |
| Total | 49 | 37 | 56 | 93 |

CrystaLLM-π has separate entries for crystal structure prediction (CSP) and de novo generation (DNG). The totals exclude research-only listings and separate upstream commands. Family names follow the InvDesTool registry.

[Release notes and validation results](https://github.com/WD928/InvDesTool/blob/main/docs/release-0.3.0.md)

## Try a new model

Use `invdestool extensions` to list the 31 new entries and `invdestool info unigenx --json` to inspect one. Preview a request before downloading weights or allocating a GPU. [Setup, asset layout and limitations](https://github.com/WD928/InvDesTool/blob/main/docs/extensions.md)

```python
import invdestool as idt
plan = idt.generate("unigenx", "Ti2O4", num_samples=4, seed=1020, dry_run=True)
print(plan["missing"])
```

## Features

- **Run models through a common interface.** Choose from 62 core configurations and 31 extension entries. Model cards document papers, DOIs, input conditions, and default parameters. [Model reference][models]
- **Use your own datasets.** Generate candidates in batches from JSON files or Python lists, with optional per-sample candidate counts. Include reference crystal structures to evaluate structural matches. [Dataset format][datasets]
- **Manage weights and runtime environments.** Use a local model library, download assets on demand, resume interrupted transfers, and reuse shared files. You can select a separate Python interpreter for each model. [Runtime configuration][environments]
- **Trace generation results.** Each run records its configuration, exports successful structures as CIF files, and logs every candidate attempt. [Release validation][validation]

## Additional Generators and Inverse-Design Workflows

The upstream catalog uses the 2026-12-01 snapshot. It covers Orbitol, CrystalREPA, PLaID++, TFMat, InvDesFlow, MatInvent, OMatG-IRL, Chemeleon2, CrystalFormer-RL, matgen-BO and MatAgent. Each entry lists reference source, papers, required settings and upstream assets.

```bash
invdestool upstream-list
invdestool upstream-info invdesflow
```

Use `--source-path` for a local upstream checkout and `--set NAME=/path/to/asset` for the files or directories listed by `upstream-info`. InvDesTool uses the paths supplied and checks them before launching the upstream command. Dry runs resolve the command and report missing paths. To execute with prepared assets, omit `--dry-run` and use `--gpu` to select the visible GPU when needed. Supply additional upstream command-line tokens with repeated `--arg=TOKEN` options. The run directory stores the request, process log and exit status. Each entry uses its upstream data and output formats.

For MatInvent, select the `mattergen_base` directory containing `config.yaml` and `last.ckpt`. For DiffCSP, use `diffcsp_mp20` containing `hparams.yaml` and `last.ckpt`, and select `model=diffcsp`. Set `reference_path` to `reference_MP2020correction.gz` for the default structure filter. Download these files from the [MatInvent model repository](https://huggingface.co/jwchen25/MatInvent). If either path is omitted, the corresponding upstream loader can fetch the asset from Hugging Face. Some rewards have additional assets described in the upstream project.

```bash
invdestool upstream-run matinvent \
  --source-path /path/to/matinvent --python /path/to/env/bin/python \
  --output ./matinvent-hhi --set model=mattergen --set reward=hhi \
  --set model_path=/path/to/mattergen_base \
  --set reference_path=/path/to/reference_MP2020correction.gz --dry-run
```

PLaID++ accepts `checkpoint` for the local adapter and `qwen_dir` for a directory containing `qwen-local/Qwen2.5-7b` and `qwen-local/Qwen2.5-7b-tokenizer`. The two subdirectories can be symbolic links to existing local model and tokenizer folders. Supplying `qwen_dir` selects the upstream local-loading mode. TFMat DNG accepts `text_encoder` for a local MatSciBERT directory. Chemeleon2's reward-guided entry accepts `checkpoint` and `vae` for the latent diffusion and autoencoder files. MatAgent uses weights placed at the locations specified by its upstream checkout.

The original [InvDesFlow](https://github.com/xqh19970407/InvDesFlow) workflow generates crystals with its DiffCSP backend and evaluates them with MEGNet for formation energy and ALIGNN for superconducting critical temperature. Install the three libraries in their respective environments. Supply a DiffCSP run directory with `hparams.yaml` and a generation checkpoint, the MEGNet model file and its adjacent `.json` configuration, and the ALIGNN `jv_supercon_tc_alignn` model archive. The workflow writes CIFs and `predictions.csv`. The default `mp_20` is an atom-count distribution and sampling preset. For a custom dataset, use the upstream instructions to prepare its distribution and set `dataset` to its name.

```bash
invdestool upstream-run invdesflow \
  --source-path ./InvDesFlow --python /path/to/diffcsp/bin/python \
  --output ./invdesflow-screening --set generator_bundle=./generator-run \
  --set megnet_python=/path/to/megnet/bin/python \
  --set megnet_model=./megnet_formation_energy.hdf5 \
  --set alignn_python=/path/to/alignn/bin/python \
  --set alignn_archive=./jv_supercon_tc_alignn.zip --dry-run
```

MatAgent accepts `--api-url` or `OPENAI_BASE_URL` for an OpenAI-compatible endpoint. Load the key into `OPENAI_API_KEY` or pass another environment variable name via `--api-key-env`. The launcher passes the key to the child process through its environment.

## Python Quickstart

Run these examples in a standard Python environment to preview generation plans.

```python
import invdestool as idt

plan = idt.run("crystalite_mp20", "invdestool-demo", num_samples=2, batch_size=2, dry_run=True)
print(plan["dataset"], plan["planned_batches"])

models = idt.list_models(task="CSP", runnable=True)
guide = idt.model_info("diffcsp")
print(guide["papers"], guide["parameters"])
print(guide["installation"]["files"])
csp_plan = idt.generate("crystalite_mp20", "Li2O", dry_run=True)
dng_plan = idt.generate("dng_diffcsp_mp20", num_atoms=12, dry_run=True)
crystaldit_plan = idt.generate("dng_crystaldit_mp20", num_samples=4, dry_run=True)
guided_plan = idt.generate("dao_mp20_guided", "Li2O", dry_run=True)
```

To run generation, use the model's runtime environment or pass its Python interpreter with `python=`. Set `download=True` to fetch missing weights and source code from the locations listed in the model card. Use `model_path=` and `source_path=` for local assets. [Runtime setup][environments]

```python
result = idt.generate("crystalite_mp20", "Li2O", num_samples=4, gpu=0, download=True)
print(result.output_dir)
print(result.structures)
```

Each run creates its own output directory under `runs/` in the cache. Use `output_dir=` to specify a new output directory and `result.attempts` to inspect individual attempts. With `dry_run=True`, InvDesTool validates inputs, conditions, and parameters and returns the plan.

## Batch Generation and Evaluation

Once the runtime is ready, a single call can generate candidates for an entire dataset, write CIF files, and summarize metrics.

```python
result = idt.run("crystalite_mp20", "invdestool-demo", num_samples=2, batch_size=2, gpu=0, download=True)
print(result.metrics)
print(result.samples[0]["candidates"])
```

The bundled `invdestool-demo` dataset has three ICTS samples. `num_samples=2` allocates two candidates per sample for a total of six attempts. `batch_size=2` sends at most two candidates to the model per batch. To use your own dataset, replace the dataset name with a JSON file path or a Python list of samples.

If any sample specifies `num_samples`, samples without a count use the largest explicit count in the dataset. If every sample omits the count, the call-level `num_samples` applies to all samples. [Dataset format, examples, and metrics][datasets]

## Explore Models and Parameters

```bash
invdestool models
invdestool models --task CSP
invdestool models --task DNG --runnable
invdestool info diffcsp
invdestool info dng_omatg_Linear-ODE --json
invdestool envs
```

Each configuration has a model card with authors, papers, DOIs, inputs and units, adjustable and fixed parameters, runtime requirements, and file layout. The cards label verified arXiv DOIs separately and link to the EquiCSP proceedings. `Con-CDVAE` and `cond-CDVAE` have separate model cards. [Model reference][models]

## Use Local Weights

Configure a single root directory for your model library. InvDesTool looks for each bundle under `family/training-dataset/task/configuration-id/`. Keep the checkpoint, configuration files, and other required assets together. The default model library is the `models/` directory within the cache. Crystalite's two configurations use `crystalite/mp20/csp/crystalite_mp20/` and `crystalite/mpts52/csp/crystalite_mpts52/`.

Saved paths for individual models take precedence over the library layout. Existing flat `<model-id>/` directories are also supported. You can keep `source/` and `data/` within a model directory, with explicitly configured `--source-path` and `--data-path` taking priority. Run `invdestool info MODEL` to see the resolved local paths, training dataset, and required files.

```bash
invdestool configure-models-dir ~/crystal-models
invdestool configure-runtime legacy-cu121 --python /your/envs/legacy/bin/python

invdestool configure diffcsp \
  --model-path /your/models/diffcsp/mp_csp \
  --source-path /your/repos/DiffCSP

# Check files and the interpreter. --runtime checks module availability only.
invdestool doctor diffcsp --verify-hashes --runtime

invdestool generate diffcsp --formula Li2O --num-samples 4 \
  --param step_lr=0.00001 --seed 42 --batch-size 4 \
  --gpu 0 --output ./runs/diffcsp_li2o
```

`Li4O2` preserves the requested six-atom composition by default. Supply multiple inputs by repeating `--formula` or by passing a JSON file with `--input`. The CrystalFormer model card documents its reduced-composition input convention.

## Download Model Assets

Use `download`, `--download`, or `download=True` in Python to fetch model files explicitly. Use `--dry-run` or `dry_run=True` to preview the plan offline.

```bash
# Preview filenames, sources, sizes, checksums, and local destinations.
invdestool download crystalite_mp20 --dry-run

# Use $INVDESTOOL_CACHE, $XDG_CACHE_HOME/invdestool, or ~/.cache/invdestool.
invdestool download crystalite_mp20

# Fetch available weights and report where to place the source code.
invdestool download dng_crystaldit_mp20 --available-only

# Use a custom cache with the usual hierarchy under models/.
invdestool download crystalite_mp20 --cache-dir /your/crystal-cache

# Or specify the model and source directories directly.
invdestool download crystalite_mp20 \
  --model-path /your/models/crystalite/mp20 \
  --source-path /your/repos/crystalite
```

Assets for 42 configurations can be downloaded automatically. The other 20 configurations include manual steps, with the upstream location, version, filename, and destination listed in the model card. If a transfer is interrupted, InvDesTool keeps the `.part` file and reports how many bytes it received. Repeat the same command with the same cache to resume when the server supports HTTP Range requests. InvDesTool verifies the SHA-256 checksum after receiving the full file.

### InvDesFlow-AL checkpoints

Use `invdestool generate` with `invdesflow_al_mp20`, `invdesflow_al_mpts52`, or `invdesflow_al_perov5` for CSP, or `invdesflow_al_dng` for DNG. Pass the downloaded checkpoint through `--model-path` and provide a compatible DiffCSP model implementation through `--source-path`. CSP takes `--formula` and DNG takes `--num-atoms`. The model cards list the file for each checkpoint and the validation status. [Released checkpoints](https://zenodo.org/records/15469341)

Configurations that use the same cache reuse release archives, weights, configuration files, and data by SHA-256. They also reuse source archives by pinned download URL. Each configuration directory contains the files it needs.

Install runtime dependencies in separate environments. Run `invdestool envs --export ./runtime-recipes` to export the requirements for core and extension environments. Use `configure-runtime` to save a Python interpreter for a group or `configure MODEL --python` to override it for one model. You can also point InvDesTool to an existing compatible environment. [Runtime setup][environments]

On Linux x86_64, use a matching Python interpreter with `invdestool download MODEL --with-deps` or `model.download(with_deps=True)` to download prebuilt wheels for the shared runtime. InvDesTool saves the wheels and `requirements.txt` under `runtimes/<profile>/` in the cache for later installation. Follow the model card for model-specific source dependencies. On macOS, you can download model assets and inspect the runtime requirements offline with `invdestool download MODEL --dry-run`.

## Python API

```python
from invdestool import configure_models_dir, configure_runtime, list_models, model_info, load_model

models = list_models(task="CSP")
card = model_info("diffcsp")
print(card["parameters"])
configure_models_dir("~/crystal-models")
configure_runtime("legacy-cu121", python="/your/envs/legacy/bin/python")

model = load_model(
    "diffcsp",
    download=False,
    model_path="/your/models/diffcsp/mp_csp",
    source_path="/your/repos/DiffCSP",
    python="/your/envs/legacy/bin/python",
    sampling_parameters={"step_lr": 1e-5},
)

# Preview the request offline in the calling process.
plan = model.generate(
    compositions=["Li2O", {"Si": 2}],
    num_samples=4,
    gpu=0,
    output_dir="./runs/example",
    dry_run=True,
)

# Run generation and write results to a new output directory.
result = model.generate(
    compositions="Li2O", num_samples=4, seed=42,
    gpu=0, output_dir="./runs/diffcsp_example",
)
print(result.manifest)
structures = result.structures        # List of geometry dictionaries.
attempts = result.attempts            # All attempts, including failures and unknown outcomes.
# structures_pm = result.to_pymatgen()  # Requires pymatgen in the calling environment.
```

Use `load_model("crystalite_mp20", download=True, cache_dir="/your/cache", python="/your/envs/modern/bin/python")` to fetch missing assets. Use `download=False` when the required assets are already available locally.

## DNG and Conditional Models

```bash
invdestool generate dng_diffcsp_mp20 --num-atoms 12 --num-samples 8 \
  --gpu 0 --output ./runs/dng_diffcsp

invdestool generate cond_mp20 --formula C4 \
  --conditions '{"pressure_GPa": 0.0}' \
  --param n_step_each=100 --gpu 0 --output ./runs/cond_c4

invdestool generate con_default_material_conditions --formula Li2O \
  --conditions '{"formation_energy_per_atom": -2.0}' \
  --gpu 0 --output ./runs/con_li2o
```

Con-CDVAE requires an explicit formation energy. The `full` variant requires six conditions. The `less` variant uses the upstream training prior for omitted optional conditions, and InvDesTool derives the atom count from the request when it is known. If the model needs the upstream training property table, use `--data-path` to point to the data directory containing `mp4conz/train.csv`. `crystal_system` uses the authors' integer encoding from **0 to 6**. The `cond-CDVAE` adapter processes pressure using the published scaler and preserves extrapolated inputs.

For DNG, each entry in a `num_atoms` list represents one attempt. Pair a single atom count with `num_samples` to request multiple attempts at that size. The current MatterGen adapter uses the native generation interface with an empty set of property conditions.

Use `num_samples` to set the number of attempts for CrystalDiT MP20. The model determines the composition and atom count, with a native limit of 20 slots. Pass the matching `source_path=`, then set `download=True` to fetch the published weights. The four guided DAO-G configurations pair an MP20 or MPTS52 generator with standard or deduplicated DAO-P. Point `model_path=` to the DAO-G asset root that contains both the generator and guider subdirectories. Use `idt.get_model(model_id)["files"]` to look up the required relative paths.

## Runtime and Outputs

The core package uses the Python standard library, so you can install it directly in a model environment. A dependency survey of nine runtime entry points identified two proposed shared environments, with a three-environment option that keeps JAX separate. The proposed environments are pending validation. [Compatibility notes and installation recipes][environments]

Each model call runs in a separate subprocess with the selected Python interpreter. For GPU runs, you select the physical device and manage scheduling. InvDesTool sets `CUDA_DEVICE_ORDER=PCI_BUS_ID` and `CUDA_VISIBLE_DEVICES` for the child process, where the selected GPU is available as `cuda:0`. The parent process enforces the wall-clock limit set by `--timeout`.

Each run gets a new output directory with `request.json`, `manifest.json`, `attempts.json`, `runtime.log`, raw `.pt` outputs for each batch, and CIF files for successful structures. InvDesTool follows the requested attempt budget and keeps failed and unknown outcomes in the original denominator. Geometry conversion checks whether a candidate can be exported. Assess thermodynamic stability separately. The raw tensors come from the selected runtime environment. Use the CIF and JSON outputs when sharing results.

## Development and Reporting Issues

Run these commands from the repository root to install the package locally, run the test suite, and build a wheel.

```bash
python -m pip install .
# CPU-only tests for the API, downloads, and subprocess handling.
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
python -m pip wheel . --no-deps -w dist
```

When reporting an issue, include your InvDesTool and Python versions, operating system, model ID, a command that reproduces the issue, and the error output.

## Citation and Licensing

For research use, record the InvDesTool version and cite the papers for the models you run. [Model reference][models]

The toolkit code is distributed under the MIT License. [LICENSE][license]

The bundled demonstration data are licensed under CC BY 4.0. The notice documents their source and modifications. [NOTICE][notice]

Third-party model source code, weights, and datasets are subject to their upstream licenses. [Adapter provenance][provenance]

[datasets]: https://github.com/WD928/InvDesTool/blob/main/docs/datasets.md
[environments]: https://github.com/WD928/InvDesTool/blob/main/docs/environments.md
[license]: https://github.com/WD928/InvDesTool/blob/main/LICENSE
[models]: https://github.com/WD928/InvDesTool/blob/main/docs/models.md
[notice]: https://github.com/WD928/InvDesTool/blob/main/NOTICE
[provenance]: https://github.com/WD928/InvDesTool/blob/main/docs/adapter_provenance.json
[validation]: https://github.com/WD928/InvDesTool/blob/main/docs/validation.md
