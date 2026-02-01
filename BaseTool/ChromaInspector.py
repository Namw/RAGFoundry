from langchain_chroma import Chroma
import numpy as np

class ChromaInspector:
    def __init__(self, collection_name, embedding_function=None, persist_directory=None):
        """
        collection_name: Chroma 的 collection 名称
        embedding_function: 可选，如果需要相似度查询
        persist_directory: 可选，如果 Chroma 数据持久化
        """
        self.vectordb = Chroma(
            collection_name=collection_name,
            embedding_function=embedding_function,
            persist_directory=persist_directory
        )
        self.collection = self.vectordb._collection  # 直接拿底层 collection

    def show_documents(self, limit=10):
        """显示前 N 条文档"""
        data = self.collection.get(
            include=["documents", "metadatas", "embeddings"],
            limit=limit
        )
        for i, doc in enumerate(data["documents"]):
            meta = data["metadatas"][i]
            emb = data["embeddings"][i]
            print(f"--- Document {i+1} ---")
            print("Text:", doc)
            print("Metadata:", meta)
            print("Embedding length:", len(emb))
            print()

    def search_by_keyword(self, keyword, limit=5):
        """通过关键字过滤文档"""
        data = self.collection.get(
            include=["documents", "metadatas", "embeddings"]
        )
        found = 0
        for i, doc in enumerate(data["documents"]):
            if keyword.lower() in doc.lower():
                meta = data["metadatas"][i]
                emb = data["embeddings"][i]
                print(f"--- Document {i+1} ---")
                print("Text:", doc)
                print("Metadata:", meta)
                print("Embedding length:", len(emb))
                print()
                found += 1
                if found >= limit:
                    break
        if found == 0:
            print(f"No documents found with keyword '{keyword}'")

    def find_most_similar(self, query_embedding, top_k=5):
        """根据 query_embedding 找到最相似的文档"""
        # 获取所有向量
        data = self.collection.get(include=["documents", "metadatas", "embeddings"])
        embeddings = np.array(data["embeddings"])
        docs = data["documents"]
        metadatas = data["metadatas"]

        # 计算余弦相似度
        query_norm = query_embedding / np.linalg.norm(query_embedding)
        emb_norm = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        sims = emb_norm @ query_norm

        top_idx = sims.argsort()[::-1][:top_k]
        for rank, idx in enumerate(top_idx):
            print(f"--- Rank {rank+1}, Similarity: {sims[idx]:.4f} ---")
            print("Text:", docs[idx])
            print("Metadata:", metadatas[idx])
            print()

if __name__ == "__main__":
    # 测试
    # inspector = ChromaInspector(collection_name="un_declaration", persist_directory="../chroma_db")
    # res = inspector.vectordb.get(limit=2) # 查询前2条 所有内容
    # print(res)
    # print("前5条文档:")
    # inspector.show_documents(limit=5)
    #
    # print("\n关键词搜索 '住宅和通信':")
    # inspector.search_by_keyword("住宅和通信", limit=3)

    # 关于只有 persist_directory 没有 collection_name 要如何使用这份数据
    """"""

    # 关于第二个参数
    """
    from study_code.BaseTool.DashScopeEmbeddings import DashScopeEmbeddings
    embeddings = DashScopeEmbeddings(
        api_key="xxxx",
        model="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    )
    inspector = ChromaInspector(
        collection_name="faq",
        embedding_function=embeddings
    )
    """
    # 第三个参数
    """
    inspector = ChromaInspector(
        collection_name="faq",
        embedding_function=embeddings,
        persist_directory="./chroma_db"
    )
    """
    pass