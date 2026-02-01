import asyncio
from playwright.async_api import async_playwright

async def scrape_zhihu_with_login(url, max_scroll=10):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto(url)

        # 手动登录
        print("请在打开的浏览器中完成知乎登录，登录完成后按回车继续...")
        input()

        # 定义选择器（知乎 feed 列表卡片）
        item_selector = ".Card.TopstoryItem"
        prev_count = 0
        results = []

        for i in range(max_scroll):
            # 滚动到底
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

            # 等待新内容加载
            try:
                await page.wait_for_selector(item_selector, timeout=3000)
            except:
                pass

            # 获取元素
            items = await page.locator(item_selector).all()
            new_count = len(items)
            print(f"第 {i+1} 次滚动，当前元素数: {new_count}")

            # 提取标题
            for item in items[prev_count:new_count]:
                title = await item.locator(".ContentItem-title").inner_text() if await item.locator(".ContentItem-title").count() > 0 else "无标题"
                results.append(title)

            # 判断是否有新增
            if new_count == prev_count:
                print("没有新内容，停止滚动")
                break
            prev_count = new_count

            await page.wait_for_timeout(2000)  # 等待加载

        await browser.close()
        return results

# 运行
if __name__ == "__main__":
    url = "https://www.zhihu.com/"
    data = asyncio.run(scrape_zhihu_with_login(url))
    print("\n采集到的标题:")
    for idx, d in enumerate(data, 1):
        print(idx, d)