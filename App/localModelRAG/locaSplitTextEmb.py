import ollama
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 加载文本
with open("/Users/wangchunyang/PycharmProjects/ai_study_913/study_code/resource/un_declaration.txt", "r", encoding="utf-8") as f:
    text = f.read()

# 文本切分
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20,
    separators=["\n\n", "\n", "。", "！", "？", "，", " "]  # 可自定义优先级
)
chunks = text_splitter.split_text(text)
print(f"✅ 文档总长度 {len(text)} 字符，切分为 {len(chunks)} 段")

# 3. 初始化 Chroma 持久化存储
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="un_declaration")

# 4. 向量化并存储
for idx, chunk in enumerate(chunks):
    res = ollama.embeddings(
        model="quentinz/bge-small-zh-v1.5",  # 本地 embedding 模型
        prompt=chunk
    )
    vector = res["embedding"]

    collection.add(
        ids=[f"doc_{idx}"],
        documents=[chunk],
        embeddings=[vector]
    )

print("✅ 所有文本已向量化并写入 Chroma")

# 5. 示例查询
query = "什么是人权？"
qres = ollama.embeddings(
    model="quentinz/bge-small-zh-v1.5",
    prompt=query
)
query_vector = qres["embedding"]

results = collection.query(
    query_embeddings=[query_vector],
    n_results=3
)

print("\n🔎 检索结果：")
for doc, score in zip(results["documents"][0], results["distances"][0]):
    print(f"Score={score:.4f}, 文本片段={doc[:50]}...")