# Model Runtime Environments

Start with `invdestool envs --model unigenx` and `invdestool doctor unigenx --runtime`. Replace `unigenx` with your model ID. [Read the diagnostic results](runtime-setup.md).

InvDesTool uses separate Python runtimes for model execution. The proposed recipes come from a read-only survey of existing interpreters using `importlib.metadata`. See [the environment inventory](environment_inventory.json) for installed versions and dependency metadata, or run `invdestool envs` to inspect the bundled recipes.

For the 31 extension entries see [runtime setup](runtime-setup.md). The two profiles below cover core entries only.

## Proposed Shared Environments

| Environment | Python and core dependencies | Model coverage |
|---|---|---|
| `legacy-cu121` | Python 3.10, Torch 2.4.1, CUDA 12.1, NumPy 1.26.4, pymatgen 2023.8.10, pytorch-lightning 1.9.5, PyG 2.5.3 | DiffCSP CSP/DNG, CrystalFlow CSP/DNG, EquiCSP, DAO-G with optional DAO-P guidance, CrysBFN-CSP, Con/cond-CDVAE, CrystaLLM, Mat2Seq, GemsDiff, and uFlowCSP. 28 configurations. |
| `modern-cu126` | Python 3.11, Torch 2.8.0, CUDA 12.6, NumPy 2.4.4, pymatgen 2026.5.4, pytorch-lightning 2.6.0, PyG 2.7.0 | Chemeleon CSP/DNG, Crystalite-CSP, OMatG CSP/DNG, Uni-3DAR-CSP, MatterGen, CrystalFormer-CSP, and CrystalDiT-DNG. 30 configurations. |

CrystalDiT uses `timm==1.0.15`, a `torchvision` build matching Torch, and `matplotlib`. Use `python=` to select an existing CrystalDiT interpreter.

The modern recipe groups JAX 0.6.2, jaxlib 0.6.2, and Haiku 0.0.15 with the Torch stack. CrystalFormer uses these packages in its own subprocess with XLA preallocation disabled. The legacy recipe includes `lightning==2.4.0` for uFlow, which imports `lightning.pytorch`. Older models import `pytorch_lightning`. The modern recipe uses `lightning==2.5.5`.

**Two environments are the minimum under the current version pins.** A single environment can install only one Torch version. The two recipes still need clean installation and GPU tests for individual models. If the JAX CUDA plugin is incompatible with the modern stack, configure a separate JAX interpreter. Install InvDesTool in either model environment or call it from a separate environment.

## Compatibility Constraints

| Dependency | Compatibility requirements |
|---|---|
| Torch and PyG extensions | Select `torch-scatter`, `torch-sparse`, and `torch-cluster` wheels built for the environment's Torch and CUDA versions. For example, `torch-scatter 2.1.2+pt24cu121` and `2.1.2+pt28cu126` target different binary interfaces. |
| pytorch-lightning and torchmetrics | The legacy stack uses 1.9.5 and 0.11.4. The modern stack uses 2.6.0 and 1.9.0. Apply version constraints when installing upstream requirements to prevent unintended upgrades. |
| NumPy and pymatgen | Legacy extensions and APIs use NumPy 1.26.4 and pymatgen 2023.8.10. Modern upstream code uses NumPy 2.4.4 and pymatgen 2026.5.4. |
| Python 3.10 and 3.11 | Use native wheels and `site-packages` from the matching interpreter. Serialized checkpoint objects can depend on the Python version as well. |
| UniCore and FlashAttention | Use the upstream UniCore implementation required by Uni-3DAR. InvDesTool includes an SDPA inference adapter and leaves extension builds to the selected runtime. |
| JAX and Torch | Check CUDA plugin, driver, and cuDNN compatibility in the target environment. |
| MatterGen and NumPy | The `np.math` compatibility alias applies only in the MatterGen subprocess. Use the `pt28cu126` builds of the sparse and cluster extensions for the modern environment. |

InvDesTool runs each generation call in a separate process, so upstream `src` imports, Hydra resolvers, and `os.chdir` calls stay local to that process. Incompatible binary versions still require separate environments. CrystalFlow and DiffCSP both use the `diffcsp` package name. They can share compatible dependencies because the worker puts the selected source directory first on its import path for each run.

## Set Up a Runtime

Export the requirements, then create isolated virtual environments using the matching Python versions.

```bash
invdestool envs --export ./runtime-recipes

python3.10 -m venv ./runtime-legacy
python3.11 -m venv ./runtime-modern

./runtime-legacy/bin/python -m pip install -r runtime-recipes/legacy-cu121.requirements.txt
./runtime-modern/bin/python -m pip install -r runtime-recipes/modern-cu126.requirements.txt
```

The recipes pin core packages. Consult each model card and pinned source revision for model-specific dependencies, including the upstream UniCore source or matching wheels. Run `pip check` to validate installed package metadata and use a small test generation to verify the selected runtime.

Save the interpreter for an environment group or override it for an individual model. You can also point InvDesTool at an existing compatible environment.

```bash
invdestool configure-runtime legacy-cu121 --python /your/runtime-legacy/bin/python
invdestool configure-runtime modern-cu126 --python /your/runtime-modern/bin/python

invdestool configure diffcsp \
  --model-path /your/models/diffcsp/mp_csp --source-path /your/repos/DiffCSP

invdestool configure dng_crystaldit_mp20 --python /your/crystaldit/bin/python
invdestool doctor dng_crystaldit_mp20 --verify-hashes --runtime
```

Interpreter selection starts with the Python path supplied for the call, then uses the saved model interpreter, the saved environment group interpreter, or the Python running InvDesTool. `invdestool info MODEL` displays the selected interpreter, the core versions from the original runtime, and additional dependencies. `doctor --runtime` checks whether required modules are available.
