from typing import Any, List, Optional
from pydantic import PrivateAttr
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from openai import OpenAI
import anyio


class ChatDashScope(BaseChatModel):
    """阿里云 DashScope Chat 模型封装，兼容 LangChain ChatModel"""

    model: str
    base_url: str
    api_key: str
    _client: Any = PrivateAttr(default=None)  # ✅ 给默认值 None 很重要，因为 Pydantic 初始化阶段 _client 还没被赋值。

    # 在 Pydantic v1 是用 __post_init__（dataclass 风格）初始化的，但在 v2 里推荐直接在 __init__ 里赋值。
    def __init__(self, **data):
        super().__init__(**data)  # 调用父类 pydantic 的初始化， 确保 Pydantic 的字段验证和初始化逻辑生效。
        self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    # 每次需要发请求前，会调用它来把消息“翻译”成 API 可理解的格式
    def _convert_message(self, message: BaseMessage) -> dict:
        if isinstance(message, HumanMessage):
            return {"role": "user", "content": message.content}
        elif isinstance(message, AIMessage):
            return {"role": "assistant", "content": message.content}
        else:
            return {"role": "system", "content": message.content}

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """
            这是核心逻辑，LangChain 在调用 LLM（llm.invoke() 或 llm.batch()）时，最终都会走到 _generate。
        	1.	把消息转成 API 格式
            2.	请求 DashScope API
            3.	把结果封装成 LangChain 规范的 ChatResult 返回
        """
        # 转换消息
        formatted_messages = [self._convert_message(m) for m in messages]

        # 调用 DashScope
        response = self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            **kwargs,
        )

        content = response.choices[0].message.content
        gen = ChatGeneration(message=AIMessage(content=content))

        return ChatResult(generations=[gen])

    @property
    def _llm_type(self) -> str:
        # LangChain 在日志、调试或序列化时会用到
        return "dashscope-chat"

    @property
    def client(self):
        return self._client

    def chat(self, messages: list[BaseMessage]) -> str:
        """
        简单封装 _generate，使外部调用直接返回文本。
        """
        result = self._generate(messages)
        return result.generations[0].message.content


    async def async_chat(self, messages: List[BaseMessage]) -> str:
        """
        异步调用 LLM，返回文本。
        内部使用 anyio.to_thread.run_sync 包装同步调用，
        适合底层 SDK 不支持原生 async。
        """
        # 可以加日志
        print(f"[ASYNC] 发送 LLM 请求，消息长度：{len(messages)}")
        result = await anyio.to_thread.run_sync(self._generate, messages)
        print(f"[ASYNC] 请求返回，文本长度：{len(result.generations[0].message.content)}")
        return result.generations[0].message.content


if __name__ == '__main__':
    from config import config

    llm = ChatDashScope(
        api_key=config.dashscope_api_key,
        model="qwen-turbo",
        base_url=config.dashscope_base_url
    )