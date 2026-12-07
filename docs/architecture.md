# Package Architecture

InvDesTool provides a common interface to pretrained models. Model assets, upstream source code, and runtime environments are configured explicitly. Benchmark scheduling, model training, and machine-learning force field stability calculations are outside the default workflow. Request evaluation metrics through the dataset workflow when needed.

Generation starts with `Model.plan`. The `doctor` command checks local files and can verify hashes. A separate Python process runs `_worker.py`, which calls the upstream sampler through a versioned adapter. The sampler does not access benchmark queues, reference structures, or previous output directories. CSP takes an exact composition. For DNG, consult the model card for supported inputs. Unconditional models such as CrystalDiT take a sample count. Conditional models accept explicit property fields.

The core package uses only the Python standard library. The model subprocess isolates upstream imports, Hydra, JAX and Torch state, and working-directory changes from the caller. `load_model` returns a handle without loading weights onto a GPU. For generation, select a physical GPU index or UUID explicitly.

Download upstream code and weights separately from the wheel. The bundled `data/models.json` contains model cards, recorded SHA256 hashes, download paths, and parameter rules. The cache groups upstream source by revision and model files by configuration. Assets marked as shared can be reused across configurations. Saved settings live in the `profiles/` directory under the selected cache.

The inference adapters live in `_vendor/`. The worker selects the configured upstream source paths at runtime. See [adapter provenance](adapter_provenance.json) for origins and file hashes.

The attempt ledger records one entry per planned candidate. Statuses include `generated`, `conversion_failed`, `generation_failed`, `unsupported_input`, and `runtime_unknown`. Timeouts and model load failures do not trigger extra sampling. Use the manifest and attempt ledger to account for the original sampling budget, including candidates absent from the successful structure list.

The worker saves raw batch output to `.pt` before checking the geometry. Use the geometry fields, CIF files, and JSON records for normal analysis. InvDesTool does not load externally supplied raw pickle files automatically. The parent process records exit status, wall-clock timeouts, and logs. Each generation call requires a new output directory to keep runs with different settings separate.

Model cards distinguish adapter integration from upstream benchmark evidence. See the [release validation record](validation.md) for package-level inference results. The shared environment recipes remain candidates pending clean installation and representative model tests.

The upstream catalog adds process-level entry points for released generators and feedback workflows. It records the resolved command, its output directory and exit status. The upstream implementation owns its candidate and training outputs.
