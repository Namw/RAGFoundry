import chromadb
from openai import OpenAI

# 初始化 OpenAI
from config import config

client = OpenAI(
    api_key=config.dashscope_api_key,
    base_url=config.dashscope_base_url
)

# 初始化 Chroma
chroma_client = chromadb.PersistentClient(path="./chroma_faq")
collection = chroma_client.get_or_create_collection(name="faq")

faq_data = [
    {"q": "你们的客服工作时间是几点？", "a": "客服时间是周一到周五，早上9点到晚上6点。"},
    {"q": "如何重置密码？", "a": "点击登录页面的‘忘记密码’，输入邮箱即可重置。"},
    {"q": "支持哪些支付方式？", "a": "我们支持支付宝、微信支付和信用卡支付。"},
]

def get_embedding(text):
    return client.embeddings.create(
        model="text-embedding-v4",  # 百炼向量模型
        input=text,
        dimensions=1024  # 可选：指定维度
    ).data[0].embedding

for idx, item in enumerate(faq_data):
    embedding = get_embedding(item["q"])
    collection.add(
        ids=[str(idx)],
        embeddings=[embedding],
        documents=[item["q"]],
        metadatas=[{"answer": item["a"]}]
    )

def search_faq(query):
    embedding = get_embedding(query)
    results = collection.query(
        query_embeddings=[embedding],
        n_results=1
    )
    if results["ids"]:
        return results["metadatas"][0][0]["answer"]
    return "抱歉，没有找到相关答案。"

# 测试
print(search_faq("请问你们什么时候有人值班？"))
print(search_faq("怎么修改我的登录密码？"))