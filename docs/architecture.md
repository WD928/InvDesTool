# 开发边界与接口

`invdestool` 是模型调用入口包，当前不接管 benchmark 调度，不训练模型，不默认计算 MLFF 稳定性或评测指标。模型资产、作者源码与运行环境由显式资源配置绑定。

调用链为 `Model.plan` → `doctor` 文件/哈希检查 → 独立模型 Python 的 `_worker.py` → 固定版本的适配代码 → 作者采样器。队列、参考结构和旧输出目录不会进入调用链。CSP 接收精确组成。DNG 的输入由模型卡决定，CrystalDiT 等无条件生成器只接收尝试数。有条件模型使用显式的属性字段。

轻量入口只依赖 Python 标准库。每个调用的模型源码模块、Hydra/JAX/Torch 状态和工作目录局限于子进程；主进程保持原工作目录和环境变量。`load_model` 返回延迟执行的句柄，不返回已经加载到 GPU 的权重对象。默认不自动管理、选择或预留 GPU，调用者传入物理卡号或 UUID。

源码和权重不进入 wheel。`data/models.json` 随包携带模型卡、已记录权重 SHA256、显式下载路径和参数规则。模型源码按版本跨配置缓存，权重按模型配置缓存。配置文件放在所选缓存的 `profiles/`，没有全局固定 GPU 或不可更改的服务器路径。

`_vendor/` 保存工具包使用的推理适配器，worker 在运行时显式绑定所选模型的路径。适配器来源和文件哈希见 [来源记录](adapter_provenance.json)。

结果采用固定尝试账本，保留 `generated`、`conversion_failed`、`generation_failed`、`unsupported_input` 与 `runtime_unknown`。超时或模型加载失败不会触发额外采样。调用者可获得成功结构列表，同时检查全部尝试及 manifest，不能用成功数替代原始预算。

原始 batch 输出在几何检查前写入 `.pt`。几何字段、CIF 和可读 JSON 供正常使用；本包不自动加载用户外部提供的 raw pickle。进程退出、墙钟超时和日志由主进程记录。新调用拒绝已存在输出目录；本版没有隐式 resume，避免不同参数复用旧结果。

模型卡包含适配代码与上游 benchmark 的验证状态。InvDesTool各版本和配置的实际推理证据见[验证记录](validation.md)。环境方案保留 candidate 状态，直至完成干净环境安装和代表配置的验证。
