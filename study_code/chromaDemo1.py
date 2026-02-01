import chromadb

# 1. 连接到已存在的持久化数据库目录
# 注意：这里用的是 PersistentClient，并且不需要指定 collection_name
client = chromadb.PersistentClient(path="./chroma_db")

# 2. 列出这个数据库中的所有集合
collections = client.list_collections()
print("该目录下所有集合的名称:")
for collection in collections:
    print(f" - {collection.name}")
