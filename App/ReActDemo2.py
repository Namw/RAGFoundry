import json

from langchain_core.messages import HumanMessage, SystemMessage

from BaseTool.ChatDashScope import ChatDashScope


# ---- 工具函数 ----
def search_capital(country):
    print("search_capital")
    capitals = {
        "法国": "Paris",
        "日本": "Tokyo",
        "中国": "北京",
        "美国": "Washington"
    }
    return capitals.get(country, "未知")


def count_letters(word):
    print("count_letters")
    return len(word)

TOOLS = {
    "search_capital": search_capital,
    "count_letters": count_letters
}

# ---- ReAct Agent ----
class ReActAgent:
    def __init__(self, llm, question):
        self.llm = llm
        self.question = question
        self.observation = None
        self.log = []  # 用来记录整个 Reason-Act-Observation 流程

    def build_prompt(self):
        system_prompt = """
你是一个 ReAct Agent，具备调用工具的能力。你必须遵循以下规则：

1. 可用工具：
   - search_capital(country: str) -> 返回给定国家的首都（请使用中文国家名）
   - count_letters(word: str) -> 返回单词的字母数量

2. 输出格式（严格 JSON）：
{
  "reason": "<你的思考过程>",
  "action": {
    "name": "<工具名 或 null>",
    "args": ["参数1", "参数2", ...]
  }
}

3. 决策规则：
   - 如果问题需要调用工具才能回答，就调用工具。
   - 如果问题不需要调用工具，或者你已经得到最终答案，请输出：
{
  "reason": "<最终答案>",
  "action": {
    "name": null,
    "args": []
  }
}
"""
        human_prompt = f"问题: {self.question}\n上一步观察结果: {self.observation}"
        messages = [SystemMessage(content=system_prompt), HumanMessage(content=human_prompt)]
        # ---- 打印 prompt ----
        # print("\n==================== LLM Prompt ====================")
        # for m in messages:
        #     role = "System" if isinstance(m, SystemMessage) else "Human"
        #     print(f"[{role}] {m.content}")
        # print("====================================================\n")
        return messages

    def step(self):
        # 调用模型
        messages = self.build_prompt()
        output = self.llm.chat(messages)
        if not output:
            return None, True

        # 解析 JSON
        try:
            parsed = json.loads(output)
        except json.JSONDecodeError:
            print("❌ 模型输出不是合法 JSON:", output)
            return None, True  # 强制结束

        reason = parsed.get("reason", "")
        action = parsed.get("action", {})
        action_name = action.get("name")
        args = action.get("args", [])

        # 判断是否结束
        if action_name is None:
            print("✅ 最终答案:", reason)
            return reason, True

        print(f"\n🤔 Reason: {reason}")
        print(f"👉 Action: {action_name}({args})")

        # 执行工具
        if action_name and action_name in TOOLS:
            result = TOOLS[action_name](*args)
            print(f"🔍 Observation: {result}")
            self.observation = str(result)
            return result, False
        else:
            print("⚠️ 未知的 action，直接返回 reason")
            return reason, True

    def run(self, max_steps=5):
        for _ in range(max_steps):
            result, done = self.step()
            if done:
                break

# ---- 使用 Qwen-turbo ----
from config import config

client = ChatDashScope(
    api_key=config.dashscope_api_key,
    model="qwen-turbo",
    base_url=config.dashscope_base_url
)
ReActAgent(client, "法国的首都名字有多少个字母？").run()
ReActAgent(client, "你是谁？").run()