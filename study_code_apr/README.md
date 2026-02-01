# study_code_apr

**概述** ✅
`study_code_apr` 目录包含与网页抓取（crawl4ai）、LLM 驱动的数据提取与演示相关的脚本，展示如何用 LLM 提取结构化信息并与自定义 LLM 客户端（例如 DashScope）集成。

---

## 主要文件说明 🔍

- `Crawl4AIGptDemo.py` — 使用 `crawl4ai` + OpenAI（或 OpenAI 兼容服务）作为提取后端的示例，展示如何用 LLMExtractionStrategy 从 HTML 中抽取字段。
- `Crawl4AIDemo1.py` — 类似示例，展示 `LLMExtractionStrategy` 的配置（包括 `llm_config`）和抓取 + 提取流程。
- `Crawl4AIAliyunDemo.py` — 演示如何把 `BaseTool.ChatDashScope`（DashScope 客户端）和自定义提取器组合，用 DashScope 完成 HTML 提取任务。
- `playwrightDemo1.py` — （如存在）通常用于演示如何借助 Playwright 做抓取前的 JS 渲染或交互。

---

## 运行提示 ⚠️

- 这些示例通常需要在环境变量中配置 API Key（例如 `OPENAI_API_KEY` 或 `DASH_SCOPE` 的 key），且某些网络环境可能需要代理（例子中设置了 `HTTP_PROXY`/`HTTPS_PROXY`）。
- 运行示例前请在项目的 `config.py` 中正确配置 `openai_api_key`、`dashscope_api_key` 和 `dashscope_base_url` 等字段。

---

如果你希望，我可以把这些 Demo 的运行步骤写成更详细的指南，或把其中某个 Demo 改写为可重复运行的测试脚本。