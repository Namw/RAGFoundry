# study_code

**概述** ✅
`study_code` 目录是项目的练习与示例集合，包含各种小 demo（验证概念、学习第三方库用法、对接 LLM 服务等）。这些脚本多数为教学/演示用途，而非生产库。

---

## 重要示例文件 🔎

- `ReActDemo.py` — 简化版 ReAct 流程演示（工具调用 + 思考/行动循环）。
- `chromaDemo1.py` — 演示如何连接并列出 Chroma 数据库中的集合。
- `embedbDemo1.py` — 使用 DashScope/OpenAI 生成 embedding 并保存到 Chroma 的示例。
- `chunkedDemo.py` — 演示 Flask 的分块响应（Server-Sent chunked response）。
- `autogenDemo1.py` — 多 agent 协作与自动化执行代码的示例（使用 `autogen` 框架）。
- `langGraphDemo.py` — 用 `langgraph` 构建状态图并演示简单路由/节点执行。

---

## 如何运行 🏃

- 大多数示例可以直接用 `python` 运行，例如：

```bash
python study_code/chromaDemo1.py
python study_code/embedbDemo1.py
```

- 某些示例依赖外部服务或 API（如 DashScope/OpenAI、Chroma 等），请在运行前在 `config.py` 中配置对应的 API Key 和 base_url。

---

## 依赖 & 建议 ✨

- 常见依赖：`chromadb`, `openai`/`dashscope`, `flask`, `autogen` 等。
- 这些脚本适合用作学习和快速验证；如果希望将其中某个 demo 工程化，我可以帮你提取成可复用模块并补充测试。