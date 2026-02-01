import chromadb

# 创建客户端（本地存储）
client = chromadb.Client()

# 新建一个 collection
collection = client.create_collection(name="my_collection")

# 插入数据
collection.add(
    documents=["人工智能正在改变世界", "比特币是一种去中心化的数字货币"],
    ids=["1", "2"]
)

# 相似度查询
results = collection.query(
    query_texts=["什么是比特币？"],
    n_results=1
)
print(results)