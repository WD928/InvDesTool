# 最少环境方案与冲突说明

本次仅只读检查现有解释器的 `importlib.metadata`。没有导入模型、加载权重、查询 GPU、安装依赖或修改环境。逐包版本及 Requires-Dist 保存在 [environment_inventory.json](environment_inventory.json)，机器可读方案随包分发，可通过 `invdestool envs` 查看。

## 推荐目标：2 个推理环境，入口包不另计

| 环境 | 建议 Python / 数值栈 | 接入的模型 |
|---|---|---|
| `legacy-cu121` | Python 3.10，Torch 2.4.1，CUDA 12.1，NumPy 1.26.4，pymatgen 2023.8.10，pytorch-lightning 1.9.5，PyG 2.5.3 | DiffCSP CSP/DNG、CrystalFlow CSP/DNG、EquiCSP、DAO-G（含 DAO-P 引导）、CrysBFN-CSP、Con/cond-CDVAE、CrystaLLM、Mat2Seq、GemsDiff、uFlowCSP，共 28 个配置 |
| `modern-cu126` | Python 3.11，Torch 2.8.0，CUDA 12.6，NumPy 2.4.4，pymatgen 2026.5.4，pytorch-lightning 2.6.0，PyG 2.7.0 | Chemeleon CSP/DNG、Crystalite-CSP、OMatG CSP/DNG、Uni-3DAR-CSP、MatterGen、CrystalFormer-CSP、CrystalDiT-DNG，共 30 个配置 |

CrystalDiT 使用 `timm==1.0.15`、与 Torch 匹配的 `torchvision` 和 `matplotlib`。新共享环境仍待验证，可用 `python=` 绑定现有 CrystalDiT 解释器。

JAX 0.6.2 / jaxlib 0.6.2 / Haiku 0.0.15 放入 modern 环境，由 CrystalFormer 自己的子进程使用。关闭 XLA 预分配，避免包自行预占整卡。legacy 中额外保留 `lightning==2.4.0` 给 uFlow；旧模型导入 `pytorch_lightning`，uFlow 导入 `lightning.pytorch`，两个命名空间可以共存。modern 对应 `lightning==2.5.5`。

**“2 个”是保留当前已用核心版本的最少分组目标。** Torch 2.4 与 2.8 的精确版本不能同时存在于一个 Python 环境，已知两组已构成下界。两组之内的完整依赖合并、安装求解及模型 GPU 测试尚未完成，因此目前不能保证两环境已经足够覆盖每个源码实现，也不能宣称任何移植方案都绝不可能只用一个环境。保留现有版本减少无依据的模型移植。

如果 modern 的 JAX CUDA 插件和驱动无法兼容，可单设 JAX 环境并复用同一工具包入口。新增配置接通时需重新评估分组。

## 必须分清的冲突

| 冲突 | 具体原因与处理 |
|---|---|
| Torch / PyG 扩展二进制 ABI | `torch-scatter 2.1.2+pt24cu121` 与 `2.1.2+pt28cu126` 针对不同 Torch/CUDA 构建；`torch-sparse`、`torch-cluster` 同理。不能复制 `.so`、混装两套 wheel 或只改 CUDA_VISIBLE_DEVICES 来修复。按组选择对应 wheel。 |
| pytorch-lightning / torchmetrics | 旧权重和作者代码已用 1.9.5 / 0.11.4，现代代码已用 2.6.0 / 1.9.0；相同分发包只能装一个版本。安装上游训练 requirements 可能升级旧栈，必须受约束安装。 |
| NumPy / pymatgen | 旧版扩展与旧 API 保留 NumPy 1.26.4 / pymatgen 2023.8.10；现代作者代码使用 NumPy 2.4.4 / pymatgen 2026.5.4。版本不同本身不是无法移植的证明，本轮选择保留运行依据。 |
| Python 3.10 / 3.11 | checkpoint 中 Python 对象、原生扩展和 wheel 标签随解释器变化。不能拿 3.10 的 site-packages 直接挂到 3.11。 |
| UniCore / FlashAttention | Uni-3DAR 需要作者实际使用的 UniCore 实现。不能仅凭同名 `unicore` 在 PyPI 可安装就替代。包内保留已用的 SDPA 推理适配，不自动重编译扩展。 |
| JAX GPU 插件与 Torch | 分发包命名通常允许共存，但 GPU 插件、驱动、cuDNN 等仍需实际验证，未因静态依赖可解就认定无冲突。 |
| MatterGen 的旧 NumPy API | `np.math` 兼容别名仅在该模型子进程生效；Sparse/Cluster 必须使用 pt28cu126 版本。不能把旧 pt24 扩展加入 modern 的 PYTHONPATH。 |

每次模型都在独立进程中运行，因此不同作者的 `src`、Hydra resolver、`os.chdir` 等不污染调用者。**进程隔离不能解决同一个环境内的二进制/版本冲突**，故仍需环境分组。

CrystalFlow 的源码也使用 `diffcsp` 包名，与 DiffCSP 不能在同一 Python 进程里混合导入。两者可以共享兼容的依赖环境，但本工具始终分别启动新进程，并将该次选中的源码目录放在导入路径首位。

## 如何准备新环境

```bash
# 导出到一个新的目录，仅写文件，不执行安装
invdestool envs --export ./runtime-recipes

# 示例：使用已有的 Python 3.10 和 3.11，分别新建两个环境
python3.10 -m venv ./runtime-legacy
python3.11 -m venv ./runtime-modern

./runtime-legacy/bin/python -m pip install -r runtime-recipes/legacy-cu121.requirements.txt
./runtime-modern/bin/python -m pip install -r runtime-recipes/modern-cu126.requirements.txt
```

这两份文件是共享核心版本骨架，**不是所有作者依赖的完整锁文件**。模型特有依赖仍须结合固定源码准备；UniCore 等需官方源码/对应 wheel。后续应在空白环境完成完整解析与安装，并先用 `pip check` 检查元数据，再运行逐模型最小推理，才能发布完整锁文件。本轮没有执行这些安装命令。

建议创建隔离的虚拟环境，并通过以下命令绑定解释器。已有兼容环境的使用者可以直接指定对应 Python 路径。

```bash
invdestool configure-runtime legacy-cu121 --python /your/runtime-legacy/bin/python
invdestool configure-runtime modern-cu126 --python /your/runtime-modern/bin/python

invdestool configure diffcsp \
  --model-path /your/models/diffcsp/mp_csp --source-path /your/repos/DiffCSP

invdestool configure dng_crystaldit_mp20 --python /your/crystaldit/bin/python
invdestool doctor dng_crystaldit_mp20 --verify-hashes --runtime
```

选择解释器时，调用时指定的 Python 优先，其次是模型单独保存的 Python、环境组保存的 Python，最后是启动InvDesTool的 Python。`invdestool info MODEL` 会显示当前选中的解释器、原运行环境的核心版本和该模型的额外依赖说明。`doctor --runtime` 可检查模块是否存在，完整运行验证仍需在目标环境中实际生成。
