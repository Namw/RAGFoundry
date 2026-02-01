from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

# 1️⃣ 初始化 embedding 模型（保持和落库时一致）
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",
    model_kwargs={"local_files_only": True}  # 只用本地文件
)

# 2️⃣ 创建 vectorstore 对象（指向你持久化的目录）
persist_dir = "./laborContract_ebd_db"
vectorstore = Chroma(
    persist_directory=persist_dir,
    embedding_function=embedding  # 注意新版使用 embedding_function
)

# 获取 vectorstore 中所有分块内容、metadata、ID
# data = vectorstore.get()
# documents = data['documents']   # 文本内容列表
# metadatas = data['metadatas']  # metadata 列表
# ids = data['ids']               # segment id 列表
# # 打印前 5 条分块
# for i in range(min(5, len(documents))):
#     print(f"Chunk ID: {ids[i]}")
#     print(f"Metadata: {metadatas[i]}")
#     print(f"Content:\n{documents[i][:500]}")  # 截取前 500 字符查看
#     print("-" * 50)

# ============ 8. 查看前 3 条 chunk ============
docs = vectorstore.similarity_search("劳动合同解除", k=3)
for d in docs:
    print(d.metadata["chunk_id"], d.page_content[:150], "...")