# ---- 工具函数 ----
def search_capital(country):
    """模拟搜索工具"""
    capitals = {
        "法国": "Paris",
        "日本": "Tokyo",
        "中国": "北京",
        "美国": "Washington"
    }
    return capitals.get(country, "未知")

def count_letters(word):
    """模拟计算字母数"""
    return len(word)

# ---- ReAct 模拟 ----
class ReActAgent:
    def __init__(self, question):
        self.question = question
        self.observation = None

    def reason(self):
        if self.observation is None:
            # 第一步思考要查首都
            return f"我需要先查找 '{self.question}' 的首都。"
        else:
            # 第二步思考要计算字母数
            return f"我知道首都是 '{self.observation}'，现在要计算字母数。"

    def act(self):
        if self.observation is None:
            # 调用搜索工具
            self.observation = search_capital(self.question)
        else:
            # 调用计算工具
            self.observation = count_letters(self.observation)

        return self.observation

# ---- 使用 ReActAgent ----
question = "法国"
agent = ReActAgent(question)

# 第一次推理 + 行动
print(agent.reason())
result1 = agent.act()
print("观察结果:", result1)

# 第二次推理 + 行动
print(agent.reason())
result2 = agent.act()
print("最终结果:", result2)