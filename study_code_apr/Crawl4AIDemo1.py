import asyncio
from crawl4ai import AsyncWebCrawler
from crawl4ai.extraction_strategy import LLMExtractionStrategy

async def demo():
    url = "https://www.cna.com.tw/news/aspt/202509270072.aspx"  # 单篇新闻

    async with AsyncWebCrawler() as crawler:
        # LLM 配置（0.7.4 版本）
        from config import config

        llm_config = {
            "provider": "qwen-turbo",
            "api_token": config.dashscope_api_key,
        }

        # 定义 LLMExtractor
        extractor = LLMExtractionStrategy(
            llm=llm_config,
            schema={
                "title": "string",
                "author": "string",
                "publish_time": "string",
                "content": "string",
                "url": "string"
            },
            extraction_prompt="""
请从下面的新闻 HTML 中提取：
1. 新闻标题
2. 作者（如果有）
3. 发布时间
4. 正文内容
5. 新闻链接
返回 JSON 格式。
"""
            # html_field="raw_html"  # 强制使用原始 HTML
        )

        # 抓取并提取
        result = await crawler.arun(
            url,
            extractors=[extractor]
        )

        # 调试：打印清洗后的 HTML，看看 LLM 是否能读取到正文
        print("=== Cleaned HTML（前500字符） ===")
        print(result.cleaned_html[:500])

        # 输出 LLM 提取结果
        print("\n=== LLM 提取结果 ===")
        print(result.extracted_content)  # JSON 格式

asyncio.run(demo())