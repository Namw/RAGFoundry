import chromadb
from sklearn.metrics.pairwise import cosine_similarity
from langchain_huggingface import HuggingFaceEmbeddings
from BaseTool.ChromaEmbeddingWrapper import ChromaEmbeddingWrapper

"""
这是用了本地的embedding，进行rerank；
"""

# 主要作用是 测试检索分块效果
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",  # 中文高性能模型
    model_kwargs={"local_files_only": True}  # ⚡ 只用本地文件
)
client = chromadb.PersistentClient(path="laborContract_db")
collection = client.get_or_create_collection(
        name="contract_documents",
        metadata={"description": "劳动合同文档存储"},
        embedding_function=ChromaEmbeddingWrapper(embedding) # 包装后传入 Chroma
    )

# 测试查询
query_texts = ["工资支付", "解除合同条件"]
test_results = collection.query(
    query_texts=query_texts,
    n_results=15
)

def embedding_rerank(query, docs, embedding_model):
    # 计算 query 和候选文本的 embedding
    query_emb = embedding_model.embed_query(query)
    doc_embs = embedding_model.embed_documents(docs)

    # 计算余弦相似度
    sims = cosine_similarity([query_emb], doc_embs)[0]

    # 按相似度从高到低排序
    ranked = sorted(zip(docs, sims), key=lambda x: x[1], reverse=True)
    return ranked


for idx, query in enumerate(query_texts):
    docs = test_results['documents'][idx]
    metas = test_results['metadatas'][idx]

    # rerank
    ranked_docs = embedding_rerank(query, docs, embedding)

    print(f"\n问题：{query}")
    for i, (doc, score) in enumerate(ranked_docs[:3]):  # 取top3
        print(f"结果 {i + 1}: 相似度={score:.4f}")
        print("文本:", doc)
        print("元数据:", metas[i])
        print("---")
