import asyncio
import os
from crawl4ai import AsyncWebCrawler
from crawl4ai.extraction_strategy import LLMExtractionStrategy, create_llm_config
from config import config

# 设置 OpenAI API Key
os.environ["OPENAI_API_KEY"] = config.openai_api_key
os.environ["OPENAI_API_BASE"] = "https://api.openai.com/v1"
os.environ["OPENAI_API_TYPE"] = "openai"

# -------------------------
# 设置 VPN / 代理
# -------------------------
# 假设你的本地 VPN 代理端口是 7890
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"

async def demo():
    url = "https://www.cna.com.tw/news/aspt/202509270072.aspx"

    async with AsyncWebCrawler() as crawler:
        # 定义提取器，依赖 LLMExtractionStrategy
        extractor = LLMExtractionStrategy(
            schema={
                "news_title": "string",
                "news_content": "string",
                "current_page_url": "string"
            },
            extraction_prompt="""
请从下面的 HTML 页面中提取：
1. 新闻标题
2. 新闻正文内容
3. 当前页面 URL
返回 JSON 格式。
""",
            html_field="fit_html"
        )

        # 抓取网页
        result = await crawler.arun(url)
        html = getattr(result, "fit_html", "") or ""

        # 调用 LLMExtractionStrategy
        extracted = extractor.extract(ix=0, html=html, url=url)

        print("\n=== LLM 提取结果 ===")
        print(extracted)

# 运行
asyncio.run(demo())