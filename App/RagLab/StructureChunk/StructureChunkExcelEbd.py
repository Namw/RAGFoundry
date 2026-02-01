import os
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.docstore.document import Document
from App.RagLab.StructureChunk.ExcelChunker import ExcelChunker

"""
使用本地 embeddings 模型 + 新版 Chroma 接口
"""

# ======================
# 1. 初始化嵌入模型
# ======================
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",
    model_kwargs={"local_files_only": True}
)

# ======================
# 2. 读取 Excel / CSV 并分块
# ======================
file_path = "/Users/wangchunyang/PycharmProjects/ai_study_913/App/resource/MTBG产研团队组织架构-1.1-对内产品团队联系清单2025.csv"
chunker = ExcelChunker(path=file_path, chunk_size=10)
chunker.load()
chunks = chunker.chunk_by_row()

# ======================
# 3. 将每个分块转换为 LangChain Document 对象
# ======================
documents = []
for idx, chunk_df in enumerate(chunks):
    # 表头拼接
    clean_df = chunker.clean_chunk(chunk_df)
    texts = clean_df.apply(lambda row: " | ".join([f"{col}: {row[col]}" for col in clean_df.columns]), axis=1).tolist()

    # 将每行拼成一条文本
    # texts = chunk_df.astype(str).apply(lambda row: " | ".join(row), axis=1).tolist()
    for i, text in enumerate(texts):
        documents.append(
            Document(
                page_content=text,
                metadata={
                    "chunk_idx": idx,
                    "row_idx": i,
                    "source": os.path.basename(file_path)
                }
            )
        )

print(f"[INFO] 共生成 {len(documents)} 条文档记录")

# ======================
# 4. 存入 Chroma 向量数据库（LangChain 封装）
# ======================
persist_dir = "./chroma_excel_ebd_db"

# ✅ 新版写法
vectorstore = Chroma(
    collection_name="excel_chunks",
    embedding_function=embedding,  # 参数名不同
    persist_directory=persist_dir
)

# 手动添加 Document
vectorstore.add_documents(documents)
print(f"[INFO] 数据已写入并持久化到 {persist_dir}")