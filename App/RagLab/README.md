# RagLab

**概述** ✅

`RagLab` 是用于探索和对比不同分块（chunking）与检索策略的实验室：包含 `FixedChunk`（定长分块）、`SemanticChunk`（基于 embedding 的语义分块）与 `StructureChunk`（基于 Excel/结构化表格的分块）三种思路的实现与示例。

---

## 子模块与关键脚本 🔬

### FixedChunk 🔧
- `FixedlengthChunking.py` — 使用 `unstructured.partition.pdf` + 固定长度切分（`RecursiveCharacterTextSplitter`）并用在线 embedding（DashScope）写入 Chroma，最后演示检索示例。
- `chunkMetadata*.py`、`chunkQueryLlmRP.py` — 针对分块的元数据分析、可视化与查询流程工具。

### SemanticChunk 🧠
- `SemanticEbdChunk.py` — 使用本地或 HuggingFace embedding（`BAAI/bge-large-zh-v1.5`）与自定义 `EmbeddingBasedTextSplitter`，按语义合并分块并写入 Chroma。
- `SemanticChunkQuery.py` / `SemanticLlmChunk.py` — 提供查询与基于 LLM 的聚合/摘要逻辑示例。

### StructureChunk 📊
- `ExcelChunker.py`, `StructureChunkExcel*.py` — 针对结构化 Excel 表格进行分块、提取（按 sheet/列）并生成带 metadata 的 chunks。
- `StructureChunkQuery.py`, `StructureChunkQueryEbdApi.py` — 基于分块的检索、精排（FlagReranker）并调用 LLM 生成最终答案（示例中演示了如何把文件名 + sheet 名标注在回答中）。

---

## 运行提示 & 依赖 ⚠️

- 常见依赖：
  - `chromadb`, `langchain` 相关包、`HuggingFaceEmbeddings`, `PyMuPDF (fitz)`, `unstructured`, `pandas`, `numpy`。
  - 若使用在线 embedding（DashScope），需在 `config.py` 中配置 `dashscope_api_key` 与 `dashscope_base_url`。
  - Reranker 依赖（如 `FlagReranker`）需准备好本地模型/缓存路径。

- 注意事项：
  - 实验脚本常常对文件绝对路径有依赖（例如示例中指向 Downloads 或项目外路径），运行前请修改为本地实际路径；
  - 在做 Excel 分块时，保留 `sheet_name`、`row` 等元数据可以在回答中给出来源引用，这对可解释性很有帮助；
  - 可以把每种分块方式封装成可复用函数/类，便于做 A/B 对比与自动化评估。

---

如果你愿意，我可以：
- 将 `RagLab` 中的常用步骤抽成统一的工具库（如 `rags.lab.utils`），并补充单元测试；
- 为三种分块策略写一个对比评估脚本，输出召回/精排/回答质量的对比表格。