from openai import OpenAI
import chromadb

# ========== Step 1. 初始化 API Client ==========
from config import config

client = OpenAI(
    api_key=config.dashscope_api_key,
    base_url=config.dashscope_base_url
)

# ========== Step 2. 初始化 Chroma ==========
chroma_client = chromadb.Client()
collection = chroma_client.create_collection("test_collection")

# ========== Step 3. 生成向量并存储 ==========
text = "人工智能正在改变世界"

response = client.embeddings.create(
    model="text-embedding-v4",  # 百炼向量模型
    input=text,
    dimensions=1024             # 可选：指定维度
)

vector = response.data[0].embedding

# 存储到 Chroma
collection.add(
    embeddings=[vector],
    documents=[text],
    ids=["doc1"]
)

print("✅ 已存储到 Chroma:", text)

# ========== Step 4. 查询 ==========
query_text = "AI 正在影响我们的生活"
query_response = client.embeddings.create(
    model="text-embedding-v4",
    input=query_text,
    dimensions=1024
)
query_vector = query_response.data[0].embedding

results = collection.query(
    query_embeddings=[query_vector],
    n_results=3
)

print("🔎 查询结果：")
print(results)