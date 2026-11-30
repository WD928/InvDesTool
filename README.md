# InvDesTool · 材料逆向设计工具包

InvDesTool is a Python toolkit for inverse materials design. It provides a common interface to pretrained inorganic crystal generators for crystal structure prediction (CSP) and de novo generation (DNG).

InvDesTool 由中国人民大学物理学院的 **InvDesToolTeam** 开发和维护。CSP 从指定化学组成生成候选晶体结构，DNG 则按所选模型的条件生成新结构。两类任务都可通过同一套 Python API 或命令行运行。

## 从 PyPI 安装

需要 Python 3.10 或更高版本。目前发布的是 Alpha 版，安装时使用 `--pre`，或固定到验证过的版本。[PyPI 项目页](https://pypi.org/project/InvDesTool/)

```bash
python -m pip install --pre InvDesTool
# 或固定版本，便于复现
python -m pip install "InvDesTool==0.1.0a13"

python -c "import invdestool; print(invdestool.__version__)"
invdestool models --runnable
```

安装后可在仅有 CPU 的机器上查看模型、预览请求和管理下载。实际生成需准备所选模型的源码、权重和运行环境。[运行环境](docs/environments.md)

## 主要功能

- **统一调用模型**。目前提供 58 个已适配配置（28 CSP、30 DNG），另有 9 个 DNG 调研候选。模型卡列出论文、DOI、输入条件和默认参数。[模型手册](docs/models.md)
- **使用自己的数据集**。从 JSON 或 Python 样本列表批量生成，可逐样本指定候选数。有参考晶体结构时可做结构匹配。[数据集格式](docs/datasets.md)
- **管理权重和运行环境**。支持本地模型库、按需下载、断点续传及共用文件缓存，并可为不同模型指定各自的 Python 解释器。[环境配置](docs/environments.md)
- **追溯生成结果**。输出 CIF、运行配置和逐候选尝试记录。下载与推理的验收范围按版本记录。[验证记录](docs/validation.md)

## Python 快速开始

下面的 Python 示例只预览生成计划，可以直接在普通 Python 环境运行。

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

在 [模型运行环境](docs/environments.md) 中执行实际生成。也可以用 `python=` 指定已准备好的解释器。`download=True` 允许按模型卡获取缺少的权重和源码。已有本地资源时可直接传 `model_path=` 和 `source_path=`。

```python
result = idt.generate("crystalite_mp20", "Li2O", num_samples=4, gpu=0, download=True)
print(result.output_dir)
print(result.structures)
```

每次生成默认在缓存的 `runs/` 下创建独立结果目录，也可用 `output_dir=` 指定新目录。可以通过 `result.attempts` 检查每次尝试的结果。`dry_run=True` 仅校验输入、条件和参数并返回计划。

## 用数据集批量生成和评测

准备好运行环境后，一次调用可生成整个数据集的候选、写出 CIF 并汇总指标。

```python
result = idt.run("crystalite_mp20", "invdestool-demo", num_samples=2, batch_size=2, gpu=0, download=True)
print(result.metrics)
print(result.samples[0]["candidates"])
```

`invdestool-demo` 内置 3 个 ICTS 样本。`num_samples=2` 给每个样本分配 2 个候选，共 6 次尝试。`batch_size=2` 指每批最多送入模型 2 个候选。使用自己的数据时，把数据集名换成 JSON 文件路径或 Python 样本列表。样本也可以各自填写 `num_samples`，未填写的样本沿用本批已填写数量的最大值。[逐样本候选数示例](docs/datasets.md#逐样本候选数) · [数据集格式和指标说明](docs/datasets.md)

## 查看模型与参数

```bash
invdestool models
invdestool models --task CSP
invdestool models --task DNG --runnable
invdestool info diffcsp
invdestool info dng_omatg_Linear-ODE --json
invdestool envs
```

每个配置有独立说明，列出作者、论文、DOI、输入和单位、可调及固定参数、环境和文件布局。已核实的 arXiv DOI 单独标注。EquiCSP 提供论文集链接。`Con-CDVAE` 与 `cond-CDVAE` 是不同模型。[模型手册](docs/models.md)

## 使用本地权重

可保存整个模型库根目录。每个权重包按 `家族/训练集/任务/配置 ID/` 查找，保留配置所需的 checkpoint、参数文件和其他配套文件。默认库位于缓存的 `models/` 目录。Crystalite 的两个配置分别位于 `crystalite/mp20/csp/crystalite_mp20/` 和 `crystalite/mpts52/csp/crystalite_mpts52/`。

已保存的单模型路径优先。库中已有的 `<model-id>/` 平铺目录也可以继续使用。模型目录可放置 `source/` 和 `data/`，单独保存的 `--source-path` 和 `--data-path` 优先。用 `invdestool info MODEL` 查看本机解析出的路径、训练集和所需文件。

```bash
invdestool configure-models-dir ~/crystal-models
invdestool configure-runtime legacy-cu121 --python /your/envs/legacy/bin/python

invdestool configure diffcsp \
  --model-path /your/models/diffcsp/mp_csp \
  --source-path /your/repos/DiffCSP

# 只读检查文件/解释器；--runtime 只探测模块是否存在，不加载模型或访问 GPU
invdestool doctor diffcsp --verify-hashes --runtime

invdestool generate diffcsp --formula Li2O --num-samples 4 \
  --param step_lr=0.00001 --seed 42 --batch-size 4 \
  --gpu 0 --output ./runs/diffcsp_li2o
```

`Li4O2` 会保留 6 个原子的整数输入，不自动约为 `Li2O`。多个输入可重复 `--formula`，也可通过 `--input` 读取 JSON。CrystalFormer 原生约化组成接口例外，会在模型卡中明确说明。

## 下载由使用者决定

使用 `download`、`--download` 或 Python 的 `download=True` 显式获取模型文件。可以随时用 `--dry-run` 或 `dry_run=True` 离线查看计划。

```bash
# 先看文件、下载来源、体积、哈希与本地目标路径
invdestool download crystalite_mp20 --dry-run

# 使用默认路径：$INVDESTOOL_CACHE 或 $XDG_CACHE_HOME/invdestool
# XDG_CACHE_HOME 未设置时使用 ~/.cache/invdestool
invdestool download crystalite_mp20

# 下载支持自动获取的权重，并返回待手动准备的源码和位置
invdestool download dng_crystaldit_mp20 --available-only

# 自定义缓存目录，权重放在其 models/ 下对应的分层目录
invdestool download crystalite_mp20 --cache-dir /your/crystal-cache

# 或精确指定权重和源码目录
invdestool download crystalite_mp20 \
  --model-path /your/models/crystalite/mp20 \
  --source-path /your/repos/crystalite
```

42 个配置的所需资源有自动下载路径，16 个配置含手动步骤。手动项列出作者地址、应选版本、文件名和目标目录。中断时工具保留 `.part` 文件并报告已收字节数。用相同的缓存和下载命令重试，服务器支持 `Range` 时会从断点续传，收齐后再核对 SHA256。同一缓存下，模型变体按 SHA256 复用共用的发布压缩包、直接下载的权重、配置和数据，并按固定版本的下载链接复用源码压缩包。各变体目录保留各自所需的文件。

运行依赖安装在单独环境中。`invdestool envs --export ./runtime-recipes` 可导出两个候选环境的依赖骨架。用 `configure-runtime` 保存组内共用的 Python，或用 `configure MODEL --python` 为该模型覆盖。可以直接绑定已有的合适环境。[运行环境](docs/environments.md)

在 Linux x86_64 上绑定与该配置相符的 Python 后，可以用 `invdestool download MODEL --with-deps` 一并下载共享运行环境的预编译 wheels，也可调用 `model.download(with_deps=True)`。依赖包和 `requirements.txt` 保存到缓存的 `runtimes/<profile>/` 下。模型专用的源码依赖按模型卡准备。macOS 上可照常下载模型并离线查看运行环境清单，例如 `invdestool download MODEL --dry-run`。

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

# 不写文件、不联网、不启动解释器/GPU
plan = model.generate(
    compositions=["Li2O", {"Si": 2}],
    num_samples=4,
    gpu=0,
    output_dir="./runs/example",
    dry_run=True,
)

# 真正调用时使用 dry_run=False，并选择新的输出文件夹
result = model.generate(
    compositions="Li2O", num_samples=4, seed=42,
    gpu=0, output_dir="./runs/diffcsp_example",
)
print(result.manifest)
structures = result.structures        # 几何字典列表，不需要在调用者环境安装 pymatgen
attempts = result.attempts            # 包含失败/未知的全部原始尝试
# structures_pm = result.to_pymatgen()  # 此转换需要调用者另有 pymatgen
```

自动下载用法：`load_model("crystalite_mp20", download=True, cache_dir="/your/cache", python="/your/envs/modern/bin/python")`。如果本地资源已齐全，可以始终使用 `download=False`。

## DNG 与有条件模型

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

Con 的形成能为显式用户请求，不默认填零。`full` 需要六个条件，`less` 的可选条件沿原生 TRAIN 先验；已知 N 从请求派生。需要作者 TRAIN 属性表时，通过 `--data-path` 指定包含 `mp4conz/train.csv` 的数据目录。`crystal_system` 使用作者整数编码 **0..6**。Cond 的压力通过发布 scaler 处理，不截断极端外推。

DNG 的 `num_atoms` 列表每个元素代表一次尝试；标量 N 可配合 `num_samples`。本包目前对 MatterGen 接通的是空性质条件的原生生成接口，模型卡没有暴露的性质引导参数不会假装支持。

CrystalDiT MP20 使用 `num_samples` 指定尝试数，由模型生成组成和原子数，原生上限为 20 个槽位。运行时传入匹配的 `source_path=`。有源码后可用 `download=True` 获取发布权重。DAO-G 四款引导配置组合了 MP20 或 MPTS52 生成器与标准或去重 DAO-P。`model_path=` 指向同时包含生成器和引导器子目录的 DAO-G 资产根目录，具体相对路径可用 `idt.get_model(model_id)["files"]` 查询。

## 环境与结果

主包没有强制第三方依赖，可与任意模型环境一起安装，不必额外建一个入口环境。现有 9 个运行入口的依赖盘点给出 **2 个共享推理环境的合并目标**，以及 JAX 单独保留时的 3 环境备选。两个新环境目前是待验证方案，并非已完成迁移；完整冲突、版本、适用范围与安装骨架见 [environments.md](docs/environments.md)。

每次模型调用使用独立子进程和所选 Python。自动设置 `CUDA_DEVICE_ORDER=PCI_BUS_ID`、`CUDA_VISIBLE_DEVICES=<物理卡>`，模型内部使用 `cuda:0`。不全局固定 GPU，不自动抢占空卡或接管 benchmark 队列。`--timeout` 在子进程外限制整个调用的墙钟时间。

每次生成使用新输出目录，包含 `request.json`、`manifest.json`、`attempts.json`、`runtime.log`、逐批 raw `.pt` 和成功结构的 CIF。不会为了凑成功数补采样。几何转换失败不自动解释为热力学不稳定；未知和失败保留在原始分母中。原始张量由使用者在自己可信的运行环境中产生，本包不会自动反序列化外来的结果 `.pt`。

## 开发与发布状态

在源码目录执行以下命令可进行本地安装、运行测试并构建 wheel。

```bash
python -m pip install .
# CPU 合同/下载/子进程测试，不运行真实模型
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
python -m pip wheel . --no-deps -w dist
```

反馈问题时建议附上 InvDesTool 和 Python 版本、操作系统、模型 ID、可复现的命令和报错。用于研究时，请记录 InvDesTool 版本并引用实际运行的模型论文。[模型手册](docs/models.md)

工具包代码采用 [MIT 许可证](LICENSE)。随包示例数据采用 CC BY 4.0，来源与改动见 [NOTICE](NOTICE)。模型作者的源码、权重和数据依各自许可证获取。适配器来源及改动见 [adapter_provenance.json](docs/adapter_provenance.json)。
