import re
import ast
from langchain_core.messages import HumanMessage
from typing import List
import chromadb
from langchain_huggingface import HuggingFaceEmbeddings

from BaseTool.ChatDashScope import ChatDashScope # ✅ 你的 LLM 封装类
from BaseTool.ChromaEmbeddingWrapper import ChromaEmbeddingWrapper

"""
用的LLM去计算
Recall@k（召回率），Precision@k（准确率）；
但是对于Recall@k（召回率）的分母，llm只能通过我给的分块内容进行自动计算，没法去统计我整个数据库的问题相关总块数
"""

# ===========================
# ⚙️ 初始化 LLM 模型
# ===========================
from config import config

llm = ChatDashScope(
    model="qwen-plus",
    base_url=config.dashscope_base_url,
    api_key=config.dashscope_api_key
)

# ===========================
# ⚙️ 初始化向量检索
# ===========================
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",
    model_kwargs={"local_files_only": True}
)
client = chromadb.PersistentClient(path="laborContract_db")
collection = client.get_or_create_collection(
    name="contract_documents",
    metadata={"description": "劳动合同文档存储"},
    embedding_function=ChromaEmbeddingWrapper(embedding)
)

# ===========================
# 🧠 让 LLM 判断哪些文档相关
# ===========================
def llm_judge_relevance(query: str, docs: List[str]) -> List[int]:
    """
    让 LLM 判断哪些文档与 query 语义相关，返回索引列表
    """
    joined_docs = "\n".join([f"[{i}] {doc}" for i, doc in enumerate(docs)])
    prompt = f"""
你是一名法律领域的智能评估专家，请判断以下文档与用户问题的相关性。

用户问题：{query}

文档内容如下（索引在 [] 中）：
{joined_docs}

请返回最相关的文档索引，例如：[0, 2]，只输出索引列表。
如果没有相关文档，请输出 []。
"""

    response = llm.chat([HumanMessage(content=prompt)])

    # 提取索引列表
    match = re.search(r"\[(.*?)\]", response)
    if not match:
        return []
    try:
        result = ast.literal_eval(f"[{match.group(1)}]")
        return [int(i) for i in result if isinstance(i, int)]
    except Exception:
        return []


# ===========================
# 📊 计算 Precision / Recall
# ===========================
def calc_precision_recall(llm_relevant, retrieved_ids, top_k):
    retrieved_topk = retrieved_ids[:top_k]
    hits = set(retrieved_topk) & set(llm_relevant)
    precision = len(hits) / len(retrieved_topk) if retrieved_topk else 0
    recall = len(hits) / len(llm_relevant) if llm_relevant else 0
    return precision, recall


# ===========================
# 🚀 主流程
# ===========================
query_texts = ["工资支付", "解除合同条件"]
top_k = 5  # 你希望测试的 k 值

for query in query_texts:
    print(f"\n=== 🔍 查询: {query} ===")

    result = collection.query(query_texts=[query], n_results=15)
    retrieved_docs = result['documents'][0]  # 第一组结果
    retrieved_ids = list(range(len(retrieved_docs)))  # 假设按顺序编号

    # 让 LLM 判断哪些文档相关
    llm_relevant = llm_judge_relevance(query, retrieved_docs)

    # 计算 Precision / Recall
    precision, recall = calc_precision_recall(llm_relevant, retrieved_ids, top_k)

    print(f"LLM 判断的相关文档: {llm_relevant}")
    print(f"Precision@{top_k} = {precision:.2f}")
    print(f"Recall@{top_k} = {recall:.2f}")

    # 打印前几个文档，方便人工对照
    for i, doc in enumerate(retrieved_docs[:top_k]):
        print(f"TOP{i+1}: {doc[:120]}...")