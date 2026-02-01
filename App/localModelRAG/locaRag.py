import ollama
import chromadb

# 5. 示例查询
query = "什么是人权？"
qres = ollama.embeddings(
    model="quentinz/bge-small-zh-v1.5",
    prompt=query
)
query_vector = qres["embedding"]

# 3. 初始化 Chroma 持久化存储
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="un_declaration")
results = collection.query(
    query_embeddings=[query_vector],
    n_results=10
)
print(f"\n 通过Embedding查询到了，chroma库的内容，条数：{len(results)}")

# Reranker
docs = results["documents"][0]
results = []
for doc in docs:
    res = ollama.embeddings(
        model="qllama/bge-reranker-v2-m3",
        prompt=f"query: {query}\ndocument: {doc}"
    )
    score = res["embedding"][0]  # 这里模型输出的是相关性分数
    results.append((doc, score))

# 只取前 5 条（精排后的 top-k）
results = sorted(results, key=lambda x: x[1])[:5]
print(f"\n 通过Reranker 精排后：{len(results)}条")

# Mistral-7B
# 1. 将精排前 5 条文档拼接成上下文
context = "\n".join([doc for doc, score in results])

# 2. 构建 prompt
query_prompt = f"""
请根据以下文档内容回答问题：

文档内容：
{context}

问题：{query}

请简明扼要回答：
"""

print(f"\n 发送给Mistral-7B生成答案，发送内容是：\n {query_prompt}")
# 3. 调用 Mistral-7B 生成答案
res = ollama.chat(
    model="mistral",  # 本地 Mistral 模型名称
    messages=[
        {"role": "system", "content": "你是一个知识问答助手，回答要简明准确。"},
        {"role": "user", "content": query_prompt}
    ]
)

# 4. 输出模型回答
print("✅ 模型回答：")
print(res['message']['content'])
