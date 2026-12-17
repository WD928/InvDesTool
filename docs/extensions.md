# Local generation adapters

InvDesTool 0.3.0 adds 31 generation entries across 30 families. CrystaLLM-π has separate CSP and DNG modes. These adapters are available through Python and command-line generation. They have separate discovery and do not yet support dataset runs or automatic environment installation.

Install the local wheel and select a Linux interpreter with the model's own dependencies. Install pymatgen in that environment for geometry validation and CIF export, and ASE for extended XYZ files. The frontend remains standard-library only. Use trusted source and checkpoint files. Each model runs as a subprocess with the selected GPU. A dry run does not import the model.

```bash
python -m pip install ./invdestool-0.3.2-py3-none-any.whl
invdestool extensions
invdestool info unigenx --json
invdestool generate unigenx --formula Ti2O4 --num-samples 4 --seed 1020 \
  --model-path /models/unigenx --source-path /src/unigenx \
  --python /envs/unigenx/bin/python --output ./ti-run --dry-run
```

Use a new output directory. To perform sampling with the prepared environment, remove `--dry-run` and specify `--gpu` with the allocated index. The UniGenX checkpoint directory must contain `csp_mp20.pt`. Each model accepts its own weights directory through `model_path` and, where listed, its source checkout through `source_path`. Set `data_path` or `INVDES_ASSETS` to the root of the paths in the table. Paths supplied explicitly override the defaults. The directory names below are relative staging locations. The root can be anywhere. A missing list checks path existence only. Check the release instructions for checkpoint filenames and optional dependencies. Source links identify projects or release bundles where recorded. The archive contains no pretrained weights.

```python
import invdestool as idt

for card in idt.list_extensions():
    print(card["id"], card["required_conditions"], card["sources"])
plan = idt.generate("tfmat", "Ga4Te4", conditions={"material_id":"mp-10009"},
                    num_samples=2, dry_run=True)
print(plan["assets"], plan["missing"])
```

Each CSP request takes one unreduced composition. DNG uses the backend's distribution. The extension interface accepts a count and a requested seed. Native code controls batching, and individual upstream libraries may use their own randomness. The records in `attempts.json` retain sampler failures. Converted structures are under `cifs/`. Inspect `native/` for the original output, including native representations and property data. A count discrepancy raises an error. A successful dry run or a check of saved files does not demonstrate GPU inference.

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

## Scope and preparation

- OPAL-CSP selects the first MP-20 test case matching the exact atom counts. TFMat requires an MP-20 material ID present in its published formula-embedding archive. CrysText requires a user-supplied `space_group` from 1 to 230.
- MatterGPT uses the pilot property pair (formation energy −1, band gap 2) and records SLICES. WyFormer records Wyckoff representations. Both need downstream decoding for full crystal geometries.
- MatInvent uses its MatterGen base checkpoint with the CrystalREPA generation script. CrystalREPA uses the DPA-3.1 3M variant. MatterGen-E uses the joint atomic DOS checkpoint. Chemeleon2 uses the MP-20 base generator. FlowMM uses community weights from ESSFlow.
- Zatom-1 and ADiT need prepared MP-20 count tensors. Zatom-2 and FlowMM use an array of training cell sizes. SymmCD uses precomputed atom and site marginals and a two-column CSV of space group and asymmetric site counts. Crys-JEPA needs a prepared data and logs tree including the matrix scaler. ALM needs the MatterGen bridge and base weights. These derived files must be prepared separately.
- Validation covered request planning and CPU checks. Full inference with these packaged adapters remains unverified. Use manual setup for files outside the manifest. Use the same release layout as the corresponding sampler.

## Weight downloads

Use `invdestool download unigenx --model-path /models/unigenx --dry-run` to see file URLs, target names, byte counts and SHA-256 digests. Remove the preview flag to fetch listed files or call `invdestool.download_extension("unigenx", model_path="/models/unigenx")`. Set HF_ENDPOINT for a compatible mirror. The generate command also accepts --download. Manually provision code, data, extra dependencies and any weights outside the file list. For projects with no file manifest, follow the release links below and pass the local directory with --model-path or model_path. A project link may point to download instructions or prerequisites.

## Asset layout

| Family | ID | Task | Weight directory | Source or module | Extra assets | Manual links | Pinned files |
|---|---|---|---|---|---|---|---|
| DiffCSP++ | diffcsp_pp | DNG | weights/diffcsp_pp/mp_gen | sources/queued_20261211/diffcsp_pp | weights/miad/datasets/MP-20/train.csv | [source 1](https://github.com/jiaor17/DiffCSP-PP/tree/e82e7ffa7cb2a383bde69b067a343ca137d73e47) | 0 |
| UniGenX | unigenx | CSP | weights/unigenx | sources/public_20261211/unigenx | — | [source 1](https://huggingface.co/unigenx/UniGenX) [source 2](https://github.com/UniGenX-Team/UniGenX) | 1 |
| CrystalGRW | crystalgrw | DNG | weights/crystalgrw/pretrained_mp20_2024-09-24 | sources/public_20261211/crystalgrw_194923a | — | [source 1](https://zenodo.org/records/14948252) | 0 |
| SGEquiDiff | sgequidiff | DNG | weights/sgequidiff/checkpoints/mp_20 | sources/public_20261211/sgequidiff_min | — | [source 1](https://github.com/rees-c/sgequidiff) | 0 |
| SGFM | sgfm | DNG | weights/sgfm/mp20/dng | sources/public_20261211/sgfm_min | weights/miad/datasets/MP-20/train.csv | [source 1](https://github.com/omri1348/SGFM) | 0 |
| OPAL-CSP | opal_csp | CSP | weights/opal_csp | sources/queued_20261211/opal_csp/OPAL-CSP | sources/queued_20261211/fairchem | [source 1](https://huggingface.co/gf-gonzalez/OPAL-CSP/tree/891e28548dc003ec939a739fd6e956608a2f678b) [source 2](https://github.com/BCV-Uniandes/OPAL/tree/38af18f1836efb28b82b7bed2b7c137e3f99d8d4) | 1 |
| CrystalReasoner | crystalreasoner | CSP | weights/crystalreasoner | Installed module | — | [source 1](https://huggingface.co/CrystalReasoner/Qwen2.5-3B-CrysReas/tree/8c8386c66dbc79281093720da921f4b43c839704) | 12 |
| MiAD | miad | DNG | weights/miad | sources/public_20261211/miad | — | [source 1](https://github.com/andrey-okhotin/miad) | 0 |
| CrystaLLM-π | crystallm_pi_csp | CSP | weights/crystallm_pi_mp20 | sources/public_20261211/crystallm_pi | — | [source 1](https://huggingface.co/c-bone/CrystaLLM-pi_mp_20_base) | 5 |
| CrystaLLM-π | crystallm_pi_dng | DNG | weights/crystallm_pi_mp20 | sources/public_20261211/crystallm_pi | — | [source 1](https://huggingface.co/c-bone/CrystaLLM-pi_mp_20_base) | 5 |
| ALM | alm | DNG | weights/alm | sources/public_20261211/alm | extend16/retry/mattergen-a245cf2b7538eea6d873e6430b0e30c56d26c60e<br>extend16/retry/mgbase | [source 1](https://huggingface.co/LearningMatter/AtomisticLanguageModels/tree/2400b987372f50c2d61c3cc88a48cadda4e622b7) [source 2](https://huggingface.co/Qwen/Qwen3-8B/tree/b968826d9c46dd6066d109eabc6255188de91218) | 0 |
| WyFormer | wyformer | DNG | weights/wyformer | Installed module | — | [source 1](https://huggingface.co/SymmetryAdvantage/WyFormer-LeMat/tree/192763796488f9e4f31b76922b374d54ff30667a) | 10 |
| Zatom-1 | zatom_1 | DNG | weights/zatom/Zatom-1 | extend16/Zatom | extend16/retry/adata | [source 1](https://huggingface.co/Zatom-AI/Zatom-1/tree/9c8bade896a530c1e4fa047c035652aec0bc1db9) | 1 |
| Zatom-2 | zatom_2 | DNG | weights/zatom/Zatom-2 | Installed module | extend16/mp20_train_counts.json | [source 1](https://huggingface.co/Zatom-AI/Zatom-2/tree/4e0263b3fc39666f7c93c47035b76e952e5d7e91) | 1 |
| LLaMat-2-CIF | llamat_2_cif | DNG | weights/llamat/llamat-2-cif | Installed module | — | [source 1](https://huggingface.co/m3rg-iitd/llamat-2-cif/tree/896278c804dc0c0dea333e69cb032b83ec972d36) | 13 |
| LLaMat-3-CIF | llamat_3_cif | DNG | weights/llamat/llamat-3-cif | Installed module | — | [source 1](https://huggingface.co/m3rg-iitd/llamat-3-cif/tree/847ed6cebdd4adff1fabe2ead1e04edc301ae63e) | 14 |
| OMatGRPO | omatgrpo | DNG | weights/omatgrpo | extend16/OMatGRPO-main | weights/crys_jepa/data/base/mp_20/val.csv.gz | [source 1](https://huggingface.co/paprakash/OMatGRPO/tree/2d38ebb6c0c94848270485d4cf6cf6c187f4fc05) | 2 |
| CrysText | crystext | CSP | weights/crystext | extend16/CrysText | — | [source 1](https://huggingface.co/truptimohanty/CrysText/tree/2501a22276a38e42d5d9bd05083010b2dd8f571a) [source 2](https://huggingface.co/truptimohanty/CrysText-RL/tree/96bae55747667049e473d75a232b0c052999899f) [source 3](https://huggingface.co/truptimohanty/CrysText_Ehull_Mistral/tree/c2d327b97e908cf104ba8842c8b3b82e0406f975) [source 4](https://huggingface.co/truptimohanty/CrysText_Ehull_LLaMA/tree/6b28a2bde6b06c2623ac71fe1bd991d4c628974c) [source 5](https://huggingface.co/unsloth/mistral-7b-v0.3-bnb-4bit/tree/cd23ad17d3fbbd4fce2ad35e61ae612e6052b4b5) [source 6](https://huggingface.co/unsloth/Meta-Llama-3.1-8B-bnb-4bit/tree/70d37f62f4f475a5a42dbbd5b7aad38f420e0960) | 23 |
| MatterGPT | mattergpt | DNG | weights/mattergpt | Installed module | — | [source 1](https://huggingface.co/xiaohang07/MatterGPT/tree/ee83624d85e5e60e6a8f48bc72bf2663f87273cd) | 8 |
| Crys-JEPA | crys_jepa | DNG | weights/crys_jepa | extend16/Crys_JEPA-main | extend16/jepa | [source 1](https://huggingface.co/datasets/liun-online/Crys_JEPA/tree/ad9bdac5cfd49188174617a2c11de48baad1d329) | 0 |
| DiffCrysGen | diffcrysgen | DNG | weights/diffcrysgen | extend16/DiffCrysGen | — | [source 1](https://github.com/SouravMal/DiffCrysGen) | 0 |
| MatterGen-E | mattergen_e | DNG | weights/mattergen_e/atomic_dos_joint_model_mp_20 | extend16/mattergen-e- | — | [source 1](https://github.com/nmdl-mizo/mattergen-e-) | 0 |
| Orbitol | orbitol | DNG | weights/orbitol | sources/orbitol | — | [source 1](https://huggingface.co/stases/orbitol/tree/0df0e17ce04a39ab78fb6c3a74dcce4a05495a6c) | 16 |
| CrystalREPA | crystalrepa | DNG | weights/crystalrepa | sources/crystalrepa | — | [source 1](https://huggingface.co/CyrilPKU/CrystalREPA-Models/tree/d99317b1783ca2726f4368db23319ab886d2be81) | 3 |
| MatInvent | matinvent | DNG | weights/matinvent | sources/crystalrepa | — | [source 1](https://huggingface.co/jwchen25/MatInvent/tree/b192d079a52d16403fcbbb26b73078d23f9e86c2) [source 2](https://zenodo.org/records/22770457) | 0 |
| TFMat | tfmat | CSP | weights/tfmat | sources/tfmat | — | [source 1](https://huggingface.co/datasets/littlepeachs/TFMat) | 2 |
| Chemeleon2 | chemeleon2 | DNG | weights/chemeleon2 | sources/queued_20261211/chemeleon2 | — | [source 1](https://huggingface.co/hspark1212/chemeleon2-checkpoints/tree/8147e29a0d42697f3af6dd24615b9f036891bde4) [source 2](https://github.com/hspark1212/chemeleon2/tree/918378075b6d1152167990db4ce5acbd2129ab6c) | 2 |
| PLaID++ | plaid_pp | DNG | weights/plaid | sources/plaid_model | weights/qwen2_5_7b<br>qwen_assets.json | [source 1](https://huggingface.co/HOPE-Lab-HMC/PLaID/tree/91f3acacc43bbcc5256f50f1f92badfdcc323094) | 7 |
| ADiT | adit | DNG | weights/adit | sources/public_20261211/adit | extend16/retry/adata | [source 1](https://huggingface.co/chaitjo/all-atom-diffusion-transformer/tree/49ee17be088855ffed4ab8145f194e7a3c8b8879) | 3 |
| SymmCD | symmcd | DNG | weights/symmetric_cd | extend16/SymmCD-master | extend16/retry/atom.alt<br>extend16/retry/site.alt<br>extend16/retry/stats.csv | [source 1](https://huggingface.co/dnllvy/symmcd/tree/9952d732429d552a679db029bead30081117c929) | 2 |
| FlowMM | flowmm_community | DNG | weights/flowmm_essflow | extend16/flowmm | extend16/riemannian-fm<br>extend16/Zatom<br>extend16/mp20_train_counts.json | [source 1](https://github.com/Adhithyan8/essflow) | 0 |

### Notes on the four retried backends

- DiffCSP++ and SGFM prepare symmetry templates from the MP-20 training split before sampling. Allow time for all 27,136 records when setting a timeout. Set `INVDESTOOL_PREPROCESS_WORKERS` to a positive integer to control CPU parallelism (default 4). The local tests used 14 workers for DiffCSP++ and 12 for SGFM.
- Use the UniGenX backend environment with `transformers==4.40.1` and `tokenizers==0.19.1`. Newer Transformers releases can fail on `cache_position`. The adapter handles older checkpoint argument objects in the inference subprocess.
- WyFormer needs the installed wyckoff_transformer package. The adapter disables Torch compilation by default. It checks the processor file by SHA-256 and extracts the intact JSON object from the known malformed release into a private directory. Other versions pass through unchanged. The original weights directory stays intact.
