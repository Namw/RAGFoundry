from langchain_text_splitters import RecursiveCharacterTextSplitter

from BaseTool.ChatDashScope import ChatDashScope
from BaseTool.DashScopeEmbeddings import DashScopeEmbeddings
from langchain_chroma import Chroma
from langchain.chains import RetrievalQA

from config import config

embeddings = DashScopeEmbeddings(
    api_key=config.dashscope_api_key,
    model="text-embedding-v4",
    base_url=config.dashscope_base_url
)

vectordb = Chroma(collection_name="un_declaration", embedding_function=embeddings, persist_directory="./chroma_db")

# ----------------------
# 2. 加载文本
# ----------------------
with open("/study_code/resource/un_declaration.txt", "r", encoding="utf-8") as f:
    text = f.read()

# ----------------------
# 3. 文本切分
# ----------------------
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,   # 每段 300 字
    chunk_overlap=50  # 相邻段落重叠 50 字
)
texts = text_splitter.split_text(text)
# 添加文本向量到数据库
vectordb.add_texts(texts)

llm = ChatDashScope(
    api_key=config.dashscope_api_key,
    model="qwen-turbo",
    base_url=config.dashscope_base_url
)

# 构建 RetrievalQA
qa = RetrievalQA.from_chain_type(llm=llm, retriever=vectordb.as_retriever())

# 查询
query = "联合国宣言的核心原则是什么？"
result = qa.invoke(query)
print(result["result"])   # RetrievalQA 默认返回字典，里面有 "result"