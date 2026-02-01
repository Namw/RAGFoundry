# filename: autogen_web_loop_demo.py
from autogen import UserProxyAgent, AssistantAgent, Agent

import sqlite3
import requests
from bs4 import BeautifulSoup
import time

# -------------------------------
# 1️⃣ 数据库初始化
# -------------------------------
conn = sqlite3.connect("summary_loop.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS summaries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT,
    summary TEXT
)
""")
conn.commit()

# -------------------------------
# 2️⃣ 自定义 Agents
# -------------------------------
class CrawlerAgent(Agent):
    def receive(self, message, sender, request_reply=True, silent=False):
        """
        message: dict with 'type' and 'content'
        """
        if message["type"] != "task_request":
            return {"type": "noop"}

        url = message["content"]
        try:
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            text = soup.get_text(separator="\n", strip=True)
            return {"type": "crawl_result", "content": text, "url": url}
        except Exception as e:
            return {"type": "crawl_error", "content": str(e), "url": url}


class SummarizerAgent(Agent):
    def __init__(self, name="summarizer", llm_config=None):
        super().__init__(name=name)
        self.llm_config = llm_config or {}

    def receive(self, message, sender, request_reply=True, silent=False):
        if message["type"] != "crawl_result":
            return {"type": "noop"}

        content = message["content"]
        url = message["url"]

        assistant = AssistantAgent(name="assistant", llm_config=self.llm_config)
        reply = assistant.receive(
            f"请对以下内容生成简短总结，并检查信息是否完整:\n{content[:1000]}"
        )

        if hasattr(reply, "generations") and reply.generations:
            summary_text = reply.generations[0].text
        else:
            summary_text = str(reply)

        # 判断是否需要重新抓取（简单规则: 总结太短）
        if len(summary_text) < 50:
            return {"type": "re_crawl", "content": url}

        return {"type": "summary_result", "content": summary_text, "url": url}


class DBAgent(Agent):
    def receive(self, message, sender, request_reply=True, silent=False):
        if message["type"] != "summary_result":
            return {"type": "noop"}

        url = message["url"]
        summary = message["content"]
        cursor.execute(
            "INSERT INTO summaries (url, summary) VALUES (?, ?)",
            (url, summary)
        )
        conn.commit()
        return {"type": "db_success", "content": f"存入数据库成功: {url}"}


# -------------------------------
# 3️⃣ 实例化 Agents
# -------------------------------
crawler = CrawlerAgent()
summarizer = SummarizerAgent(llm_config={"model":"qwen-turbo"})
db_agent = DBAgent()
user_proxy = UserProxyAgent(name="user_proxy", human_input_mode="NEVER")


# -------------------------------
# 4️⃣ 自动讨论协作函数
# -------------------------------
def run_task_loop(url, max_rounds=3):
    """
    自动循环讨论:
    1️⃣ UserProxy 发起任务
    2️⃣ Crawler 抓取网页
    3️⃣ Summarizer 总结内容
    4️⃣ 若总结不够完整 → 返回 Crawler 重新抓取
    5️⃣ 最终存入数据库
    """
    task_msg = {"type": "task_request", "content": url}
    current_msg = task_msg
    rounds = 0

    while rounds < max_rounds:
        rounds += 1

        # 1. Crawler 处理
        crawl_reply = crawler.receive(current_msg, user_proxy)

        # 2. Summarizer 处理
        summary_reply = summarizer.receive(crawl_reply, crawler)

        # 3. 检查是否需要重新抓取
        if summary_reply["type"] == "re_crawl":
            print(f"[Round {rounds}] 总结内容太短，重新抓取网页...")
            current_msg = {"type": "task_request", "content": summary_reply["content"]}
            time.sleep(1)  # 模拟等待
            continue

        # 4. 存入数据库
        db_reply = db_agent.receive(summary_reply, summarizer)
        return crawl_reply, summary_reply, db_reply

    # 超过最大轮数仍不成功
    return crawl_reply, summary_reply, {"type": "db_fail", "content": "未成功存入数据库"}


# -------------------------------
# 5️⃣ 执行示例
# -------------------------------
if __name__ == "__main__":
    url = "https://www.example.com"
    crawl_reply, summary_reply, db_reply = run_task_loop(url)

    print("抓取长度:", len(crawl_reply.get("content", "")))
    print("总结:", summary_reply.get("content")[:200], "...")
    print("数据库:", db_reply.get("content"))