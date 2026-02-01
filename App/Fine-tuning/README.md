# Fine-tuning

**概述** ✅

该目录用于微调/适配大语言模型（示例使用 Qwen1.5-0.5B + LoRA），包含从数据抽取、数据集准备、微调训练到微调后加载与测试的完整流程示例。

---

## 目录结构与关键文件 🔧

- `Qwen1.5-0.5B/` — 基础模型（本地或下载好的权重目录）。
- `qwen_finetuned_demo/` — 微调（LoRA）后保存的模型输出目录。
- `datasets/` — 原始或处理后的训练数据（JSONL / JSON 格式）。
- `dataExtraction.py` — 从大数据集中筛选金融相关样本并导出为训练样本的脚本。
- `beforeFineTuningDemo1.py` — 在微调前对基础模型做推理测试的示例。
- `fineTuningDemo1.py` — 核心微调脚本（用 `transformers.Trainer` + `peft` 做 LoRA 微调）。
- `afterFineTuningDemo1.py` — 加载基模型 + LoRA 权重并演示推理的脚本。
- `train_financial_5.json` 等 — 提取/子集数据示例（可能在 `datasets/` 中）。

---

## 运行与使用提示 ⚠️

- 推荐依赖：
  - `torch`（或 MPS/CPU 设置）
  - `transformers`
  - `peft`（LoRA 支持）
  - `datasets`（如果需要）

- 运行要点：
  1. 先准备好基础模型（`Qwen1.5-0.5B`）并调整 `fineTuningDemo1.py` 中的 `dataset_path`、`model_path` 为正确路径；
  2. 对资源有限的机器可采用 `device_map="cpu"`、`dtype=torch.float16` 或 BF16（M 芯片）并开启 `gradient_checkpointing`；
  3. 小样本时可用 `gradient_accumulation_steps` 来模拟较大 batch；
  4. 训练结束后会把 LoRA 权重保存到 `qwen_finetuned_demo/`，通过 `afterFineTuningDemo1.py` 加载并测试。

---

## 小贴士 💡

- 若使用 GPU，请确认 `CUDA` 驱动和 `torch` 版本兼容；对 Apple Silicon（M 系列）建议使用 BF16 并设置 `device_map` 以避免 OOM。 
- 如需把训练脚本改为分布式/更高性能训练，可替换为 `accelerate` 或 `trl` 等工具链。

---

如需，我可以：
- 把 `fineTuningDemo1.py` 改写成更通用的 CLI/配置化脚本；
- 添加训练/验证拆分与评估脚本；
- 或加入一个最小的单元测试用于检测数据加载与模型保存。