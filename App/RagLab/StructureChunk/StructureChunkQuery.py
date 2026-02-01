# 文件名：StructureChunkQuery.py
import torch
from langchain_chroma import Chroma
from langchain_core.messages import HumanMessage
from langchain_huggingface import HuggingFaceEmbeddings
from FlagEmbedding import FlagReranker
from BaseTool.ChatDashScope import ChatDashScope

# 屏蔽关于 LangChain 内部的 HuggingFaceEmbeddings 在用旧接口导致 BAAI/bge-large-zh-v1.5 触发了优化代码的建议警告
import warnings
warnings.filterwarnings("ignore", message=".*XLMRobertaTokenizerFast.*")

# ===== 1. 初始化 embedding 模型（用于召回） =====
embedder = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",
    model_kwargs={"local_files_only": True}
)

# ===== 2. 重新加载 Chroma 向量数据库 =====
# persist_dir = "./chroma_excel_ebd_db"
persist_dir = "./chroma_excel_ebd_db2"
vectorstore = Chroma(
    collection_name="excel_chunks",
    persist_directory=persist_dir,
    embedding_function=embedder
)

# ===== 3. 初始化 Reranker 模型（用于精排） =====
reranker = FlagReranker("/Users/wangchunyang/.cache/huggingface/hub/BAAI-bge-reranker-large")

# ===== 4. 查询文本 =====
query = "吴鑫在哪些部门？"
# query = "之前有个需求是责任划分，我需要知道这个sm负责哪些产品"

# ===== 5. 初步召回（retriever） =====
results = vectorstore.similarity_search(query, k=10)  # 先召回 top10

# ===== 6. Rerank 阶段 =====
# 组装 query-doc 对
pairs = [(query, doc.page_content) for doc in results]

# 执行 reranker 评分
scores = reranker.compute_score(pairs)

# 组合结果并按分数排序
reranked = sorted(
    zip(results, scores),
    key=lambda x: x[1],
    reverse=True
)

# 减少rerank的条数
threshold = 0.5
max_results = 5
reranked_final = [(doc, score) for doc, score in reranked if score >= threshold][:max_results]

# ===== 7. 输出结果 =====
print(f"[INFO] 查询：{query}")
for i, (doc, score) in enumerate(reranked_final):
    print(f"\n--- rerank 后结果 {i+1} ---")
    print(f"得分：{score:.4f}")
    print(f"内容：{doc.page_content}")
    print(f"元数据：{doc.metadata}")

# ===== 8. 生成 LLM 输入 =====
# context_text 中包含每条文档的 source + sheet_name
context_text = "\n\n".join([
    f"{i+1}. {doc.page_content}\n来源文件: {doc.metadata.get('source','未知')}\n来源 sheet: {doc.metadata.get('sheet_name','未知')}"
    for i, (doc, _) in enumerate(reranked_final)
])

prompt = f"""
你是一个文档问答助手。
用户问题：
{query}

相关文档：
{context_text}

请根据文档内容，给出最相关的回答，并在答案末尾注明该信息来源的文件和 sheet 名。
例如：
答案内容……
来源文件: MTBG产研团队组织架构-1.1-对内产品团队联系清单2025.csv
来源 sheet: 流程管理组
"""
messages = [HumanMessage(content=prompt)]

# 2️⃣ 调用 LLM
from config import config

llm = ChatDashScope(
    api_key=config.dashscope_api_key,
    model="qwen-turbo",
    base_url=config.dashscope_base_url
)
answer = llm.chat(messages)

print("[INFO] LLM 综合回答：")
print(answer)