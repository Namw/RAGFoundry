from langchain.chains import ConversationalRetrievalChain
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_chroma import Chroma
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain.prompts import ChatPromptTemplate

from BaseTool.ChatDashScope import ChatDashScope
from BaseTool.DashScopeEmbeddings import DashScopeEmbeddings
from BaseTool.DashScopeReranker import DashScopeReranker

from config import config

embeddings = DashScopeEmbeddings(
    api_key=config.dashscope_api_key,
    model="text-embedding-v4",
    base_url=config.dashscope_base_url
)
vectordb = Chroma(collection_name="un_declaration", embedding_function=embeddings, persist_directory="./chroma_db")

llm = ChatDashScope(
    api_key=config.dashscope_api_key,
    model="qwen-turbo",
    base_url=config.dashscope_base_url
)

# 聊天记录存储
chat_history = ChatMessageHistory()

# 2. 让 retriever 具备对话理解能力
# 主要任务是 改写用户问题，把“模糊、带上下文依赖的对话问题”变成一个 更明确的查询，然后去 Chroma 向量库里找最相关的文档片段。 → 让 检索更精确。
retriever = vectordb.as_retriever()
history_aware_retriever = create_history_aware_retriever(
    llm,
    retriever,
    ChatPromptTemplate.from_messages([
        ("system", "你是一个基于文档的问答助手。"),
        ("human", "{input}"),
        ("placeholder", "{chat_history}")
    ])
)

# 再 rerank
reranker = DashScopeReranker(api_key=config.dashscope_api_key, model="gte-rerank")

# 3. 构建文档问答链
# 主要任务是 生成最终答案，把 retriever 找到的文档（context）和用户问题结合，让 LLM 根据文档信息作答，避免胡编乱造。 → 让 回答更精确。
qa_prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个基于文档的问答助手。请根据提供的上下文回答问题。"),
    ("system", "上下文：{context}"),  # 必须包含 context
    ("human", "{input}"),
    ("placeholder", "{chat_history}")
])

doc_chain = create_stuff_documents_chain(llm, qa_prompt)

# 4. 构建最终链条
conv_chain = create_retrieval_chain(history_aware_retriever, doc_chain)

# 5. 调用
query1 = "联合国宣言的核心原则是什么？"
res1 = conv_chain.invoke({"input": query1, "chat_history": chat_history.messages})
print(res1["answer"])
# 手动记录
chat_history.add_user_message(query1)
chat_history.add_ai_message(res1["answer"])
print("================================================================")

query2 = "其中提到的人权内容有哪些？"
res2 = conv_chain.invoke({"input": query2, "chat_history": chat_history.messages})
print(res2["answer"])