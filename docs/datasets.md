# 批量实验与自定义数据集

安装后可直接预览内置样本。下面的命令为 3 个样本各计划 2 个候选，每次向模型提交最多 2 个候选。

```bash
invdestool run crystalite_mp20 invdestool-demo --num-samples 2 --batch-size 2 --dry-run
```

使用 `idt.run()` 或 `invdestool run` 提交整个数据集。实际生成使用指定的物理 GPU 和模型运行环境。`download=True` 或 `--download` 表示同意下载缺少的权重和源码。可将 `invdestool-demo` 替换为 JSON 文件路径，Python 接口也接受字典或样本列表。

## CSP 数据

每个样本使用唯一字符串 `id`。`composition` 接受精确整数式或元素计数字典。带必需条件的模型在该样本中使用 `conditions`。把下面的样本保存为 `my-csp.json`。

```json
{
  "name": "my-csp",
  "task": "CSP",
  "cases": [
    {"id": "li2o", "composition": "Li2O", "num_samples": 2},
    {"id": "nacl", "composition": {"Na": 1, "Cl": 1}, "num_samples": 5},
    {"id": "mgo", "composition": "MgO"}
  ]
}
```

在文件所在目录运行下列命令，预览生成计划。

```bash
invdestool run crystalite_mp20 my-csp.json --num-samples 9 --batch-size 5 --dry-run
```

输出中的 `sample_num_samples` 为 `{"li2o": 2, "nacl": 5, "mgo": 5}`。`MgO` 沿用本批已填的最大值 5。三个样本合计 12 次尝试，每批最多 5 个候选，所以 `planned_batches` 为 3。

如需在生成后进行 CPU 结构匹配，可以给样本添加 `reference`，例如 `"reference": "refs/li2o.cif"`。相对 CIF 路径以数据集文件所在目录为准。也可以传入由 `atomic_numbers`、`lattice`（Å）和 `frac_coords` 组成的字典。参考晶胞的元素计数应与输入组成一致。

## DNG 数据

支持指定原子数的模型可以在同次调用中为各样本指定不同 `num_atoms`。由模型决定原子数的配置使用 `id`、模型接受的可选条件和可选的候选数。

```python
import invdestool as idt

cases = [{"id": "size-6", "num_atoms": 6}, {"id": "size-10", "num_atoms": 10}]
plan = idt.run("dng_diffcsp_mp20", cases, num_samples=3, batch_size=4, dry_run=True)
print(plan["sample_num_samples"])
```

两条 DNG 样本都没有设置逐样本数量，因此使用全局 `num_samples=3`。输出为 `{'size-6': 3, 'size-10': 3}`。

## 逐样本候选数

CSP 和 DNG 样本都可以填写正整数 `num_samples`。有填写的样本使用自己的值，空缺样本使用本批所有已填写值的最大值。只有整批都未填写时，才使用 `idt.run(..., num_samples=N)` 或 CLI 的 `--num-samples N`，默认每条 1 个。

Python 可以直接传入样本列表，得到与 CSP 命令行示例相同的候选数量。

```python
import invdestool as idt

cases = [
    {"id": "li2o", "composition": "Li2O", "num_samples": 2},
    {"id": "nacl", "composition": "NaCl", "num_samples": 5},
    {"id": "mgo", "composition": "MgO"},
]
plan = idt.run("crystalite_mp20", cases, num_samples=9, batch_size=5, dry_run=True)
print(plan["sample_num_samples"])
```

## 结果与指标

- `samples.json` 以用户提供的样本 ID 归集候选、状态、CIF 路径和参考匹配结果。`attempts.json` 记录每个候选的完整结果和失败原因。
- `dataset.json` 保存本次使用的输入和参考数据快照。`metrics.json` 保存汇总、种子、批大小和数据集快照的 SHA256。
- `generation_rate` 为成功导出几何的候选比例，分母为所有样本计划候选数之和。`samples.json` 和 `dataset.json` 保存各样本最终采用的数量，`metrics.json` 的 `num_samples` 记录未填写样本采用的默认值。
- 有参考结构的 CSP 样本计算 MR@1、MR@K 和匹配样本的平均最佳归一化 RMSD。`K` 取本批最大候选数。MR@K 的分母为有参考且计划候选数至少为 `K` 的样本数，分母为零时省略该项。失败尝试计入指标，匹配超时或采样中断导致的未知按上下界报告。匹配容差和时限随指标保存。

`batch_size` 限制每批候选数。该设置与随机种子一起影响生成复现。采样器若在一批中抛出错误，已完成批次保留，尚未执行的候选记为未知。

## 内置样本来源

`invdestool-demo` 选取 ICTS 条目 `v5_00083`、`v5_00184` 和 `v5_00020`，供检查安装后的调用流程。三项参考来自 Kamal Choudhary 的 NIST JARVIS-DFT 3D 数据集（2022-12-12 快照），以 CC BY 4.0 许可发布。InvDesTool将所选结构整理为精确组成和参考晶胞几何。上游 DOI、许可链接和记录 ID 随包保留。[样本与来源](../src/invdestool/data/invdestool-demo.json)
