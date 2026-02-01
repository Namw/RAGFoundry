import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter
from unstructured.partition.pdf import partition_pdf
from BaseTool.DashScopeEmbeddings import DashScopeEmbeddings
from langchain_chroma import Chroma
from langchain.chains import RetrievalQA

"""
这是一个用线上 embedding的一个分块，检索demo
"""

from config import config

embeddings = DashScopeEmbeddings(
    api_key=config.dashscope_api_key,
    model="text-embedding-v4",
    base_url=config.dashscope_base_url
)

# ----------------------
# 2. 加载文本
# ----------------------
# with open("/Users/wangchunyang/Downloads/ai/ai分块的文档/劳动合同-深圳市明源云空间电子商务有限公司.pdf", "r", encoding="utf-8") as f:
#     text = f.read()
# text = "本公司为所有正式员工提供全面的医疗保障计划，其中包括门诊、住院和牙科保险。此外，员工还可享受每年15天的带薪年假，以及最多5天的带薪病假。公司每年末会根据业绩发放绩效奖金，并为优秀员工提供海外培训机会。"
# text = "本项目预算不得超过100万元人民币，否则必须重新上报董事会审批。"
elements = partition_pdf("/Users/wangchunyang/Downloads/ai/ai分块的文档/劳动合同-深圳市明源云空间电子商务有限公司.pdf", strategy="hi_res")
# 2. 过滤掉无文字元素，只取正文
text = [e.text for e in elements if e.text and e.category in ("NarrativeText", "ListItem", "Title")]
text = "\n".join(text)
# ----------------------
# 3. 文本切分
# ----------------------
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,   # 每段 300 字
    chunk_overlap=0  # 相邻段落重叠 50 字
)
texts = text_splitter.split_text(text)
# # 添加文本向量到数据库
print("=== 分块结果 ===")
for i, chunk in enumerate(texts):
    print(f"Chunk {i+1}: {chunk}\n")
vectordb = Chroma(collection_name="un_declaration", embedding_function=embeddings, persist_directory="./fixed_length_db")
vectordb.delete_collection()
vectordb = Chroma(collection_name="un_declaration", embedding_function=embeddings, persist_directory="./fixed_length_db")
vectordb.add_texts(texts)

# 获取所有数据
vectordb = Chroma(collection_name="un_declaration", embedding_function=embeddings, persist_directory="./fixed_length_db")
all_data = vectordb.get()
# 创建DataFrame
df = pd.DataFrame({
    'document': all_data['documents']
})
# 显示前10行
print("前10行数据：")
print(df.head(10))

# ====== Step 4: 测试查询 ======
query = "在什么情况下需要上报董事会"
docs = vectordb.similarity_search(query, k=2)

print("=== 检索结果 ===")
for i, doc in enumerate(docs):
    print(f"Result {i+1}: {doc.page_content}\n")