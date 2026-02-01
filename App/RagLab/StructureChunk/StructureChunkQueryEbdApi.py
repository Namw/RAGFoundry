# 文件名：StructureChunkQuery.py
from langchain_chroma import Chroma
from BaseTool.DashScopeEmbeddings import DashScopeEmbeddings

# ===== 1. 初始化 embedding 模型 =====
from config import config

embeddings = DashScopeEmbeddings(
    api_key=config.dashscope_api_key,
    model="text-embedding-v4",
    base_url=config.dashscope_base_url
)

# ===== 2. 重新加载持久化的 Chroma 数据库 =====
persist_dir = "./chroma_excel_ebd_api_db"
vectorstore = Chroma(
    collection_name="excel_chunks",  # ✅ 指定你自己的集合
    persist_directory=persist_dir,
    embedding_function=embeddings
)

# ===== 3. 测试查询文本 =====
# query = "谭冰，负责哪些岗位"
query = "谭冰具有哪些身份？"
# query = "麦健锋具有哪些身份？"
results = vectorstore.similarity_search(query, k=8)  # top 5 相似结果

# ===== 4. 输出结果 =====
print(f"[INFO] 查询：{query}")
for i, doc in enumerate(results):
    print(f"\n--- 相似结果 {i+1} ---")
    print(f"内容：{doc.page_content}")
    print(f"元数据：{doc.metadata}")