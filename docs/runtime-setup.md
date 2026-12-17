# InvDesTool backend installation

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

## Selecting a candidate environment

Start with Linux x86_64, Python including venv and pip, and a compatible NVIDIA driver for GPU sampling. Source distributions may require a compiler and Python development headers. The frontend only requires the Python standard library. Run `invdestool info MODEL --json` to locate source checkouts, checkpoints and additional data.

| Group | Python | Torch | Model identifiers |
|---|---|---|---|
| graph19 | 3.10 | 2.7.1 | diffcsp_pp, crystalgrw, sgfm, tfmat, symmcd, flowmm_community |
| graph2 | 3.10 | 2.7.1 | adit, chemeleon2, crys_jepa, crystalrepa, diffcrysgen, matinvent, mattergen_e, miad, omatgrpo, opal_csp, sgequidiff, zatom_1 |
| orbitol312 | 3.12 | 2.7.1 | orbitol |
| torch213 | 3.12 | 2.13.0 | zatom_2 |
| torch215 | 3.12 | 2.15.0 | wyformer |
| transformers440 | 3.10 | 2.7.1 | unigenx |
| transformers448 | 3.10 | 2.7.1 | crystalreasoner, crystallm_pi_csp, crystallm_pi_dng, llamat_2_cif, llamat_3_cif, crystext, mattergpt, plaid_pp |
| transformers453 | 3.10 | 2.7.1 | alm |

Install the per-model requirements to avoid extra packages for other models. For a shared environment use the group requirements file instead. For example, install `graph19.requirements.txt` once for all six entries in graph19. The optional constraints file fixes transitive versions without installing unrelated packages. The exported MODEL.README.txt gives commands for the individual recipe.

Torch 2.7.1 recipes target CUDA 12.8. PyG wheels must match the Torch and CUDA builds. For a different build change the PyG wheel index as well. Zatom-2 requires CUDA 13 libraries through zatom-nucleus. WyFormer requires wyckoff-transformer. UniGenX requires Transformers 4.40.1 and tokenizers 0.19.1 for the inference path. Keep the three Transformers groups separate. A newer upstream checkout may require other packages.

## Interpreting checks

The recipes target the InvDesTool inference adapters with local source trees and assets. Training, optional scoring and upstream project installation can have additional requirements. The model-specific files list direct dependencies. Group constraints were resolved with uv for the indicated Python versions on Linux x86_64. Dependency resolution alone cannot establish a minimal installation or GPU compatibility. Previous sampling checks used prepared environments with additional packages.

For extensions, `doctor --runtime` inspects package metadata and module discovery in the chosen interpreter without importing models. It reports absent packages, exact pin conflicts and Python version differences. Use a fresh environment and the supplied install commands to repair conflicts. Asset checks cover declared paths and files. Add `--verify-hashes` for listed SHA-256 digests. Manual assets without digests still require inspection. An exit status of 1 indicates failed checks. Core shared-profile comparisons are advisory because different models use different subsets of a profile. Use pip check and a small inference run to check the actual installation.
