# BaseTool

**概述** ✅
BaseTool 包含与向量检索、Embedding、文本分块和与 DashScope（阿里云推理服务）相关的工具封装，目的是把底层 SDK（DashScope/OpenAI/Chroma）和项目业务逻辑解耦，提供可复用的组件。

---

## 主要文件与作用 🔧

- `ChatDashScope.py` — 将 DashScope/OpenAI 的 Chat 功能封装为兼容 LangChain 的 `BaseChatModel`（支持 sync / async 调用）。
- `DashScopeEmbeddings.py` — 封装 DashScope 的 embedding 接口，提供 `embed_documents` / `embed_query`。
- `ChromaEmbeddingWrapper.py` — 小型兼容层，把 embedding 模型适配为 Chroma 可接受的接口。
- `ChromaInspector.py` — 用于检查/调试 Chroma 数据库（列出文档、按关键字查找、显示 embedding 信息）。
- `DashScopeReranker.py` — 调用 DashScope 的 rerank 服务对文档按相关性重排序。
- `EmbeddingBasedTextSplitter.py` — 基于语义相似度的文本分块器（先固定分块再按 embedding 动态合并）。

---

## 典型使用示例 💡

- 初始化 DashScope Chat（同步/异步均支持）:

```py
from BaseTool.ChatDashScope import ChatDashScope
llm = ChatDashScope(api_key=..., model="qwen-turbo", base_url="https://...")
resp = llm.chat([HumanMessage(content="你好")])
```

- 使用 Embedding + Chroma 存取向量：

```py
from BaseTool.DashScopeEmbeddings import DashScopeEmbeddings
emb = DashScopeEmbeddings(api_key=..., model="text-embedding-v4", base_url=...)
v = emb.embed_query("查询文本")
```

---

## 依赖 & 备注 ⚠️

- 依赖：`openai`（或 DashScope 兼容 SDK）、`langchain_core`、`chromadb`、`numpy`、`requests` 等。
- 这些工具更多是示例/工程封装，适用于项目内直接调用或作为起点扩展。

---

如需，我可以把每个模块补充更详细的使用说明和单元测试。