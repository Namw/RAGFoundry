import chromadb
from langchain.schema import HumanMessage
from langchain_huggingface import HuggingFaceEmbeddings

from BaseTool.ChatDashScope import ChatDashScope
from BaseTool.ChromaEmbeddingWrapper import ChromaEmbeddingWrapper

"""
这是用了 LLM 进行rerank；
然后 chroma的使用更原生，没用langchain封装的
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

def rerank_with_llm(llm, query: str, docs: list[str], top_k: int = 3):
    """
    用 LLM 对初步召回结果进行语义重排（rerank）
    """
    # 构造一个 LLM 提示
    content = f"""你是一个专业的文档匹配助手。
请根据下面的查询语句，从候选文档中选出最相关的前 {top_k} 个。

查询：
{query}

候选文档：
{chr(10).join([f"[{i+1}] {d}" for i, d in enumerate(docs)])}

请按如下 JSON 格式返回最相关文档的索引号（从 1 开始）和简短理由：
{{"best_indices": [1, 2, 3], "reason": "说明你为什么这么选"}}
"""

    message = [HumanMessage(content=content)]
    response = llm.chat(message)

    import re, json
    # 提取 JSON 结果
    match = re.search(r"\{.*\}", response, re.S)
    if match:
        try:
            data = json.loads(match.group())
            indices = data.get("best_indices", [])
            # 返回选中的文档
            return [docs[i-1] for i in indices if 1 <= i <= len(docs)]
        except Exception as e:
            print("解析错误:", e)
    return docs[:top_k]


# 初始化 LLM
from config import config

llm = ChatDashScope(
    api_key=config.dashscope_api_key,
    model="qwen-turbo",
    base_url=config.dashscope_base_url
)

# 测试查询
query_texts = ["工资支付", "解除合同条件"]
for query in query_texts:
    test_results = collection.query(query_texts=[query], n_results=5)

    docs = test_results["documents"][0]
    print(f"\n=== 原始检索结果：{query} ===")
    for i, d in enumerate(docs):
        print(f"{i+1}. {d[:80]}...")

    # rerank
    reranked_docs = rerank_with_llm(llm, query, docs, top_k=3)
    print(f"\n--- Rerank 结果：{query} ---")
    for i, d in enumerate(reranked_docs):
        print(f"{i+1}. {d[:80]}...")
