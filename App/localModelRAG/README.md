# localModelRAG

**概述** ✅

该目录展示如何在本地使用 Ollama（或其它本地模型服务）+ Chroma 构建 RAG（Retrieval-Augmented Generation）流水线：包括文本切分、向量化、持久化到 Chroma、召回、精排与调用本地 LLM 生成答案的流程示例。

---

## 目录结构与关键文件 🔧

- `chroma_db/` — Chroma 持久化数据库目录示例（向量数据存放）。
- `locaMistral.py` — 演示如何直接调用本地 Mistral（Ollama）模型完成对话/生成（支持流式输出）。
- `locaRag.py` — 完整示例：embedding 检索 → reranker 精排 → 将精排 top-k 拼接上下文 → 调用本地 Mistral 回答问题。
- `locaSplitTextEmb.py` — 文本切分、用本地 embedding 模型生成向量并写入 Chroma 的示例（文档入库流程）。
- `locaSplitTextRer.py` — 演示如何用本地 reranker 模型对候选文档进行打分。

---

## 运行与使用提示 ⚠️

- 依赖与前提：
  - 本地安装并配置了 Ollama（或其它本地推理工具），且已拉取对应模型（如 `mistral`, `quentinz/bge-small-zh-v1.5`, `qllama/bge-reranker-v2-m3`）；
  - `chromadb` 可用并有读/写权限；
  - `langchain_text_splitters`（或其它切分工具）用于文本切分。

- 小技巧：
  - 切分时根据文档类型选择合适策略（法律/合同类建议保留句子完整性）；
  - 本地 embedding/reranker 常常输出不同的数值范围，调节排序逻辑（升序/降序）以匹配模型输出格式；
  - 若要做离线索引，先运行 `locaSplitTextEmb.py` 将文档入库，再在查询时利用 `locaRag.py` 复用已存在的 `chroma_db`。

---

如果需要，我可以帮助你：
- 将 `locaRag.py` 改为函数化的模块以便复用；
- 增加数据导入脚本以支持多文件/目录批量索引；
- 添加命令行参数支持（模型名、top_k、db 路径等）。