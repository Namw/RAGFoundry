import chromadb
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics.pairwise import cosine_similarity

client = chromadb.PersistentClient(path="laborContract_db")
collection = client.get_or_create_collection(
        name="contract_documents",
        metadata={"description": "劳动合同文档存储"}
    )
# 1️⃣ 获取文档块和 embeddings
docs = collection.get(include=['metadatas', 'documents', 'embeddings'])
# docs['documents'] -> 文本内容列表
# docs['embeddings'] -> embedding 向量列表

embeddings = np.array(docs['embeddings'])
num_chunks = len(embeddings)

# 2️⃣ 计算相邻块余弦相似度
sim_list = []
for i in range(num_chunks - 1):
    sim = cosine_similarity([embeddings[i]], [embeddings[i+1]])[0][0]
    print(sim)
    sim_list.append(sim)

# 指定中文字体（Mac 下常用）
# 3️⃣ 绘制语义相似度曲线
plt.figure(figsize=(12, 5))
plt.plot(range(1, num_chunks), sim_list, marker='o')
plt.title("Semantic Similarity Curve (Adjacent Chunks)")
plt.xlabel("Adjacent Chunk Pair Index")
plt.ylabel("Cosine Similarity")
plt.grid(True)
plt.show()