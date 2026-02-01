import asyncio
from crawl4ai import AsyncWebCrawler
from langchain_core.messages import HumanMessage

from BaseTool.ChatDashScope import ChatDashScope

# ===== 自定义 LLM 提取器 =====
class MyLLMExtractor:
    def __init__(self, llm_client):
        self.client = llm_client

    async def extract(self, html: str, prompt: str):
        # 使用 DashScope LLM 完成提取
        return await self.client.async_chat([HumanMessage(content=prompt + "\n" + html)])

# ===== demo 函数 =====
async def demo():
    url = "https://www.cna.com.tw/news/aspt/202509270072.aspx"

    # 初始化阿里 DashScope 客户端
    from config import config

    llm_client = ChatDashScope(
        api_key=config.dashscope_api_key,
        model="qwen-turbo",
        base_url=config.dashscope_base_url
    )

    # 初始化 LLM 提取器
    extractor = MyLLMExtractor(llm_client)

    async with AsyncWebCrawler() as crawler:
        # 异步抓取网页
        result = await crawler.arun(url)

        # 拼接完整 HTML（head + body）
        head_html = getattr(result, "head_html", "")
        body_html = getattr(result, "fit_html", "")
        full_html = head_html + body_html

        # 定义提取 prompt
        prompt = """
请从下面的 HTML 页面中提取：
1. 新闻标题
2. 新闻正文内容
3. 当前页面 URL
返回 JSON 格式。
"""

        # 调用 LLM 提取
        extracted = await extractor.extract(html=full_html, prompt=prompt)

        # 输出结果
        print("\n=== 抓取 HTML（前500字符） ===")
        print(full_html[:500])
        print("\n=== LLM 提取结果 ===")
        print(extracted)

# ===== 运行 demo =====
asyncio.run(demo())