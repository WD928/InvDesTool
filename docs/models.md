# InvDesTool模型手册

安装后可用 `invdestool info MODEL` 查看任一配置，或用 `invdestool.model_info("MODEL")` 获取同一份结构化信息。
这里的 `$CACHE` 依次取 `INVDESTOOL_CACHE`、`$XDG_CACHE_HOME/invdestool` 或 `~/.cache/invdestool`。`invdestool info` 显示本机解析出的实际路径。
模型库按 `家族/训练数据/任务/配置 ID` 分层。可用 `invdestool configure-models-dir DIR` 保存整个模型库，或用 `invdestool configure MODEL --model-path DIR` 保存一个模型的目录。

| 配置 ID | 家族 | 任务 | 适配状态 | 环境组 | 下载 |
|---|---|---|---|---|---|---|
| [chemeleon](#chemeleon) | Chemeleon | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [chemeleon_alex](#chemeleon_alex) | Chemeleon | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [con_default_material_conditions](#con_default_material_conditions) | Con-CDVAE | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [con_full_material_conditions](#con_full_material_conditions) | Con-CDVAE | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [con_less_material_conditions](#con_less_material_conditions) | Con-CDVAE | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [cond_mp20](#cond_mp20) | cond-CDVAE | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [cond_mp60_calypso](#cond_mp60_calypso) | cond-CDVAE | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [crysbfn_mp20](#crysbfn_mp20) | CrysBFN | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [crystalflow](#crystalflow) | CrystalFlow | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [crystalformer](#crystalformer) | CrystalFormer | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [crystalite_mp20](#crystalite_mp20) | Crystalite | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [crystalite_mpts52](#crystalite_mpts52) | Crystalite | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [crystallm](#crystallm) | CrystaLLM | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [dao_mp20](#dao_mp20) | DAO-G | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [dao_mp20_guided](#dao_mp20_guided) | DAO-G | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [dao_mp20_guided_dedup](#dao_mp20_guided_dedup) | DAO-G | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [dao_mpts52](#dao_mpts52) | DAO-G | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [dao_mpts52_guided](#dao_mpts52_guided) | DAO-G | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [dao_mpts52_guided_dedup](#dao_mpts52_guided_dedup) | DAO-G | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [diffcsp](#diffcsp) | DiffCSP | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [diffcsp_carbon_csp](#diffcsp_carbon_csp) | DiffCSP | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [equicsp_mp20](#equicsp_mp20) | EquiCSP | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [equicsp_mpts52](#equicsp_mpts52) | EquiCSP | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [gemsdiff](#gemsdiff) | GemsDiff | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [mat2seq_recovered](#mat2seq_recovered) | Mat2Seq | CSP | 已适配 | legacy-cu121 | 含手动步骤 |
| [omatg](#omatg) | OMatG | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [uflowcsp](#uflowcsp) | uFlowCSP | CSP | 已适配 | legacy-cu121 | 可自动下载 |
| [uni3dar](#uni3dar) | Uni-3DAR | CSP | 已适配 | modern-cu126 | 可自动下载 |
| [dng_adit](#dng_adit) | ADiT | DNG | 候选 | 待评估 | 调研候选 |
| [dng_cdvae](#dng_cdvae) | CDVAE | DNG | 候选 | 待评估 | 调研候选 |
| [dng_chemeleon_alex](#dng_chemeleon_alex) | Chemeleon | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_chemeleon_mp20](#dng_chemeleon_mp20) | Chemeleon | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_con_default](#dng_con_default) | Con-CDVAE | DNG | 已适配 | legacy-cu121 | 可自动下载 |
| [dng_con_full](#dng_con_full) | Con-CDVAE | DNG | 已适配 | legacy-cu121 | 可自动下载 |
| [dng_con_less](#dng_con_less) | Con-CDVAE | DNG | 已适配 | legacy-cu121 | 可自动下载 |
| [dng_crysbfn](#dng_crysbfn) | CrysBFN | DNG | 候选 | 待评估 | 调研候选 |
| [dng_crystaldit_mp20](#dng_crystaldit_mp20) | CrystalDiT | DNG | 已适配 | modern-cu126 | 含手动步骤 |
| [dng_crystalflow_mp20](#dng_crystalflow_mp20) | CrystalFlow | DNG | 已适配 | legacy-cu121 | 可自动下载 |
| [dng_crystalformer](#dng_crystalformer) | CrystalFormer | DNG | 候选 | 待评估 | 调研候选 |
| [dng_crystalite](#dng_crystalite) | Crystalite | DNG | 候选 | 待评估 | 调研候选 |
| [dng_diffcsp_carbon](#dng_diffcsp_carbon) | DiffCSP | DNG | 已适配 | legacy-cu121 | 含手动步骤 |
| [dng_diffcsp_mp20](#dng_diffcsp_mp20) | DiffCSP | DNG | 已适配 | legacy-cu121 | 含手动步骤 |
| [dng_diffcsp_perov](#dng_diffcsp_perov) | DiffCSP | DNG | 已适配 | legacy-cu121 | 含手动步骤 |
| [dng_flowllm](#dng_flowllm) | FlowLLM | DNG | 候选 | 待评估 | 调研候选 |
| [dng_flowmm](#dng_flowmm) | FlowMM | DNG | 候选 | 待评估 | 调研候选 |
| [dng_mattergen_chemical_system](#dng_mattergen_chemical_system) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_chemical_system_energy_above_hull](#dng_mattergen_chemical_system_energy_above_hull) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_dft_band_gap](#dng_mattergen_dft_band_gap) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_dft_mag_density](#dng_mattergen_dft_mag_density) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_dft_mag_density_hhi_score](#dng_mattergen_dft_mag_density_hhi_score) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_mattergen_base](#dng_mattergen_mattergen_base) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_ml_bulk_modulus](#dng_mattergen_ml_bulk_modulus) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_mp_20_base](#dng_mattergen_mp_20_base) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_mattergen_space_group](#dng_mattergen_space_group) | MatterGen | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_EncDec-ODE-Gamma](#dng_omatg_encdec-ode-gamma) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_EncDec-SDE-Gamma](#dng_omatg_encdec-sde-gamma) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_Linear-ODE](#dng_omatg_linear-ode) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_Linear-ODE-Gamma](#dng_omatg_linear-ode-gamma) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_Linear-SDE-Gamma](#dng_omatg_linear-sde-gamma) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_Trig-ODE](#dng_omatg_trig-ode) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_Trig-ODE-Gamma](#dng_omatg_trig-ode-gamma) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_Trig-SDE-Gamma](#dng_omatg_trig-sde-gamma) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_VESBD-ODE](#dng_omatg_vesbd-ode) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_VPSBD-ODE](#dng_omatg_vpsbd-ode) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_omatg_VPSBD-SDE](#dng_omatg_vpsbd-sde) | OMatG | DNG | 已适配 | modern-cu126 | 可自动下载 |
| [dng_symmcd](#dng_symmcd) | SymmCD | DNG | 候选 | 待评估 | 调研候选 |
| [dng_uni3dar](#dng_uni3dar) | Uni-3DAR | DNG | 候选 | 待评估 | 调研候选 |

## chemeleon

Chemeleon · CSP

### 论文与作者

- Exploration of crystal chemical space using text-guided generative artificial intelligence。Hyunsoo Park, Anthony Onwuli, Aron Walsh。DOI `10.1038/s41467-025-59636-y`。[查看论文](https://doi.org/10.1038/s41467-025-59636-y)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `chemeleon/mp20/csp/chemeleon`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`chemeleon-dng_ckpts.tar.gz`](https://ndownloader.figshare.com/files/54966305)，包内 `ckpts/chemeleon_csp_mp_20_v0.0.2.ckpt` | `$CACHE/models/chemeleon/mp20/csp/chemeleon/chemeleon_csp_mp_20_v0.0.2.ckpt` |
| source | 可自动下载 | [`chemeleon-dng-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f.zip`](https://codeload.github.com/hspark1212/chemeleon-dng/zip/1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f) | `$CACHE/sources/Chemeleon-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f` |

作者源码版本为 `1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f`。

源码目录需要包含 `chemeleon_dng/diffusion/diffusion_module.py`。

```bash
invdestool info chemeleon
invdestool download chemeleon --dry-run
invdestool generate chemeleon --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## chemeleon_alex

Chemeleon · CSP

### 论文与作者

- Exploration of crystal chemical space using text-guided generative artificial intelligence。Hyunsoo Park, Anthony Onwuli, Aron Walsh。DOI `10.1038/s41467-025-59636-y`。[查看论文](https://doi.org/10.1038/s41467-025-59636-y)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `chemeleon/alex-mp20/csp/chemeleon_alex`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`chemeleon-dng_ckpts.tar.gz`](https://ndownloader.figshare.com/files/54966305)，包内 `ckpts/chemeleon_csp_alex_mp_20_v0.0.2.ckpt` | `$CACHE/models/chemeleon/alex-mp20/csp/chemeleon_alex/chemeleon_csp_alex_mp_20_v0.0.2.ckpt` |
| source | 可自动下载 | [`chemeleon-dng-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f.zip`](https://codeload.github.com/hspark1212/chemeleon-dng/zip/1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f) | `$CACHE/sources/Chemeleon-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f` |

作者源码版本为 `1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f`。

源码目录需要包含 `chemeleon_dng/diffusion/diffusion_module.py`。

```bash
invdestool info chemeleon_alex
invdestool download chemeleon_alex --dry-run
invdestool generate chemeleon_alex --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## con_default_material_conditions

Con-CDVAE · CSP

### 论文与作者

- Con-CDVAE: A method for the conditional generation of crystal structures。Cai-Yuan Ye, Hong-Ming Weng, Quan-Sheng Wu。DOI `10.1016/j.commt.2024.100003`。[查看论文](https://doi.org/10.1016/j.commt.2024.100003)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `con-cdvae/mp20/csp/con_default_material_conditions`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use legacy PyTorch Lightning. Keep the released checkpoint and author TRAIN tables paired with the selected conditioning variant.

输入为精确整数组成。
- 必需条件包括 `formation_energy_per_atom`（eV/atom）。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch=330-step=17543.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/epoch%3D330-step%3D17543.ckpt) | `$CACHE/models/con-cdvae/mp20/csp/con_default_material_conditions/epoch=330-step=17543.ckpt` |
| model | 可自动下载 | [`hparams.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams.yaml) | `$CACHE/models/con-cdvae/mp20/csp/con_default_material_conditions/hparams.yaml` |
| model | 可自动下载 | [`lattice_scaler.pt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/lattice_scaler.pt) | `$CACHE/models/con-cdvae/mp20/csp/con_default_material_conditions/lattice_scaler.pt` |
| model | 可自动下载 | [`prior_default-epoch=95-step=10176.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/prior_default-epoch%3D95-step%3D10176.ckpt) | `$CACHE/models/con-cdvae/mp20/csp/con_default_material_conditions/prior_default-epoch=95-step=10176.ckpt` |
| model | 可自动下载 | [`hparams_prior_default.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams_prior_default.yaml) | `$CACHE/models/con-cdvae/mp20/csp/con_default_material_conditions/hparams_prior_default.yaml` |
| source | 可自动下载 | [`Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10.zip`](https://codeload.github.com/cyye001/Con-CDVAE/zip/a83bd863b8beee6427493a45ead73dfb7b5f7a10) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10` |
| data | 可自动下载 | [`train.csv`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv` |

作者源码版本为 `a83bd863b8beee6427493a45ead73dfb7b5f7a10`。

源码目录需要包含 `concdvae/common/data_utils.py`。

```bash
invdestool info con_default_material_conditions
invdestool download con_default_material_conditions --dry-run
invdestool generate con_default_material_conditions --formula Li2O --conditions '{"formation_energy_per_atom": -2.0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Author TRAIN property table required for the native prior; data_path is the directory containing mp4conz/train.csv.

## con_full_material_conditions

Con-CDVAE · CSP

### 论文与作者

- Con-CDVAE: A method for the conditional generation of crystal structures。Cai-Yuan Ye, Hong-Ming Weng, Quan-Sheng Wu。DOI `10.1016/j.commt.2024.100003`。[查看论文](https://doi.org/10.1016/j.commt.2024.100003)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `con-cdvae/mp20/csp/con_full_material_conditions`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use legacy PyTorch Lightning. Keep the released checkpoint and author TRAIN tables paired with the selected conditioning variant.

输入为精确整数组成。
- 必需条件包括 `formation_energy_per_atom`（eV/atom）, `band_gap`（eV）, `e_above_hull`（eV/atom）, `spacegroup`, `crystal_system`（author integer encoding 0..6）, `n_atom`。
- `n_atom` 可从输入派生。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch=330-step=17543.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/epoch%3D330-step%3D17543.ckpt) | `$CACHE/models/con-cdvae/mp20/csp/con_full_material_conditions/epoch=330-step=17543.ckpt` |
| model | 可自动下载 | [`hparams.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams.yaml) | `$CACHE/models/con-cdvae/mp20/csp/con_full_material_conditions/hparams.yaml` |
| model | 可自动下载 | [`lattice_scaler.pt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/lattice_scaler.pt) | `$CACHE/models/con-cdvae/mp20/csp/con_full_material_conditions/lattice_scaler.pt` |
| model | 可自动下载 | [`prior_full-epoch=95-step=10176.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/prior_full-epoch%3D95-step%3D10176.ckpt) | `$CACHE/models/con-cdvae/mp20/csp/con_full_material_conditions/prior_full-epoch=95-step=10176.ckpt` |
| model | 可自动下载 | [`hparams_prior_full.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams_prior_full.yaml) | `$CACHE/models/con-cdvae/mp20/csp/con_full_material_conditions/hparams_prior_full.yaml` |
| source | 可自动下载 | [`Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10.zip`](https://codeload.github.com/cyye001/Con-CDVAE/zip/a83bd863b8beee6427493a45ead73dfb7b5f7a10) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10` |
| data | 可自动下载 | [`train.csv`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv` |

作者源码版本为 `a83bd863b8beee6427493a45ead73dfb7b5f7a10`。

源码目录需要包含 `concdvae/common/data_utils.py`。

```bash
invdestool info con_full_material_conditions
invdestool download con_full_material_conditions --dry-run
invdestool generate con_full_material_conditions --formula Li2O --conditions '{"formation_energy_per_atom": -2.0, "band_gap": 0, "e_above_hull": 0, "spacegroup": 1, "crystal_system": 0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Author TRAIN property table required for the native prior; data_path is the directory containing mp4conz/train.csv.

## con_less_material_conditions

Con-CDVAE · CSP

### 论文与作者

- Con-CDVAE: A method for the conditional generation of crystal structures。Cai-Yuan Ye, Hong-Ming Weng, Quan-Sheng Wu。DOI `10.1016/j.commt.2024.100003`。[查看论文](https://doi.org/10.1016/j.commt.2024.100003)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `con-cdvae/mp20/csp/con_less_material_conditions`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use legacy PyTorch Lightning. Keep the released checkpoint and author TRAIN tables paired with the selected conditioning variant.

输入为精确整数组成。
- 必需条件包括 `formation_energy_per_atom`（eV/atom）, `n_atom`。
- `n_atom` 可从输入派生。
- 可选条件包括 `band_gap`（eV）, `e_above_hull`（eV/atom）, `spacegroup`, `crystal_system`（author integer encoding 0..6）。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch=330-step=17543.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/epoch%3D330-step%3D17543.ckpt) | `$CACHE/models/con-cdvae/mp20/csp/con_less_material_conditions/epoch=330-step=17543.ckpt` |
| model | 可自动下载 | [`hparams.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams.yaml) | `$CACHE/models/con-cdvae/mp20/csp/con_less_material_conditions/hparams.yaml` |
| model | 可自动下载 | [`lattice_scaler.pt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/lattice_scaler.pt) | `$CACHE/models/con-cdvae/mp20/csp/con_less_material_conditions/lattice_scaler.pt` |
| model | 可自动下载 | [`prior_full-epoch=95-step=10176.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/prior_full-epoch%3D95-step%3D10176.ckpt) | `$CACHE/models/con-cdvae/mp20/csp/con_less_material_conditions/prior_full-epoch=95-step=10176.ckpt` |
| model | 可自动下载 | [`hparams_prior_full.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams_prior_full.yaml) | `$CACHE/models/con-cdvae/mp20/csp/con_less_material_conditions/hparams_prior_full.yaml` |
| source | 可自动下载 | [`Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10.zip`](https://codeload.github.com/cyye001/Con-CDVAE/zip/a83bd863b8beee6427493a45ead73dfb7b5f7a10) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10` |
| data | 可自动下载 | [`train.csv`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv` |

作者源码版本为 `a83bd863b8beee6427493a45ead73dfb7b5f7a10`。

源码目录需要包含 `concdvae/common/data_utils.py`。

```bash
invdestool info con_less_material_conditions
invdestool download con_less_material_conditions --dry-run
invdestool generate con_less_material_conditions --formula Li2O --conditions '{"formation_energy_per_atom": -2.0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Author TRAIN property table required for the native prior; data_path is the directory containing mp4conz/train.csv.

## cond_mp20

cond-CDVAE · CSP

### 论文与作者

- Deep learning generative model for crystal structure prediction。Xiaoshan Luo, Zhenyu Wang, Pengyue Gao, Jian Lv, Yanchao Wang, Changfeng Chen, Yanming Ma。DOI `10.1038/s41524-024-01443-y`。[查看论文](https://doi.org/10.1038/s41524-024-01443-y)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `cond-cdvae/mp20/csp/cond_mp20`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the original cdvae package in the source checkout, with the legacy PyTorch Lightning runtime and the scalers from the same release configuration.

输入为精确整数组成。
- 必需条件包括 `pressure_GPa`（GPa）。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp20/epoch=569-step=60420.ckpt` | `$CACHE/models/cond-cdvae/mp20/csp/cond_mp20/epoch=569-step=60420.ckpt` |
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp20/hparams.yaml` | `$CACHE/models/cond-cdvae/mp20/csp/cond_mp20/hparams.yaml` |
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp20/lattice_scaler.pt` | `$CACHE/models/cond-cdvae/mp20/csp/cond_mp20/lattice_scaler.pt` |
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp20/prop_scalers.pt` | `$CACHE/models/cond-cdvae/mp20/csp/cond_mp20/prop_scalers.pt` |
| source | 可自动下载 | [`cond-cdvae-6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a.zip`](https://codeload.github.com/ixsluo/cond-cdvae/zip/6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a) | `$CACHE/sources/cond-CDVAE-6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a` |

作者源码版本为 `6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a`。

源码目录需要包含 `cdvae/common/data_utils.py`。

```bash
invdestool info cond_mp20
invdestool download cond_mp20 --dry-run
invdestool generate cond_mp20 --formula Li2O --conditions '{"pressure_GPa": 0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- MP20 pressure scaler maps 10 GPa to about 1e6; large extrapolation is not silently clipped.

## cond_mp60_calypso

cond-CDVAE · CSP

### 论文与作者

- Deep learning generative model for crystal structure prediction。Xiaoshan Luo, Zhenyu Wang, Pengyue Gao, Jian Lv, Yanchao Wang, Changfeng Chen, Yanming Ma。DOI `10.1038/s41524-024-01443-y`。[查看论文](https://doi.org/10.1038/s41524-024-01443-y)

### 环境与输入

训练数据为 **MP60+CALYPSO**。模型库相对路径为 `cond-cdvae/mp60-calypso/csp/cond_mp60_calypso`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the original cdvae package in the source checkout, with the legacy PyTorch Lightning runtime and the scalers from the same release configuration.

输入为精确整数组成。
- 必需条件包括 `pressure_GPa`（GPa）。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp60+calypso/epoch=154-step=216845.ckpt` | `$CACHE/models/cond-cdvae/mp60-calypso/csp/cond_mp60_calypso/epoch=154-step=216845.ckpt` |
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp60+calypso/hparams.yaml` | `$CACHE/models/cond-cdvae/mp60-calypso/csp/cond_mp60_calypso/hparams.yaml` |
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp60+calypso/lattice_scaler.pt` | `$CACHE/models/cond-cdvae/mp60-calypso/csp/cond_mp60_calypso/lattice_scaler.pt` |
| model | 可自动下载 | [`condcdvae-4m-v1.0.0.tar.gz`](https://github.com/ixsluo/cond-cdvae/releases/download/v1.0.0/condcdvae-4m-v1.0.0.tar.gz)，包内 `condcdvae-4m-v1.0.0/mp60+calypso/prop_scalers.pt` | `$CACHE/models/cond-cdvae/mp60-calypso/csp/cond_mp60_calypso/prop_scalers.pt` |
| source | 可自动下载 | [`cond-cdvae-6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a.zip`](https://codeload.github.com/ixsluo/cond-cdvae/zip/6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a) | `$CACHE/sources/cond-CDVAE-6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a` |

作者源码版本为 `6e8a2d5a5cb8ef6b13248b320fd984e2a2c91d4a`。

源码目录需要包含 `cdvae/common/data_utils.py`。

```bash
invdestool info cond_mp60_calypso
invdestool download cond_mp60_calypso --dry-run
invdestool generate cond_mp60_calypso --formula Li2O --conditions '{"pressure_GPa": 0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- MP20 pressure scaler maps 10 GPa to about 1e6; large extrapolation is not silently clipped.

## crysbfn_mp20

CrysBFN · CSP

### 论文与作者

- A Periodic Bayesian Flow for Material Generation。Hanlin Wu, Yuxuan Song, Jingjing Gong, Ziyao Cao, Yawen Ouyang, Jianbing Zhang, Hao Zhou, Wei-Ying Ma, Jingjing Liu。arXiv DOI `10.48550/arXiv.2502.02016`。[查看论文](https://doi.org/10.48550/arXiv.2502.02016)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `crysbfn/mp20/csp/crysbfn_mp20`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `128`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the matching CrysBFN EMA state dict and hparams.yaml in the legacy PyTorch runtime.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `sample_steps` | `10` | integer `minimum=1` | Number of steps used by the native sampler. |
| `samp_acc_factor` | `1.0` | number `minimum=0` | Accuracy multiplier passed to the CrysBFN sampling schedule. |
| `strategy` | `"end_back"` | string `choices=["end_back"]` | Native CrysBFN sampling strategy. |

### 文件与下载

Extract the EMA state dictionary and hparams.yaml from mp20_csp_s10.zip.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`mp20_csp_s10.zip`](https://drive.google.com/drive/folders/1W5kGiZYFRJZiyKyTwCdcPk9lbjTsTCO-) | `$CACHE/models/crysbfn/mp20/csp/crysbfn_mp20/ema_avgs=0.044-epoch=3500-step=371105.ckpt.ema_state_dict` |
| model | 手动准备 | [`mp20_csp_s10.zip`](https://drive.google.com/drive/folders/1W5kGiZYFRJZiyKyTwCdcPk9lbjTsTCO-) | `$CACHE/models/crysbfn/mp20/csp/crysbfn_mp20/hparams.yaml` |
| source | 可自动下载 | [`CrysBFN-e94bc87945e348fff06862164d4fa222d7f2877a.zip`](https://codeload.github.com/wu-han-lin/CrysBFN/zip/e94bc87945e348fff06862164d4fa222d7f2877a) | `$CACHE/sources/CrysBFN-e94bc87945e348fff06862164d4fa222d7f2877a` |

作者源码版本为 `e94bc87945e348fff06862164d4fa222d7f2877a`。

源码目录需要包含 `crysbfn/common/data_utils.py`。

```bash
invdestool info crysbfn_mp20
invdestool download crysbfn_mp20 --dry-run
invdestool generate crysbfn_mp20 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## crystalflow

CrystalFlow · CSP

### 论文与作者

- CrystalFlow: a flow-based generative model for crystalline materials。Xiaoshan Luo, Zhenyu Wang, Qingchang Wang, Xuechen Shao, Jian Lv, Lei Wang, Yanchao Wang, Yanming Ma。DOI `10.1038/s41467-025-64364-4`。[查看论文](https://doi.org/10.1038/s41467-025-64364-4)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `crystalflow/mp20/csp/crystalflow`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `128`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `N` | `100` | integer `minimum=1` | Number of integration steps in the native sampling schedule. |
| `step_lr` | `0.01` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `anneal_coords` | `true` | boolean | Enable coordinate annealing. |
| `anneal_slope` | `5.0` | number `minimum=0` | Slope for the annealing schedule. |
| `anneal_offset` | `0.0` | number `minimum=0` | Offset for the annealing schedule. |
| `anneal_lattice` | `false` | boolean | Enable lattice annealing. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`ckpt-v1.0.0.zip`](https://github.com/ixsluo/CrystalFlow/releases/download/v1.0.0-alpha.1/ckpt-v1.0.0.zip)，包内 `CSP-mp-20/epoch=2462-step=261078.ckpt` | `$CACHE/models/crystalflow/mp20/csp/crystalflow/epoch=2462-step=261078.ckpt` |
| model | 可自动下载 | [`ckpt-v1.0.0.zip`](https://github.com/ixsluo/CrystalFlow/releases/download/v1.0.0-alpha.1/ckpt-v1.0.0.zip)，包内 `CSP-mp-20/hparams.yaml` | `$CACHE/models/crystalflow/mp20/csp/crystalflow/hparams.yaml` |
| source | 可自动下载 | [`CrystalFlow-d77d6d0ac870d9bab5245276e9b60e569a6b50d8.zip`](https://codeload.github.com/ixsluo/CrystalFlow/zip/d77d6d0ac870d9bab5245276e9b60e569a6b50d8) | `$CACHE/sources/CrystalFlow-d77d6d0ac870d9bab5245276e9b60e569a6b50d8` |

作者源码版本为 `d77d6d0ac870d9bab5245276e9b60e569a6b50d8`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info crystalflow
invdestool download crystalflow --dry-run
invdestool generate crystalflow --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## crystalformer

CrystalFormer · CSP

### 论文与作者

- Space group informed transformer for crystalline materials generation。Zhendong Cao, Xiaoshan Luo, Jian Lv, Lei Wang。DOI `10.1016/j.scib.2025.09.035`。[查看论文](https://doi.org/10.1016/j.scib.2025.09.035)
- CrystalFormer-CSP: Thinking Fast and Slow for Crystal Structure Prediction。Zhendong Cao, Shigang Ou, Lei Wang。arXiv DOI `10.48550/arXiv.2512.18251`。[查看论文](https://doi.org/10.48550/arXiv.2512.18251)

### 环境与输入

训练数据为 **Alex20s**。模型库相对路径为 `crystalformer/alex20s/csp/crystalformer`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `20`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `jax==0.6.2`, `jaxlib==0.6.2`, `dm-haiku==0.0.15`。

- Requires GPU-enabled JAX and dm-haiku in the selected interpreter. Match the JAX CUDA build with the runtime driver.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `temperature` | `1.0` | number `exclusive_minimum=0` | Sampling temperature. The selected model applies it in its native sampler. |
| `top_p` | `1.0` | number `minimum=0, exclusive_minimum=0, maximum=1` | Cumulative probability threshold for nucleus sampling. |
| `top_K_spacegroups` | `40` | integer `minimum=1` | Limit space-group sampling to the K highest-scored groups. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch_046000.pkl`](https://huggingface.co/zdcao/CrystalFormer/resolve/main/alex20s/csp/epoch_046000.pkl) | `$CACHE/models/crystalformer/alex20s/csp/crystalformer/epoch_046000.pkl` |
| source | 可自动下载 | [`CrystalFormer-31bb734a3fd006af49a021921839061e6184cbf1.zip`](https://codeload.github.com/deepmodeling/CrystalFormer/zip/31bb734a3fd006af49a021921839061e6184cbf1) | `$CACHE/sources/CrystalFormer-31bb734a3fd006af49a021921839061e6184cbf1` |

作者源码版本为 `31bb734a3fd006af49a021921839061e6184cbf1`。

源码目录需要包含 `crystalformer/src/transformer.py`。

```bash
invdestool info crystalformer
invdestool download crystalformer --dry-run
invdestool generate crystalformer --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Native model receives a reduced formula and may return an equivalent formula in a different cell size.

## crystalite_mp20

Crystalite · CSP

### 论文与作者

- Crystalite: A Lightweight Transformer for Efficient Crystal Modeling。Tin Hadži Veljković, Joshua Rosenthal, Ivor Lončarić, Jan-Willem van de Meent。arXiv DOI `10.48550/arXiv.2604.02270`。[查看论文](https://doi.org/10.48550/arXiv.2604.02270)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `crystalite/mp20/csp/crystalite_mp20`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `torch-geometric==2.7.0`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `num_steps` | `400` | integer `minimum=1` | Number of sampling steps. |
| `rho` | `7.0` | number `exclusive_minimum=0` | Noise schedule exponent. |
| `S_churn` | `30.0` | number `minimum=0` | Stochastic noise injection strength. |
| `S_min` | `0.0` | number `minimum=0` | Lower noise bound for stochastic churn. |
| `S_max` | `999.0` | number `minimum=0` | Upper noise bound for stochastic churn. |
| `S_noise` | `1.003` | number `exclusive_minimum=0` | Noise multiplier for stochastic churn. |
| `aa_frac_max_scale` | `0.0` | number `minimum=0` | Maximum scale for fractional coordinates in the native sampler. |
| `aa_rho_types` | `0.0` | number `minimum=0` | Schedule exponent for atom types. |
| `aa_rho_coords` | `4.0` | number `minimum=0` | Schedule exponent for fractional coordinates. |
| `aa_rho_lattice` | `4.0` | number `minimum=0` | Schedule exponent for the lattice. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`csp_mp20_best.pt`](https://huggingface.co/datasets/joshrosie/crystalite-datasets/resolve/main/csp_mp20_best.pt) | `$CACHE/models/crystalite/mp20/csp/crystalite_mp20/csp_mp20_best.pt` |
| source | 可自动下载 | [`crystalite-7a51c612038927a999115c9bbae95baf9bdfde87.zip`](https://codeload.github.com/joshrosie/crystalite/zip/7a51c612038927a999115c9bbae95baf9bdfde87) | `$CACHE/sources/Crystalite-7a51c612038927a999115c9bbae95baf9bdfde87` |

作者源码版本为 `7a51c612038927a999115c9bbae95baf9bdfde87`。

源码目录需要包含 `src/eval_crystalite_ckpt.py`。

```bash
invdestool info crystalite_mp20
invdestool download crystalite_mp20 --dry-run
invdestool generate crystalite_mp20 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## crystalite_mpts52

Crystalite · CSP

### 论文与作者

- Crystalite: A Lightweight Transformer for Efficient Crystal Modeling。Tin Hadži Veljković, Joshua Rosenthal, Ivor Lončarić, Jan-Willem van de Meent。arXiv DOI `10.48550/arXiv.2604.02270`。[查看论文](https://doi.org/10.48550/arXiv.2604.02270)

### 环境与输入

训练数据为 **MPTS52**。模型库相对路径为 `crystalite/mpts52/csp/crystalite_mpts52`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `torch-geometric==2.7.0`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `num_steps` | `400` | integer `minimum=1` | Number of sampling steps. |
| `rho` | `7.0` | number `exclusive_minimum=0` | Noise schedule exponent. |
| `S_churn` | `30.0` | number `minimum=0` | Stochastic noise injection strength. |
| `S_min` | `0.0` | number `minimum=0` | Lower noise bound for stochastic churn. |
| `S_max` | `999.0` | number `minimum=0` | Upper noise bound for stochastic churn. |
| `S_noise` | `1.003` | number `exclusive_minimum=0` | Noise multiplier for stochastic churn. |
| `aa_frac_max_scale` | `0.0` | number `minimum=0` | Maximum scale for fractional coordinates in the native sampler. |
| `aa_rho_types` | `0.0` | number `minimum=0` | Schedule exponent for atom types. |
| `aa_rho_coords` | `4.0` | number `minimum=0` | Schedule exponent for fractional coordinates. |
| `aa_rho_lattice` | `4.0` | number `minimum=0` | Schedule exponent for the lattice. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`csp_mpts52_best.pt`](https://huggingface.co/datasets/joshrosie/crystalite-datasets/resolve/main/csp_mpts52_best.pt) | `$CACHE/models/crystalite/mpts52/csp/crystalite_mpts52/csp_mpts52_best.pt` |
| source | 可自动下载 | [`crystalite-7a51c612038927a999115c9bbae95baf9bdfde87.zip`](https://codeload.github.com/joshrosie/crystalite/zip/7a51c612038927a999115c9bbae95baf9bdfde87) | `$CACHE/sources/Crystalite-7a51c612038927a999115c9bbae95baf9bdfde87` |

作者源码版本为 `7a51c612038927a999115c9bbae95baf9bdfde87`。

源码目录需要包含 `src/eval_crystalite_ckpt.py`。

```bash
invdestool info crystalite_mpts52
invdestool download crystalite_mpts52 --dry-run
invdestool generate crystalite_mpts52 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## crystallm

CrystaLLM · CSP

### 论文与作者

- Crystal structure generation with autoregressive large language modeling。Luis M. Antunes, Keith T. Butler, Ricardo Grau-Crespo。DOI `10.1038/s41467-024-54639-7`。[查看论文](https://doi.org/10.1038/s41467-024-54639-7)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `crystallm/mp20/csp/crystallm`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `20`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `temperature` | `1.0` | number `exclusive_minimum=0` | Sampling temperature. The selected model applies it in its native sampler. |
| `top_k` | `10` | integer `minimum=1` | Restrict each token choice to the K highest-scored tokens. |
| `max_new_tokens` | `3000` | integer `minimum=1` | Maximum number of generated tokens. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`crystallm_mp_20_small.tar.gz`](https://zenodo.org/records/10642388/files/crystallm_mp_20_small.tar.gz?download=1)，包内 `cif_model_mp_20_b/ckpt.pt` | `$CACHE/models/crystallm/mp20/csp/crystallm/ckpt.pt` |
| source | 可自动下载 | [`CrystaLLM-8e81a86f9e064f219f09312f29ecbfc867211784.zip`](https://codeload.github.com/lantunes/CrystaLLM/zip/8e81a86f9e064f219f09312f29ecbfc867211784) | `$CACHE/sources/CrystaLLM-8e81a86f9e064f219f09312f29ecbfc867211784` |

作者源码版本为 `8e81a86f9e064f219f09312f29ecbfc867211784`。

源码目录需要包含 `crystallm/_model.py`。

```bash
invdestool info crystallm
invdestool download crystallm --dry-run
invdestool generate crystallm --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dao_mp20

DAO-G · CSP

### 论文与作者

- Siamese foundation models for crystal structure prediction。Liming Wu, Wenbing Huang, Rui Jiao, Jianxing Huang, Liwei Liu, Yipeng Zhou, Hao Sun, Yang Liu, Fuchun Sun, Yuxiang Ren, Ji-Rong Wen。DOI `10.1038/s41467-026-72362-3`。[查看论文](https://doi.org/10.1038/s41467-026-72362-3)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `dao-g/mp20/csp/dao_mp20`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the released DAO checkout and legacy PyTorch Lightning. Guided variants additionally require the selected DAO-P checkpoint.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `aug` | `1.0` | number `minimum=0` | Native DAO augmentation strength. |

公开的固定参数为 `energy_guidance=false`。

### 文件与下载

Choose the author finetune_mp_20 files. Copy its last.ckpt and hparams.yaml to the bundle root.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20/hparams.yaml` |
| source | 可自动下载 | [`DAO-2378793d1155f78ad5893904eba5d3d767044578.zip`](https://codeload.github.com/GLAD-RUC/DAO/zip/2378793d1155f78ad5893904eba5d3d767044578) | `$CACHE/sources/DAO-G-2378793d1155f78ad5893904eba5d3d767044578` |

作者源码版本为 `2378793d1155f78ad5893904eba5d3d767044578`。

源码目录需要包含 `dao/pl_modules/FTModels.py`。

```bash
invdestool info dao_mp20
invdestool download dao_mp20 --dry-run
invdestool generate dao_mp20 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dao_mp20_guided

DAO-G · CSP

### 论文与作者

- Siamese foundation models for crystal structure prediction。Liming Wu, Wenbing Huang, Rui Jiao, Jianxing Huang, Liwei Liu, Yipeng Zhou, Hao Sun, Yang Liu, Fuchun Sun, Yuxiang Ren, Ji-Rong Wen。DOI `10.1038/s41467-026-72362-3`。[查看论文](https://doi.org/10.1038/s41467-026-72362-3)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `dao-g/mp20/csp/dao_mp20_guided`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `16`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the released DAO checkout and legacy PyTorch Lightning. Guided variants additionally require the selected DAO-P checkpoint.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `aug` | `20.0` | number `minimum=0` | Native DAO augmentation strength. |

公开的固定参数为 `energy_guidance=true`。

### 文件与下载

Choose the author finetune_mp_20 files. Also use the DAO-P checkpoint under dao_p/. Preserve the directory layout shown below.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20_guided/finetune_mp_20/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20_guided/finetune_mp_20/hparams.yaml` |
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20_guided/dao_p/last.ckpt` |
| source | 可自动下载 | [`DAO-2378793d1155f78ad5893904eba5d3d767044578.zip`](https://codeload.github.com/GLAD-RUC/DAO/zip/2378793d1155f78ad5893904eba5d3d767044578) | `$CACHE/sources/DAO-G-2378793d1155f78ad5893904eba5d3d767044578` |

作者源码版本为 `2378793d1155f78ad5893904eba5d3d767044578`。

源码目录需要包含 `dao/pl_modules/FTModels.py`, `dao/pl_modules/PTModels.py`。

```bash
invdestool info dao_mp20_guided
invdestool download dao_mp20_guided --dry-run
invdestool generate dao_mp20_guided --formula Li2O --gpu 0 --output run01 --dry-run
```

- Native DAO-G + DAO-P gradients. The guider predicts energy internally from the sampled structure.
- Pass the shared DAO-G bundle root containing both the finetune and guider directories.
- DAO-P checkpoint is a manual asset. Package GPU smoke pending.

## dao_mp20_guided_dedup

DAO-G · CSP

### 论文与作者

- Siamese foundation models for crystal structure prediction。Liming Wu, Wenbing Huang, Rui Jiao, Jianxing Huang, Liwei Liu, Yipeng Zhou, Hao Sun, Yang Liu, Fuchun Sun, Yuxiang Ren, Ji-Rong Wen。DOI `10.1038/s41467-026-72362-3`。[查看论文](https://doi.org/10.1038/s41467-026-72362-3)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `dao-g/mp20/csp/dao_mp20_guided_dedup`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `16`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the released DAO checkout and legacy PyTorch Lightning. Guided variants additionally require the selected DAO-P checkpoint.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `aug` | `20.0` | number `minimum=0` | Native DAO augmentation strength. |

公开的固定参数为 `energy_guidance=true`。

### 文件与下载

Choose the author finetune_mp_20 files. Also use the deduplicated DAO-P checkpoint under dao_p_dedup/. Preserve the directory layout shown below.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20_guided_dedup/finetune_mp_20/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20_guided_dedup/finetune_mp_20/hparams.yaml` |
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mp20/csp/dao_mp20_guided_dedup/dao_p_dedup/last.ckpt` |
| source | 可自动下载 | [`DAO-2378793d1155f78ad5893904eba5d3d767044578.zip`](https://codeload.github.com/GLAD-RUC/DAO/zip/2378793d1155f78ad5893904eba5d3d767044578) | `$CACHE/sources/DAO-G-2378793d1155f78ad5893904eba5d3d767044578` |

作者源码版本为 `2378793d1155f78ad5893904eba5d3d767044578`。

源码目录需要包含 `dao/pl_modules/FTModels.py`, `dao/pl_modules/PTModels.py`。

```bash
invdestool info dao_mp20_guided_dedup
invdestool download dao_mp20_guided_dedup --dry-run
invdestool generate dao_mp20_guided_dedup --formula Li2O --gpu 0 --output run01 --dry-run
```

- Native DAO-G + DAO-P gradients. The guider predicts energy internally from the sampled structure.
- Pass the shared DAO-G bundle root containing both the finetune and guider directories.
- DAO-P checkpoint is a manual asset. Package GPU smoke pending.

## dao_mpts52

DAO-G · CSP

### 论文与作者

- Siamese foundation models for crystal structure prediction。Liming Wu, Wenbing Huang, Rui Jiao, Jianxing Huang, Liwei Liu, Yipeng Zhou, Hao Sun, Yang Liu, Fuchun Sun, Yuxiang Ren, Ji-Rong Wen。DOI `10.1038/s41467-026-72362-3`。[查看论文](https://doi.org/10.1038/s41467-026-72362-3)

### 环境与输入

训练数据为 **MPTS52**。模型库相对路径为 `dao-g/mpts52/csp/dao_mpts52`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the released DAO checkout and legacy PyTorch Lightning. Guided variants additionally require the selected DAO-P checkpoint.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `aug` | `1.0` | number `minimum=0` | Native DAO augmentation strength. |

公开的固定参数为 `energy_guidance=false`。

### 文件与下载

Choose the author finetune_mpts_52 files. Copy its last.ckpt and hparams.yaml to the bundle root.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52/hparams.yaml` |
| source | 可自动下载 | [`DAO-2378793d1155f78ad5893904eba5d3d767044578.zip`](https://codeload.github.com/GLAD-RUC/DAO/zip/2378793d1155f78ad5893904eba5d3d767044578) | `$CACHE/sources/DAO-G-2378793d1155f78ad5893904eba5d3d767044578` |

作者源码版本为 `2378793d1155f78ad5893904eba5d3d767044578`。

源码目录需要包含 `dao/pl_modules/FTModels.py`。

```bash
invdestool info dao_mpts52
invdestool download dao_mpts52 --dry-run
invdestool generate dao_mpts52 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dao_mpts52_guided

DAO-G · CSP

### 论文与作者

- Siamese foundation models for crystal structure prediction。Liming Wu, Wenbing Huang, Rui Jiao, Jianxing Huang, Liwei Liu, Yipeng Zhou, Hao Sun, Yang Liu, Fuchun Sun, Yuxiang Ren, Ji-Rong Wen。DOI `10.1038/s41467-026-72362-3`。[查看论文](https://doi.org/10.1038/s41467-026-72362-3)

### 环境与输入

训练数据为 **MPTS52**。模型库相对路径为 `dao-g/mpts52/csp/dao_mpts52_guided`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `16`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the released DAO checkout and legacy PyTorch Lightning. Guided variants additionally require the selected DAO-P checkpoint.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `aug` | `20.0` | number `minimum=0` | Native DAO augmentation strength. |

公开的固定参数为 `energy_guidance=true`。

### 文件与下载

Choose the author finetune_mpts_52 files. Also use the DAO-P checkpoint under dao_p/. Preserve the directory layout shown below.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52_guided/finetune_mpts_52/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52_guided/finetune_mpts_52/hparams.yaml` |
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52_guided/dao_p/last.ckpt` |
| source | 可自动下载 | [`DAO-2378793d1155f78ad5893904eba5d3d767044578.zip`](https://codeload.github.com/GLAD-RUC/DAO/zip/2378793d1155f78ad5893904eba5d3d767044578) | `$CACHE/sources/DAO-G-2378793d1155f78ad5893904eba5d3d767044578` |

作者源码版本为 `2378793d1155f78ad5893904eba5d3d767044578`。

源码目录需要包含 `dao/pl_modules/FTModels.py`, `dao/pl_modules/PTModels.py`。

```bash
invdestool info dao_mpts52_guided
invdestool download dao_mpts52_guided --dry-run
invdestool generate dao_mpts52_guided --formula Li2O --gpu 0 --output run01 --dry-run
```

- Native DAO-G + DAO-P gradients. The guider predicts energy internally from the sampled structure.
- Pass the shared DAO-G bundle root containing both the finetune and guider directories.
- DAO-P checkpoint is a manual asset. Package GPU smoke pending.

## dao_mpts52_guided_dedup

DAO-G · CSP

### 论文与作者

- Siamese foundation models for crystal structure prediction。Liming Wu, Wenbing Huang, Rui Jiao, Jianxing Huang, Liwei Liu, Yipeng Zhou, Hao Sun, Yang Liu, Fuchun Sun, Yuxiang Ren, Ji-Rong Wen。DOI `10.1038/s41467-026-72362-3`。[查看论文](https://doi.org/10.1038/s41467-026-72362-3)

### 环境与输入

训练数据为 **MPTS52**。模型库相对路径为 `dao-g/mpts52/csp/dao_mpts52_guided_dedup`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `16`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the released DAO checkout and legacy PyTorch Lightning. Guided variants additionally require the selected DAO-P checkpoint.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `aug` | `20.0` | number `minimum=0` | Native DAO augmentation strength. |

公开的固定参数为 `energy_guidance=true`。

### 文件与下载

Choose the author finetune_mpts_52 files. Also use the deduplicated DAO-P checkpoint under dao_p_dedup/. Preserve the directory layout shown below.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52_guided_dedup/finetune_mpts_52/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52_guided_dedup/finetune_mpts_52/hparams.yaml` |
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1msp-D3uWD0fJrwE7qrbRXok1u-FoOAdc) | `$CACHE/models/dao-g/mpts52/csp/dao_mpts52_guided_dedup/dao_p_dedup/last.ckpt` |
| source | 可自动下载 | [`DAO-2378793d1155f78ad5893904eba5d3d767044578.zip`](https://codeload.github.com/GLAD-RUC/DAO/zip/2378793d1155f78ad5893904eba5d3d767044578) | `$CACHE/sources/DAO-G-2378793d1155f78ad5893904eba5d3d767044578` |

作者源码版本为 `2378793d1155f78ad5893904eba5d3d767044578`。

源码目录需要包含 `dao/pl_modules/FTModels.py`, `dao/pl_modules/PTModels.py`。

```bash
invdestool info dao_mpts52_guided_dedup
invdestool download dao_mpts52_guided_dedup --dry-run
invdestool generate dao_mpts52_guided_dedup --formula Li2O --gpu 0 --output run01 --dry-run
```

- Native DAO-G + DAO-P gradients. The guider predicts energy internally from the sampled structure.
- Pass the shared DAO-G bundle root containing both the finetune and guider directories.
- DAO-P checkpoint is a manual asset. Package GPU smoke pending.

## diffcsp

DiffCSP · CSP

### 论文与作者

- Crystal Structure Prediction by Joint Equivariant Diffusion。Rui Jiao, Wenbing Huang, Peijia Lin, Jiaqi Han, Pin Chen, Yutong Lu, Yang Liu。DOI `10.52202/075280-0767`。[查看论文](https://doi.org/10.52202/075280-0767)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `diffcsp/mp20/csp/diffcsp`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `128`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the MP-20 structure prediction checkpoint and its own hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/mp20/csp/diffcsp/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/mp20/csp/diffcsp/hparams.yaml` |
| source | 可自动下载 | [`DiffCSP-7121d159826efa2ba9500bf299250d96da37f146.zip`](https://codeload.github.com/jiaor17/DiffCSP/zip/7121d159826efa2ba9500bf299250d96da37f146) | `$CACHE/sources/DiffCSP-7121d159826efa2ba9500bf299250d96da37f146` |

作者源码版本为 `7121d159826efa2ba9500bf299250d96da37f146`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info diffcsp
invdestool download diffcsp --dry-run
invdestool generate diffcsp --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## diffcsp_carbon_csp

DiffCSP · CSP

### 论文与作者

- Crystal Structure Prediction by Joint Equivariant Diffusion。Rui Jiao, Wenbing Huang, Peijia Lin, Jiaqi Han, Pin Chen, Yutong Lu, Yang Liu。DOI `10.52202/075280-0767`。[查看论文](https://doi.org/10.52202/075280-0767)

### 环境与输入

训练数据为 **Carbon-24**。模型库相对路径为 `diffcsp/carbon-24/csp/diffcsp_carbon_csp`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `5e-07` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the Carbon-24 structure prediction checkpoint and its own hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`epoch=3619-step=43439.ckpt`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/carbon-24/csp/diffcsp_carbon_csp/epoch=3619-step=43439.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/carbon-24/csp/diffcsp_carbon_csp/hparams.yaml` |
| source | 可自动下载 | [`DiffCSP-7121d159826efa2ba9500bf299250d96da37f146.zip`](https://codeload.github.com/jiaor17/DiffCSP/zip/7121d159826efa2ba9500bf299250d96da37f146) | `$CACHE/sources/DiffCSP-7121d159826efa2ba9500bf299250d96da37f146` |

作者源码版本为 `7121d159826efa2ba9500bf299250d96da37f146`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info diffcsp_carbon_csp
invdestool download diffcsp_carbon_csp --dry-run
invdestool generate diffcsp_carbon_csp --formula C8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## equicsp_mp20

EquiCSP · CSP

### 论文与作者

- Equivariant Diffusion for Crystal Structure Prediction。Peijia Lin, Pin Chen, Rui Jiao, Qing Mo, Cen Jianhuan, Wenbing Huang, Yang Liu, Dan Huang, Yutong Lu。论文集未列 DOI。[查看论文](https://proceedings.mlr.press/v235/lin24b.html)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `equicsp/mp20/csp/equicsp_mp20`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `128`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `5e-06` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the author MP-20 checkpoint and its matching hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1Dw945rCLCT3jbQ8FZsAxCCVMjeo-PByc) | `$CACHE/models/equicsp/mp20/csp/equicsp_mp20/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1Dw945rCLCT3jbQ8FZsAxCCVMjeo-PByc) | `$CACHE/models/equicsp/mp20/csp/equicsp_mp20/hparams.yaml` |
| source | 可自动下载 | [`EquiCSP-d7921c37260f05386fde021d29e0724f995ee9c3.zip`](https://codeload.github.com/EmperorJia/EquiCSP/zip/d7921c37260f05386fde021d29e0724f995ee9c3) | `$CACHE/sources/EquiCSP-d7921c37260f05386fde021d29e0724f995ee9c3` |

作者源码版本为 `d7921c37260f05386fde021d29e0724f995ee9c3`。

源码目录需要包含 `equicsp/common/data_utils.py`。

```bash
invdestool info equicsp_mp20
invdestool download equicsp_mp20 --dry-run
invdestool generate equicsp_mp20 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Saved sampler schedule supports only N=1..52 and Z=1..100. Inputs are never truncated.

## equicsp_mpts52

EquiCSP · CSP

### 论文与作者

- Equivariant Diffusion for Crystal Structure Prediction。Peijia Lin, Pin Chen, Rui Jiao, Qing Mo, Cen Jianhuan, Wenbing Huang, Yang Liu, Dan Huang, Yutong Lu。论文集未列 DOI。[查看论文](https://proceedings.mlr.press/v235/lin24b.html)

### 环境与输入

训练数据为 **MPTS52**。模型库相对路径为 `equicsp/mpts52/csp/equicsp_mpts52`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `128`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `5e-06` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the author MPTS-52 checkpoint and its matching hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/1Dw945rCLCT3jbQ8FZsAxCCVMjeo-PByc) | `$CACHE/models/equicsp/mpts52/csp/equicsp_mpts52/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/1Dw945rCLCT3jbQ8FZsAxCCVMjeo-PByc) | `$CACHE/models/equicsp/mpts52/csp/equicsp_mpts52/hparams.yaml` |
| source | 可自动下载 | [`EquiCSP-d7921c37260f05386fde021d29e0724f995ee9c3.zip`](https://codeload.github.com/EmperorJia/EquiCSP/zip/d7921c37260f05386fde021d29e0724f995ee9c3) | `$CACHE/sources/EquiCSP-d7921c37260f05386fde021d29e0724f995ee9c3` |

作者源码版本为 `d7921c37260f05386fde021d29e0724f995ee9c3`。

源码目录需要包含 `equicsp/common/data_utils.py`。

```bash
invdestool info equicsp_mpts52
invdestool download equicsp_mpts52 --dry-run
invdestool generate equicsp_mpts52 --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Saved sampler schedule supports only N=1..52 and Z=1..100. Inputs are never truncated.

## gemsdiff

GemsDiff · CSP

### 论文与作者

- Vector Field Oriented Diffusion Model for Crystal Material Generation。Astrid Klipfel, Yaël Fregier, Adlane Sayede, Zied Bouraoui。DOI `10.1609/aaai.v38i20.30224`。[查看论文](https://doi.org/10.1609/aaai.v38i20.30224)

### 环境与输入

训练数据为 **Author MP dataset**。模型库相对路径为 `gemsdiff/author-mp-dataset/csp/gemsdiff`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `diffusion_steps` | `100` | integer `minimum=1` | Number of diffusion steps. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`best.pt`](https://media.githubusercontent.com/media/aklipf/gemsdiff/main/runs/without_cell_diffusion/training_2024_02_23_01_40_14_mp_110/best.pt) | `$CACHE/models/gemsdiff/author-mp-dataset/csp/gemsdiff/best.pt` |
| model | 可自动下载 | [`hparams.json`](https://media.githubusercontent.com/media/aklipf/gemsdiff/main/runs/without_cell_diffusion/training_2024_02_23_01_40_14_mp_110/hparams.json) | `$CACHE/models/gemsdiff/author-mp-dataset/csp/gemsdiff/hparams.json` |
| source | 可自动下载 | [`gemsdiff-5781f80eb072d313b3b3f1ac4bca34cb5feef1d7.zip`](https://codeload.github.com/aklipf/gemsdiff/zip/5781f80eb072d313b3b3f1ac4bca34cb5feef1d7) | `$CACHE/sources/GemsDiff-5781f80eb072d313b3b3f1ac4bca34cb5feef1d7` |

作者源码版本为 `5781f80eb072d313b3b3f1ac4bca34cb5feef1d7`。

源码目录需要包含 `src/utils/hparams.py`。

```bash
invdestool info gemsdiff
invdestool download gemsdiff --dry-run
invdestool generate gemsdiff --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## mat2seq_recovered

Mat2Seq · CSP

### 论文与作者

- Invariant Tokenization of Crystalline Materials for Language Model Enabled Generation。Keqiang Yan, Xiner Li, Hongyi Ling, Kenna Ashen, Carl Edwards, Raymundo Arróyave, Marinka Zitnik, Heng Ji, Xiaofeng Qian, Xiaoning Qian, Shuiwang Ji。arXiv DOI `10.48550/arXiv.2503.00152`。[查看论文](https://doi.org/10.48550/arXiv.2503.00152)

### 环境与输入

训练数据为 **Large-corpus pretraining**。模型库相对路径为 `mat2seq/large-corpus-pretraining/csp/mat2seq_recovered`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `4`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use the author Mat2Seq subdirectory as the source root. InvDesTool supports the recovered-tokenizer configuration listed in this card.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `temperature` | `1.0` | number `exclusive_minimum=0` | Sampling temperature. The selected model applies it in its native sampler. |
| `top_k` | `10` | integer `minimum=1` | Restrict each token choice to the K highest-scored tokens. |
| `max_new_tokens` | `3000` | integer `minimum=1` | Maximum number of generated tokens. |

### 文件与下载

Follow the pretrained checkpoint link in the author README and select carl_500000_ckpt.pt. Set the source path to OpenMat/Mat2Seq inside the pinned AIRS checkout.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`carl_500000_ckpt.pt`](https://github.com/divelab/AIRS/blob/594e8bad8cd0b24a207c818e09b39ccc0aebcd4d/OpenMat/Mat2Seq/README.md) | `$CACHE/models/mat2seq/large-corpus-pretraining/csp/mat2seq_recovered/carl_500000_ckpt.pt` |
| source | 手动准备 | [`作者源码目录`](https://github.com/divelab/AIRS/tree/594e8bad8cd0b24a207c818e09b39ccc0aebcd4d/OpenMat/Mat2Seq) | `$CACHE/sources/Mat2Seq-594e8bad8cd0b24a207c818e09b39ccc0aebcd4d` |

作者源码版本为 `594e8bad8cd0b24a207c818e09b39ccc0aebcd4d`。

源码目录需要包含 `mat2seq/_model.py`。

```bash
invdestool info mat2seq_recovered
invdestool download mat2seq_recovered --dry-run
invdestool generate mat2seq_recovered --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Paper-based unknown_prop ID642 recovery; not author-confirmed tokenizer metadata.

## omatg

OMatG · CSP

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/csp/omatg`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `210` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-CSP/resolve/main/Linear-ODE/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/csp/omatg/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-CSP/resolve/main/Linear-ODE/train.yaml) | `$CACHE/models/omatg/mp20/csp/omatg/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info omatg
invdestool download omatg --dry-run
invdestool generate omatg --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## uflowcsp

uFlowCSP · CSP

### 论文与作者

- uFlowCSP: Crystal Structure Prediction using Mean flow generative models。Sourin Dey, Dipannoy Das Gupta, Lai Wei, Sadman Sadeed Omee, Jianjun Hu。arXiv DOI `10.48550/arXiv.2609.09799`。[查看论文](https://doi.org/10.48550/arXiv.2609.09799)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `uflowcsp/mp20/csp/uflowcsp`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `20`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `lightning==2.4.0`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- The author code imports lightning.pytorch. Other legacy models use pytorch_lightning, so keep both distributions in the candidate shared environment.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `num_steps` | `5` | integer `minimum=1` | Number of sampling steps. |
| `noise_scale` | `1.0` | number `minimum=0` | Noise scale passed to the native flow sampler. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`meanflow_mp20benchmark.ckpt`](https://ndownloader.figshare.com/files/69274087) | `$CACHE/models/uflowcsp/mp20/csp/uflowcsp/model.ckpt` |
| source | 可自动下载 | [`uFlowCSP-9063033c160d25cea248645d9d6af993ff471478.zip`](https://codeload.github.com/usccolumbia/uFlowCSP/zip/9063033c160d25cea248645d9d6af993ff471478) | `$CACHE/sources/uFlowCSP-9063033c160d25cea248645d9d6af993ff471478` |

作者源码版本为 `9063033c160d25cea248645d9d6af993ff471478`。

源码目录需要包含 `src/models/meanflow_raw_module.py`。

```bash
invdestool info uflowcsp
invdestool download uflowcsp --dry-run
invdestool generate uflowcsp --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## uni3dar

Uni-3DAR · CSP

### 论文与作者

- Unified Cross-Scale 3D Generation and Understanding via Autoregressive Modeling。Shuqi Lu, Haowei Lin, Lin Yao, Zhifeng Gao, Xiaohong Ji, Yitao Liang, Weinan E, Linfeng Zhang, Guolin Ke。arXiv DOI `10.48550/arXiv.2503.16278`。[查看论文](https://doi.org/10.48550/arXiv.2503.16278)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `uni-3dar/mp20/csp/uni3dar`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `20`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Install the author Uni-Core runtime for the selected PyTorch/CUDA version. This is additional to the shared pip requirements.

输入为精确整数组成。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `tree_temperature` | `0.4` | number `minimum=0` | Tree token sampling temperature. |
| `atom_temperature` | `0.3` | number `minimum=0` | Atom token sampling temperature. |
| `xyz_temperature` | `0.3` | number `minimum=0` | Coordinate token sampling temperature. |
| `count_temperature` | `1.0` | number `minimum=0` | Atom count token sampling temperature. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`mp20_csp.pt`](https://huggingface.co/dptech/Uni-3DAR/resolve/main/mp20_csp.pt) | `$CACHE/models/uni-3dar/mp20/csp/uni3dar/mp20_csp.pt` |
| source | 可自动下载 | [`Uni-3DAR-bba82f5ffdcd85963e1dff68a52415cbf046e6c7.zip`](https://codeload.github.com/dptech-corp/Uni-3DAR/zip/bba82f5ffdcd85963e1dff68a52415cbf046e6c7) | `$CACHE/sources/Uni-3DAR-bba82f5ffdcd85963e1dff68a52415cbf046e6c7` |

作者源码版本为 `bba82f5ffdcd85963e1dff68a52415cbf046e6c7`。

源码目录需要包含 `uni3dar/models/uni3dar_sampler.py`。

```bash
invdestool info uni3dar
invdestool download uni3dar --dry-run
invdestool generate uni3dar --formula Li2O --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_adit

ADiT · DNG

### 论文与作者

- All-atom Diffusion Transformers: Unified generative modelling of molecules and materials。Chaitanya K. Joshi, Xiang Fu, Yi-Lun Liao, Vahe Gharakhanyan, Benjamin Kurt Miller, Anuroop Sriram, Zachary W. Ulissi。arXiv DOI `10.48550/arXiv.2503.03965`。[查看论文](https://doi.org/10.48550/arXiv.2503.03965)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.

## dng_cdvae

CDVAE · DNG

### 论文与作者

- Crystal Diffusion Variational Autoencoder for Periodic Material Generation。Tian Xie, Xiang Fu, Octavian-Eugen Ganea, Regina Barzilay, Tommi Jaakkola。arXiv DOI `10.48550/arXiv.2110.06197`。[查看论文](https://doi.org/10.48550/arXiv.2110.06197)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.

## dng_chemeleon_alex

Chemeleon · DNG

### 论文与作者

- Exploration of crystal chemical space using text-guided generative artificial intelligence。Hyunsoo Park, Anthony Onwuli, Aron Walsh。DOI `10.1038/s41467-025-59636-y`。[查看论文](https://doi.org/10.1038/s41467-025-59636-y)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `chemeleon/alex-mp20/dng/dng_chemeleon_alex`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`chemeleon-dng_ckpts.tar.gz`](https://ndownloader.figshare.com/files/54966305)，包内 `ckpts/chemeleon_dng_alex_mp_20_v0.0.2.ckpt` | `$CACHE/models/chemeleon/alex-mp20/dng/dng_chemeleon_alex/chemeleon_dng_alex_mp_20_v0.0.2.ckpt` |
| source | 可自动下载 | [`chemeleon-dng-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f.zip`](https://codeload.github.com/hspark1212/chemeleon-dng/zip/1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f) | `$CACHE/sources/Chemeleon-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f` |

作者源码版本为 `1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f`。

源码目录需要包含 `chemeleon_dng/diffusion/diffusion_module.py`。

```bash
invdestool info dng_chemeleon_alex
invdestool download dng_chemeleon_alex --dry-run
invdestool generate dng_chemeleon_alex --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_chemeleon_mp20

Chemeleon · DNG

### 论文与作者

- Exploration of crystal chemical space using text-guided generative artificial intelligence。Hyunsoo Park, Anthony Onwuli, Aron Walsh。DOI `10.1038/s41467-025-59636-y`。[查看论文](https://doi.org/10.1038/s41467-025-59636-y)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `chemeleon/mp20/dng/dng_chemeleon_mp20`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`chemeleon-dng_ckpts.tar.gz`](https://ndownloader.figshare.com/files/54966305)，包内 `ckpts/chemeleon_dng_mp_20_v0.0.2.ckpt` | `$CACHE/models/chemeleon/mp20/dng/dng_chemeleon_mp20/chemeleon_dng_mp_20_v0.0.2.ckpt` |
| source | 可自动下载 | [`chemeleon-dng-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f.zip`](https://codeload.github.com/hspark1212/chemeleon-dng/zip/1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f) | `$CACHE/sources/Chemeleon-1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f` |

作者源码版本为 `1f1fc6d2f84a790e821d36d25ef2cc76c9254a5f`。

源码目录需要包含 `chemeleon_dng/diffusion/diffusion_module.py`。

```bash
invdestool info dng_chemeleon_mp20
invdestool download dng_chemeleon_mp20 --dry-run
invdestool generate dng_chemeleon_mp20 --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_con_default

Con-CDVAE · DNG

### 论文与作者

- Con-CDVAE: A method for the conditional generation of crystal structures。Cai-Yuan Ye, Hong-Ming Weng, Quan-Sheng Wu。DOI `10.1016/j.commt.2024.100003`。[查看论文](https://doi.org/10.1016/j.commt.2024.100003)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `con-cdvae/mp20/dng/dng_con_default`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use legacy PyTorch Lightning. Keep the released checkpoint and author TRAIN tables paired with the selected conditioning variant.

输入为每个结构的目标原子数和采样次数。
- 必需条件包括 `formation_energy_per_atom`（eV/atom）。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch=330-step=17543.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/epoch%3D330-step%3D17543.ckpt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_default/epoch=330-step=17543.ckpt` |
| model | 可自动下载 | [`hparams.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams.yaml) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_default/hparams.yaml` |
| model | 可自动下载 | [`lattice_scaler.pt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/lattice_scaler.pt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_default/lattice_scaler.pt` |
| model | 可自动下载 | [`prior_default-epoch=95-step=10176.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/prior_default-epoch%3D95-step%3D10176.ckpt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_default/prior_default-epoch=95-step=10176.ckpt` |
| model | 可自动下载 | [`hparams_prior_default.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams_prior_default.yaml) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_default/hparams_prior_default.yaml` |
| source | 可自动下载 | [`Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10.zip`](https://codeload.github.com/cyye001/Con-CDVAE/zip/a83bd863b8beee6427493a45ead73dfb7b5f7a10) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10` |
| data | 可自动下载 | [`train.csv`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv` |

作者源码版本为 `a83bd863b8beee6427493a45ead73dfb7b5f7a10`。

源码目录需要包含 `concdvae/common/data_utils.py`。

```bash
invdestool info dng_con_default
invdestool download dng_con_default --dry-run
invdestool generate dng_con_default --num-atoms 8 --conditions '{"formation_energy_per_atom": -2.0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Author TRAIN property table required for the native prior; data_path is the directory containing mp4conz/train.csv.

## dng_con_full

Con-CDVAE · DNG

### 论文与作者

- Con-CDVAE: A method for the conditional generation of crystal structures。Cai-Yuan Ye, Hong-Ming Weng, Quan-Sheng Wu。DOI `10.1016/j.commt.2024.100003`。[查看论文](https://doi.org/10.1016/j.commt.2024.100003)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `con-cdvae/mp20/dng/dng_con_full`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use legacy PyTorch Lightning. Keep the released checkpoint and author TRAIN tables paired with the selected conditioning variant.

输入为每个结构的目标原子数和采样次数。
- 必需条件包括 `formation_energy_per_atom`（eV/atom）, `band_gap`（eV）, `e_above_hull`（eV/atom）, `spacegroup`, `crystal_system`（author integer encoding 0..6）, `n_atom`。
- `n_atom` 可从输入派生。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch=330-step=17543.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/epoch%3D330-step%3D17543.ckpt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_full/epoch=330-step=17543.ckpt` |
| model | 可自动下载 | [`hparams.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams.yaml) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_full/hparams.yaml` |
| model | 可自动下载 | [`lattice_scaler.pt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/lattice_scaler.pt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_full/lattice_scaler.pt` |
| model | 可自动下载 | [`prior_full-epoch=95-step=10176.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/prior_full-epoch%3D95-step%3D10176.ckpt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_full/prior_full-epoch=95-step=10176.ckpt` |
| model | 可自动下载 | [`hparams_prior_full.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams_prior_full.yaml) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_full/hparams_prior_full.yaml` |
| source | 可自动下载 | [`Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10.zip`](https://codeload.github.com/cyye001/Con-CDVAE/zip/a83bd863b8beee6427493a45ead73dfb7b5f7a10) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10` |
| data | 可自动下载 | [`train.csv`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv` |

作者源码版本为 `a83bd863b8beee6427493a45ead73dfb7b5f7a10`。

源码目录需要包含 `concdvae/common/data_utils.py`。

```bash
invdestool info dng_con_full
invdestool download dng_con_full --dry-run
invdestool generate dng_con_full --num-atoms 8 --conditions '{"formation_energy_per_atom": -2.0, "band_gap": 0, "e_above_hull": 0, "spacegroup": 1, "crystal_system": 0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Author TRAIN property table required for the native prior; data_path is the directory containing mp4conz/train.csv.

## dng_con_less

Con-CDVAE · DNG

### 论文与作者

- Con-CDVAE: A method for the conditional generation of crystal structures。Cai-Yuan Ye, Hong-Ming Weng, Quan-Sheng Wu。DOI `10.1016/j.commt.2024.100003`。[查看论文](https://doi.org/10.1016/j.commt.2024.100003)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `con-cdvae/mp20/dng/dng_con_less`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

- Use legacy PyTorch Lightning. Keep the released checkpoint and author TRAIN tables paired with the selected conditioning variant.

输入为每个结构的目标原子数和采样次数。
- 必需条件包括 `formation_energy_per_atom`（eV/atom）, `n_atom`。
- `n_atom` 可从输入派生。
- 可选条件包括 `band_gap`（eV）, `e_above_hull`（eV/atom）, `spacegroup`, `crystal_system`（author integer encoding 0..6）。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `n_step_each` | `100` | integer `minimum=1` | Number of Langevin updates per noise level. |
| `step_lr` | `0.0001` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `min_sigma` | `0.0` | number `minimum=0` | Minimum noise level included in the Langevin schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`epoch=330-step=17543.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/epoch%3D330-step%3D17543.ckpt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_less/epoch=330-step=17543.ckpt` |
| model | 可自动下载 | [`hparams.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams.yaml) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_less/hparams.yaml` |
| model | 可自动下载 | [`lattice_scaler.pt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/lattice_scaler.pt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_less/lattice_scaler.pt` |
| model | 可自动下载 | [`prior_full-epoch=95-step=10176.ckpt`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/prior_full-epoch%3D95-step%3D10176.ckpt) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_less/prior_full-epoch=95-step=10176.ckpt` |
| model | 可自动下载 | [`hparams_prior_full.yaml`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/src/model/mp20_format/hparams_prior_full.yaml) | `$CACHE/models/con-cdvae/mp20/dng/dng_con_less/hparams_prior_full.yaml` |
| source | 可自动下载 | [`Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10.zip`](https://codeload.github.com/cyye001/Con-CDVAE/zip/a83bd863b8beee6427493a45ead73dfb7b5f7a10) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10` |
| data | 可自动下载 | [`train.csv`](https://raw.githubusercontent.com/cyye001/Con-CDVAE/a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv) | `$CACHE/sources/Con-CDVAE-a83bd863b8beee6427493a45ead73dfb7b5f7a10/data/mp4conz/train.csv` |

作者源码版本为 `a83bd863b8beee6427493a45ead73dfb7b5f7a10`。

源码目录需要包含 `concdvae/common/data_utils.py`。

```bash
invdestool info dng_con_less
invdestool download dng_con_less --dry-run
invdestool generate dng_con_less --num-atoms 8 --conditions '{"formation_energy_per_atom": -2.0}' --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.
- Author TRAIN property table required for the native prior; data_path is the directory containing mp4conz/train.csv.

## dng_crysbfn

CrysBFN · DNG

### 论文与作者

- A Periodic Bayesian Flow for Material Generation。Hanlin Wu, Yuxuan Song, Jingjing Gong, Ziyao Cao, Yawen Ouyang, Jianbing Zhang, Hao Zhou, Wei-Ying Ma, Jingjing Liu。arXiv DOI `10.48550/arXiv.2502.02016`。[查看论文](https://doi.org/10.48550/arXiv.2502.02016)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.

## dng_crystaldit_mp20

CrystalDiT · DNG

### 论文与作者

- CrystalDiT: Simple Diffusion Transformers for Crystal Generation。Xiaohan Yi, Guikun Xu, Zhong Zhang, Liu Liu, Yatao Bian, Xi Xiao, Peilin Zhao。DOI `10.1609/aaai.v40i2.37121`。[查看论文](https://doi.org/10.1609/aaai.v40i2.37121)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `crystaldit/mp20/dng/dng_crystaldit_mp20`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11`、`torch==2.8.0+cu126`, `timm==1.0.15`。

- Install timm, matplotlib, scipy and tqdm in the runtime. The doctor command checks their presence. The CrystalDiT a3 GPU smoke used a separate author runtime.

输入为采样次数，组成与原子数由模型生成。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

公开的固定参数为 `max_atoms=20`, `hidden_size=512`, `depth=18`, `num_heads=8`, `timesteps=1000`, `beta_schedule="linear"`, `max_length=46.7425`, `filter_rare_gases=true`。

### 文件与下载

Put the author CrystalDiT checkout in the source directory. Use doctor --verify-hashes to match the listed inference files to the reference tree.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`best_model.pt`](https://huggingface.co/xiaohan-yi/CrystalDiT/resolve/4798bc7328ef1b09265f629b24c7dd94d1fd6f7d/best_model.pt) | `$CACHE/models/crystaldit/mp20/dng/dng_crystaldit_mp20/best_model.pt` |
| source | 手动准备 | [`作者源码目录`](https://github.com/hanyi2021/CrystalDiT) | `$CACHE/sources/CrystalDiT-tree-49908d673b97fb36cfa36274be7dd03fed1c3687` |

作者源码版本为 `tree-49908d673b97fb36cfa36274be7dd03fed1c3687`。

源码目录需要包含 `crystal_diffusion.py`, `crystal_dit.py`, `crystal_representation.py`, `diffusion/__init__.py`, `diffusion/diffusion_utils.py`, `diffusion/gaussian_diffusion.py`, `diffusion/models.py`, `diffusion/respace.py`, `diffusion/timestep_sampler.py`, `generate_crystals.py`。

```bash
invdestool info dng_crystaldit_mp20
invdestool download dng_crystaldit_mp20 --dry-run
invdestool generate dng_crystaldit_mp20 --num-samples 2 --gpu 0 --output run01 --dry-run
```

- Unconditional DNG: pass num_samples. Native decoding determines composition and atom count (20 slots).
- Supply the author source checkout with source_path. The checkpoint can be fetched from the pinned release.
- Benchmark generation passed separately; package GPU smoke pending.

## dng_crystalflow_mp20

CrystalFlow · DNG

### 论文与作者

- CrystalFlow: a flow-based generative model for crystalline materials。Xiaoshan Luo, Zhenyu Wang, Qingchang Wang, Xuechen Shao, Jian Lv, Lei Wang, Yanchao Wang, Yanming Ma。DOI `10.1038/s41467-025-64364-4`。[查看论文](https://doi.org/10.1038/s41467-025-64364-4)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `crystalflow/mp20/dng/dng_crystalflow_mp20`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `N` | `100` | integer `minimum=1` | Number of integration steps in the native sampling schedule. |
| `step_lr` | `0.01` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |
| `anneal_coords` | `false` | boolean | Enable coordinate annealing. |
| `anneal_type` | `false` | boolean | Native annealing schedule family. |
| `anneal_slope` | `0.0` | number `minimum=0` | Slope for the annealing schedule. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`ckpt-v1.0.0.zip`](https://github.com/ixsluo/CrystalFlow/releases/download/v1.0.0-alpha.1/ckpt-v1.0.0.zip)，包内 `DNG-mp-20/epoch=2694-step=72765.ckpt` | `$CACHE/models/crystalflow/mp20/dng/dng_crystalflow_mp20/epoch=2694-step=72765.ckpt` |
| model | 可自动下载 | [`ckpt-v1.0.0.zip`](https://github.com/ixsluo/CrystalFlow/releases/download/v1.0.0-alpha.1/ckpt-v1.0.0.zip)，包内 `DNG-mp-20/hparams.yaml` | `$CACHE/models/crystalflow/mp20/dng/dng_crystalflow_mp20/hparams.yaml` |
| source | 可自动下载 | [`CrystalFlow-d77d6d0ac870d9bab5245276e9b60e569a6b50d8.zip`](https://codeload.github.com/ixsluo/CrystalFlow/zip/d77d6d0ac870d9bab5245276e9b60e569a6b50d8) | `$CACHE/sources/CrystalFlow-d77d6d0ac870d9bab5245276e9b60e569a6b50d8` |

作者源码版本为 `d77d6d0ac870d9bab5245276e9b60e569a6b50d8`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info dng_crystalflow_mp20
invdestool download dng_crystalflow_mp20 --dry-run
invdestool generate dng_crystalflow_mp20 --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_crystalformer

CrystalFormer · DNG

### 论文与作者

- Space group informed transformer for crystalline materials generation。Zhendong Cao, Xiaoshan Luo, Jian Lv, Lei Wang。DOI `10.1016/j.scib.2025.09.035`。[查看论文](https://doi.org/10.1016/j.scib.2025.09.035)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.

## dng_crystalite

Crystalite · DNG

### 论文与作者

- Crystalite: A Lightweight Transformer for Efficient Crystal Modeling。Tin Hadži Veljković, Joshua Rosenthal, Ivor Lončarić, Jan-Willem van de Meent。arXiv DOI `10.48550/arXiv.2604.02270`。[查看论文](https://doi.org/10.48550/arXiv.2604.02270)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.

## dng_diffcsp_carbon

DiffCSP · DNG

### 论文与作者

- Crystal Structure Prediction by Joint Equivariant Diffusion。Rui Jiao, Wenbing Huang, Peijia Lin, Jiaqi Han, Pin Chen, Yutong Lu, Yang Liu。DOI `10.52202/075280-0767`。[查看论文](https://doi.org/10.52202/075280-0767)

### 环境与输入

训练数据为 **Carbon-24**。模型库相对路径为 `diffcsp/carbon-24/dng/dng_diffcsp_carbon`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-05` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the Carbon-24 ab initio generation checkpoint and its own hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`epoch=3619-step=43439.ckpt`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/carbon-24/dng/dng_diffcsp_carbon/epoch=3619-step=43439.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/carbon-24/dng/dng_diffcsp_carbon/hparams.yaml` |
| source | 可自动下载 | [`DiffCSP-7121d159826efa2ba9500bf299250d96da37f146.zip`](https://codeload.github.com/jiaor17/DiffCSP/zip/7121d159826efa2ba9500bf299250d96da37f146) | `$CACHE/sources/DiffCSP-7121d159826efa2ba9500bf299250d96da37f146` |

作者源码版本为 `7121d159826efa2ba9500bf299250d96da37f146`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info dng_diffcsp_carbon
invdestool download dng_diffcsp_carbon --dry-run
invdestool generate dng_diffcsp_carbon --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_diffcsp_mp20

DiffCSP · DNG

### 论文与作者

- Crystal Structure Prediction by Joint Equivariant Diffusion。Rui Jiao, Wenbing Huang, Peijia Lin, Jiaqi Han, Pin Chen, Yutong Lu, Yang Liu。DOI `10.52202/075280-0767`。[查看论文](https://doi.org/10.52202/075280-0767)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `diffcsp/mp20/dng/dng_diffcsp_mp20`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `5e-06` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the MP-20 ab initio generation checkpoint and its own hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`last.ckpt`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/mp20/dng/dng_diffcsp_mp20/last.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/mp20/dng/dng_diffcsp_mp20/hparams.yaml` |
| source | 可自动下载 | [`DiffCSP-7121d159826efa2ba9500bf299250d96da37f146.zip`](https://codeload.github.com/jiaor17/DiffCSP/zip/7121d159826efa2ba9500bf299250d96da37f146) | `$CACHE/sources/DiffCSP-7121d159826efa2ba9500bf299250d96da37f146` |

作者源码版本为 `7121d159826efa2ba9500bf299250d96da37f146`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info dng_diffcsp_mp20
invdestool download dng_diffcsp_mp20 --dry-run
invdestool generate dng_diffcsp_mp20 --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_diffcsp_perov

DiffCSP · DNG

### 论文与作者

- Crystal Structure Prediction by Joint Equivariant Diffusion。Rui Jiao, Wenbing Huang, Peijia Lin, Jiaqi Han, Pin Chen, Yutong Lu, Yang Liu。DOI `10.52202/075280-0767`。[查看论文](https://doi.org/10.52202/075280-0767)

### 环境与输入

训练数据为 **Perov-5**。模型库相对路径为 `diffcsp/perov-5/dng/dng_diffcsp_perov`。
建议使用候选环境 `legacy-cu121`（Python 3.10）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.10.19`、`torch==2.4.1`, `numpy==1.26.4`, `pymatgen==2023.8.10`, `pytorch-lightning==1.9.5`, `torch-geometric==2.5.3`, `torch-scatter==2.1.2+pt24cu121`。

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `step_lr` | `1e-06` | number `exclusive_minimum=0` | Step size used by the native diffusion sampler. |

### 文件与下载

Choose the Perov-5 ab initio generation checkpoint and its own hparams.yaml.

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 手动准备 | [`epoch=2749-step=32999.ckpt`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/perov-5/dng/dng_diffcsp_perov/epoch=2749-step=32999.ckpt` |
| model | 手动准备 | [`hparams.yaml`](https://drive.google.com/drive/folders/11WOc9lTZN4hkIY7SKLCIrbsTMGy9TsoW?usp=sharing) | `$CACHE/models/diffcsp/perov-5/dng/dng_diffcsp_perov/hparams.yaml` |
| source | 可自动下载 | [`DiffCSP-7121d159826efa2ba9500bf299250d96da37f146.zip`](https://codeload.github.com/jiaor17/DiffCSP/zip/7121d159826efa2ba9500bf299250d96da37f146) | `$CACHE/sources/DiffCSP-7121d159826efa2ba9500bf299250d96da37f146` |

作者源码版本为 `7121d159826efa2ba9500bf299250d96da37f146`。

源码目录需要包含 `diffcsp/common/data_utils.py`。

```bash
invdestool info dng_diffcsp_perov
invdestool download dng_diffcsp_perov --dry-run
invdestool generate dng_diffcsp_perov --num-atoms 5 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_flowllm

FlowLLM · DNG

### 论文与作者

- FlowLLM: Flow Matching for Material Generation with Large Language Models as Base Distributions。Anuroop Sriram, Benjamin Kurt Miller, Ricky T. Q. Chen, Brandon M. Wood。arXiv DOI `10.48550/arXiv.2410.23405`。[查看论文](https://doi.org/10.48550/arXiv.2410.23405)

状态为调研候选，等待接入生成适配器。

- Complete runnable checkpoint has not been verified.

## dng_flowmm

FlowMM · DNG

### 论文与作者

- FlowMM: Generating Materials with Riemannian Flow Matching。Benjamin Kurt Miller, Ricky T. Q. Chen, Anuroop Sriram, Brandon M Wood。arXiv DOI `10.48550/arXiv.2406.04713`。[查看论文](https://doi.org/10.48550/arXiv.2406.04713)

状态为调研候选，等待接入生成适配器。

- Complete runnable checkpoint has not been verified.

## dng_mattergen_chemical_system

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_chemical_system`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/chemical_system/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_chemical_system/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/chemical_system/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_chemical_system/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_chemical_system
invdestool download dng_mattergen_chemical_system --dry-run
invdestool generate dng_mattergen_chemical_system --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_chemical_system_energy_above_hull

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_chemical_system_energy_above_hull`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/chemical_system_energy_above_hull/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_chemical_system_energy_above_hull/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/chemical_system_energy_above_hull/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_chemical_system_energy_above_hull/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_chemical_system_energy_above_hull
invdestool download dng_mattergen_chemical_system_energy_above_hull --dry-run
invdestool generate dng_mattergen_chemical_system_energy_above_hull --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_dft_band_gap

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_dft_band_gap`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/dft_band_gap/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_dft_band_gap/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/dft_band_gap/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_dft_band_gap/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_dft_band_gap
invdestool download dng_mattergen_dft_band_gap --dry-run
invdestool generate dng_mattergen_dft_band_gap --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_dft_mag_density

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_dft_mag_density`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/dft_mag_density/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_dft_mag_density/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/dft_mag_density/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_dft_mag_density/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_dft_mag_density
invdestool download dng_mattergen_dft_mag_density --dry-run
invdestool generate dng_mattergen_dft_mag_density --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_dft_mag_density_hhi_score

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_dft_mag_density_hhi_score`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/dft_mag_density_hhi_score/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_dft_mag_density_hhi_score/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/dft_mag_density_hhi_score/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_dft_mag_density_hhi_score/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_dft_mag_density_hhi_score
invdestool download dng_mattergen_dft_mag_density_hhi_score --dry-run
invdestool generate dng_mattergen_dft_mag_density_hhi_score --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_mattergen_base

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_mattergen_base`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/mattergen_base/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_mattergen_base/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/mattergen_base/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_mattergen_base/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_mattergen_base
invdestool download dng_mattergen_mattergen_base --dry-run
invdestool generate dng_mattergen_mattergen_base --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_ml_bulk_modulus

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_ml_bulk_modulus`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/ml_bulk_modulus/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_ml_bulk_modulus/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/ml_bulk_modulus/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_ml_bulk_modulus/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_ml_bulk_modulus
invdestool download dng_mattergen_ml_bulk_modulus --dry-run
invdestool generate dng_mattergen_ml_bulk_modulus --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_mp_20_base

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `mattergen/mp20/dng/dng_mattergen_mp_20_base`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/mp_20_base/checkpoints/last.ckpt) | `$CACHE/models/mattergen/mp20/dng/dng_mattergen_mp_20_base/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/mp_20_base/config.yaml) | `$CACHE/models/mattergen/mp20/dng/dng_mattergen_mp_20_base/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_mp_20_base
invdestool download dng_mattergen_mp_20_base --dry-run
invdestool generate dng_mattergen_mp_20_base --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_mattergen_space_group

MatterGen · DNG

### 论文与作者

- A generative model for inorganic materials design。Claudio Zeni, Robert Pinsler, Daniel Zügner, Andrew Fowler, Matthew Horton, Xiang Fu, Zilong Wang, Aliaksandra Shysheya, Jonathan Crabbé, Shoko Ueda, Roberto Sordillo, Lixin Sun, Jake Smith, Bichlien Nguyen, Hannes Schulz, Sarah Lewis, Chin-Wei Huang, Ziheng Lu, Yichi Zhou, Han Yang, Hongxia Hao, Jielan Li, Chunlei Yang, Wenjie Li, Ryota Tomioka, Tian Xie。DOI `10.1038/s41586-025-08628-5`。[查看论文](https://doi.org/10.1038/s41586-025-08628-5)

### 环境与输入

训练数据为 **Alex-MP20**。模型库相对路径为 `mattergen/alex-mp20/dng/dng_mattergen_space_group`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `32`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the pinned MatterGen author checkout and its inference dependencies. Keep the selected checkpoint and its config.yaml together.

输入为每个结构的目标原子数和采样次数。

### 采样参数

该配置使用原生采样设置，暂无可覆盖的采样参数。

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`last.ckpt`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/space_group/checkpoints/last.ckpt) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_space_group/checkpoints/last.ckpt` |
| model | 可自动下载 | [`config.yaml`](https://huggingface.co/microsoft/mattergen/resolve/5244495dd9a979ff71abc7548a0b14b9deb0069a/checkpoints/space_group/config.yaml) | `$CACHE/models/mattergen/alex-mp20/dng/dng_mattergen_space_group/config.yaml` |
| source | 可自动下载 | [`mattergen-92423660a8bd70e83679086e88f88596d484dc16.zip`](https://codeload.github.com/microsoft/mattergen/zip/92423660a8bd70e83679086e88f88596d484dc16) | `$CACHE/sources/MatterGen-92423660a8bd70e83679086e88f88596d484dc16` |

作者源码版本为 `92423660a8bd70e83679086e88f88596d484dc16`。

源码目录需要包含 `mattergen/generator.py`。

```bash
invdestool info dng_mattergen_space_group
invdestool download dng_mattergen_space_group --dry-run
invdestool generate dng_mattergen_space_group --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_EncDec-ODE-Gamma

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_EncDec-ODE-Gamma`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `840` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/EncDec-ODE-Gamma/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_EncDec-ODE-Gamma/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/EncDec-ODE-Gamma/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_EncDec-ODE-Gamma/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_EncDec-ODE-Gamma
invdestool download dng_omatg_EncDec-ODE-Gamma --dry-run
invdestool generate dng_omatg_EncDec-ODE-Gamma --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_EncDec-SDE-Gamma

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_EncDec-SDE-Gamma`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `610` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/EncDec-SDE-Gamma/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_EncDec-SDE-Gamma/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/EncDec-SDE-Gamma/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_EncDec-SDE-Gamma/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_EncDec-SDE-Gamma
invdestool download dng_omatg_EncDec-SDE-Gamma --dry-run
invdestool generate dng_omatg_EncDec-SDE-Gamma --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_Linear-ODE

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_Linear-ODE`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `150` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Linear-ODE/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Linear-ODE/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Linear-ODE/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Linear-ODE/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_Linear-ODE
invdestool download dng_omatg_Linear-ODE --dry-run
invdestool generate dng_omatg_Linear-ODE --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_Linear-ODE-Gamma

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_Linear-ODE-Gamma`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `130` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Linear-ODE-Gamma/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Linear-ODE-Gamma/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Linear-ODE-Gamma/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Linear-ODE-Gamma/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_Linear-ODE-Gamma
invdestool download dng_omatg_Linear-ODE-Gamma --dry-run
invdestool generate dng_omatg_Linear-ODE-Gamma --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_Linear-SDE-Gamma

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_Linear-SDE-Gamma`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `710` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Linear-SDE-Gamma/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Linear-SDE-Gamma/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Linear-SDE-Gamma/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Linear-SDE-Gamma/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_Linear-SDE-Gamma
invdestool download dng_omatg_Linear-SDE-Gamma --dry-run
invdestool generate dng_omatg_Linear-SDE-Gamma --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_Trig-ODE

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_Trig-ODE`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `860` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Trig-ODE/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Trig-ODE/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Trig-ODE/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Trig-ODE/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_Trig-ODE
invdestool download dng_omatg_Trig-ODE --dry-run
invdestool generate dng_omatg_Trig-ODE --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_Trig-ODE-Gamma

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_Trig-ODE-Gamma`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `680` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Trig-ODE-Gamma/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Trig-ODE-Gamma/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Trig-ODE-Gamma/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Trig-ODE-Gamma/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_Trig-ODE-Gamma
invdestool download dng_omatg_Trig-ODE-Gamma --dry-run
invdestool generate dng_omatg_Trig-ODE-Gamma --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_Trig-SDE-Gamma

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_Trig-SDE-Gamma`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `760` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Trig-SDE-Gamma/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Trig-SDE-Gamma/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/Trig-SDE-Gamma/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_Trig-SDE-Gamma/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_Trig-SDE-Gamma
invdestool download dng_omatg_Trig-SDE-Gamma --dry-run
invdestool generate dng_omatg_Trig-SDE-Gamma --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_VESBD-ODE

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_VESBD-ODE`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `330` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/VESBD-ODE/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_VESBD-ODE/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/VESBD-ODE/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_VESBD-ODE/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_VESBD-ODE
invdestool download dng_omatg_VESBD-ODE --dry-run
invdestool generate dng_omatg_VESBD-ODE --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_VPSBD-ODE

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_VPSBD-ODE`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `710` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/VPSBD-ODE/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_VPSBD-ODE/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/VPSBD-ODE/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_VPSBD-ODE/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_VPSBD-ODE
invdestool download dng_omatg_VPSBD-ODE --dry-run
invdestool generate dng_omatg_VPSBD-ODE --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_omatg_VPSBD-SDE

OMatG · DNG

### 论文与作者

- Open Materials Generation with Stochastic Interpolants。Philipp Hoellmer, Thomas Egg, Maya M. Martirossyan, Eric Fuemmeler, Zeren Shui, Amit Gupta, Pawan Prakash, Adrian Roitberg, Mingjie Liu, George Karypis, Mark Transtrum, Richard G. Hennig, Ellad B. Tadmor, Stefano Martiniani。arXiv DOI `10.48550/arXiv.2502.02582`。[查看论文](https://doi.org/10.48550/arXiv.2502.02582)

### 环境与输入

训练数据为 **MP20**。模型库相对路径为 `omatg/mp20/dng/dng_omatg_VPSBD-SDE`。
建议使用候选环境 `modern-cu126`（Python 3.11）。默认批大小为 `64`。
用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)

原运行环境的核心版本为 Python `3.11.15`、`torch==2.8.0+cu126`, `numpy==2.4.4`, `pymatgen==2026.5.4`, `pytorch-lightning==2.6.0`, `lightning==2.5.5`, `torch-geometric==2.7.0`, `torch-scatter==2.1.2+pt28cu126`。

- Use the selected OMatG variant’s own train.yaml and checkpoint. The inference dependencies come from the author checkout.

输入为每个结构的目标原子数和采样次数。

### 采样参数

| 参数 | 默认值 | 类型与约束 | 用途 |
|---|---|---|---|
| `integration_time_steps` | `870` | integer `minimum=1` | Number of integration steps in the native flow solver. |

### 文件与下载

| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |
|---|---|---|---|
| model | 可自动下载 | [`checkpoint.ckpt`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/VPSBD-SDE/checkpoint.ckpt) | `$CACHE/models/omatg/mp20/dng/dng_omatg_VPSBD-SDE/checkpoint.ckpt` |
| model | 可自动下载 | [`train.yaml`](https://huggingface.co/OMatG/MP-20-DNG/resolve/6af2cc9a1fa569341fb7a08a542490868ab84867/VPSBD-SDE/train.yaml) | `$CACHE/models/omatg/mp20/dng/dng_omatg_VPSBD-SDE/train.yaml` |
| source | 可自动下载 | [`OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f.zip`](https://codeload.github.com/FERMat-ML/OMatG/zip/ed80cb86fd69d4f4d14164c6635b0a8d4939b34f) | `$CACHE/sources/OMatG-ed80cb86fd69d4f4d14164c6635b0a8d4939b34f` |

作者源码版本为 `ed80cb86fd69d4f4d14164c6635b0a8d4939b34f`。

源码目录需要包含 `omg/omg_lightning.py`。

```bash
invdestool info dng_omatg_VPSBD-SDE
invdestool download dng_omatg_VPSBD-SDE --dry-run
invdestool generate dng_omatg_VPSBD-SDE --num-atoms 8 --gpu 0 --output run01 --dry-run
```

- Adapter extracted from benchmark-tested inference code; this package revision has not yet had a new GPU smoke test.

## dng_symmcd

SymmCD · DNG

### 论文与作者

- SymmCD: Symmetry-Preserving Crystal Generation with Diffusion Models。Daniel Levy, Siba Smarak Panigrahi, Sékou-Oumar Kaba, Qiang Zhu, Kin Long Kelvin Lee, Mikhail Galkin, Santiago Miret, Siamak Ravanbakhsh。arXiv DOI `10.48550/arXiv.2502.03638`。[查看论文](https://doi.org/10.48550/arXiv.2502.03638)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.

## dng_uni3dar

Uni-3DAR · DNG

### 论文与作者

- Unified Cross-Scale 3D Generation and Understanding via Autoregressive Modeling。Shuqi Lu, Haowei Lin, Lin Yao, Zhifeng Gao, Xiaohong Ji, Yitao Liang, Weinan E, Linfeng Zhang, Guolin Ke。arXiv DOI `10.48550/arXiv.2503.16278`。[查看论文](https://doi.org/10.48550/arXiv.2503.16278)

状态为调研候选，等待接入生成适配器。

- Downloaded assets or research candidate only; no packaged native DNG adapter yet.
