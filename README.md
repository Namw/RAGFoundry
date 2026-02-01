# ai_study_913 🔬

**概述** ✅

这是一个面向 LLM / RAG / 微调与探索性实验的代码仓库，包含示例、工具封装与实验室脚本，用于验证模型接入、向量化、分块策略和微调流程。

---

## 目录总览 🗂️

- `App/` — 工程化/主题目录，包含：
  - `Fine-tuning/`：LoRA 微调示例（数据准备、训练、加载与推理）。
  - `localModelRAG/`：基于本地模型（Ollama 等）+ Chroma 的 RAG 演示（切分、向量化、检索、精排、生成）。
  - `RagLab/`：分块策略实验室（Fixed / Semantic / Structure）与对比脚本。
- `BaseTool/` — 工具封装（DashScope Chat/Embeddings、Chroma 工具、文本分块器、reranker 等），便于复用。 
- `study_code/` — 各类小 Demo（ReAct、embedding、langgraph、autogen 示例等），以学习和验证为主。
- `study_code_apr/` — 与爬虫/网页抓取（crawl4ai） + LLM 提取结合的示例。 
- `CONFIG_SETUP.md` & `config.py` — 配置说明与项目配置入口（放置 API keys / base_url 等）。
- `requirements.txt` — 推荐的 Python 依赖列表。

---

## 快速上手 ⚡

1. 克隆仓库并创建虚拟环境：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. 填写配置：
- 编辑 `config.py`（或设置环境变量），配置 `dashscope_api_key`、`dashscope_base_url`、`openai_api_key` 等。
- 若使用本地 Ollama/Mistral，请保证本地服务和模型已安装并可用。

3. 运行示例：
- 微调示例（小样本测试）:

```bash
python App/Fine-tuning/fineTuningDemo1.py
```

- 本地 RAG 流程：

```bash
python App/localModelRAG/locaSplitTextEmb.py
python App/localModelRAG/locaRag.py
```

- 爬虫 + LLM 提取示例：

```bash
python study_code_apr/Crawl4AIGptDemo.py
```

---

## 常见提示与注意事项 ⚠️

- **路径**：示例脚本中有些使用了绝对路径（指向本地 Downloads 等），运行前请检查并修改为你的本地路径。 
- **API/网络**：在线服务（DashScope/OpenAI）需要网络与 API Key；在受限网络下需要设置 `HTTP_PROXY`/`HTTPS_PROXY`。 
- **资源**：微调和 embedding 任务对显存/CPU 有要求；可使用 LoRA、gradient_accumulation、或 BF16/MPS（Apple Silicon）来节省资源。
- **安全**：请不要把真实密钥提交到代码库。使用 `.env` 或 CI secret 管理密钥。

---

## 我能帮你做的事情 ✅

- 把任意示例改写为可复用模块或命令行工具（参数化 model、db 路径、top_k 等）。
- 把 README 扩展成详细运行手册（包括示例命令、常见错误排查）。
- 为核心模块补充单元测试或把实验脚本包装成可重复的评估流水线。

---

> 若要我先从哪一件事开始，请告诉我：生成更详细的运行步骤、把 Demo 模块化，还是添加测试与 CI。🔧
