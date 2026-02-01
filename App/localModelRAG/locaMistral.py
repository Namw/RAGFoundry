import ollama

# 问题
query = "什么是人权？"

# 可以加 system 指令，让模型更专注
messages = [
    {"role": "system", "content": "你是一个知识问答助手，回答要简明准确。"},
    {"role": "user", "content": query}
]

# 调用 Mistral-7B
chunks = ollama.chat(
    model="mistral",  # 你本地 Ollama 上的 Mistral 模型名称
    messages=messages,
    stream=True
)

print("✅ 模型回答（流式输出）：")
for chunk in chunks:
    # chunk 是字典，文本内容在 'content' 字段
    # print(chunk)
    if chunk.message.content != "":
        print(chunk.message.content, end="", flush=True)

print("\n✅ 输出结束")
