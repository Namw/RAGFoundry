from autogen import UserProxyAgent, AssistantAgent, Agent
import traceback
from config import config

# -------------------------------
# 1️⃣ 自定义代码执行 Agent
# -------------------------------
class CodeExecutionAgent(Agent):
    def __init__(self, name="executor"):
        super().__init__(name=name)

    def receive(self, message, sender, request_reply=True, silent=False):
        """
        接收 Python 代码，并让 UserProxy 自动执行
        """
        # 提取代码块
        if "```python" in message:
            code = message.split("```python")[1].split("```")[0].strip()
        else:
            code = message

        try:
            # 用内置字典执行代码，捕获返回值
            local_env = {}
            exec(code, {}, local_env)
            # 尝试获取 first_10_primes
            result = local_env.get("first_10_primes", "没有返回值")
        except Exception:
            result = traceback.format_exc()

        return f"代码执行结果：{result}"

# -------------------------------
# 2️⃣ AssistantAgent（生成代码）
# -------------------------------
assistant = AssistantAgent(
    name="assistant",
    llm_config={
        "model": "qwen-turbo",
        "api_key": config.dashscope_api_key,
        "base_url": config.dashscope_base_url
    }
)

# -------------------------------
# 3️⃣ UserProxyAgent（发起任务 + 执行代码）
# -------------------------------
user_proxy = UserProxyAgent(
    name="user_proxy",
    human_input_mode="NEVER",
    code_execution_config={"use_docker": True}  # 自动在 Docker 执行
)

# -------------------------------
# 4️⃣ 实例化 CodeExecutionAgent
# -------------------------------
executor = CodeExecutionAgent()

# -------------------------------
# 5️⃣ 发起多 Agent 协作
# -------------------------------
# UserProxy -> Assistant (生成代码)
assistant_reply = user_proxy.initiate_chat(
    assistant,
    message="写一个 Python 函数，计算前 10 个质数并打印",
    silent=True
)

# ChatResult -> 提取生成文本（兼容最新版本）
if hasattr(assistant_reply, "generations") and assistant_reply.generations:
    code_text = assistant_reply.generations[0].text
else:
    code_text = str(assistant_reply)

# Assistant -> Executor 执行代码
execution_reply = executor.receive(code_text, assistant)
print(execution_reply)