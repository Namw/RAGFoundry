import fitz  # PyMuPDF
import re
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
import chromadb

import os

from BaseTool.ChromaEmbeddingWrapper import ChromaEmbeddingWrapper

# 如果您的 VPN 需要配置 HTTP 代理
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"

def clean_metadata_value(value):
    """清理 metadata 值，确保不是 None"""
    if value is None:
        return "未知"
    return str(value)  # 确保所有值都是字符串

file_path = "/Users/wangchunyang/Downloads/ai/ai分块的文档/劳动合同-深圳市明源云空间电子商务有限公司.pdf"
doc = fitz.open(file_path)

all_chunks = []

# 匹配条款标题
clause_pattern = re.compile(r"(第[一二三四五六七八九十]+条\s*.*)")

# 设置 RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20,
    separators=["\n\n", "\n", ".", "，", "、", " "]
)

for page_num, page in enumerate(doc, start=1):
    text = page.get_text("text")
    if not text:
        continue

    lines = text.split("\n")
    current_section = "无标题"  # 默认值
    buffer = ""

    for line in lines:
        line = line.strip()
        if not line:
            continue

        match = clause_pattern.match(line)
        if match:
            if buffer:
                sub_chunks = splitter.split_text(buffer)
                for sub_chunk in sub_chunks:
                    all_chunks.append({
                        "text": sub_chunk,
                        "metadata": {
                            "source": clean_metadata_value(file_path),
                            "page": clean_metadata_value(page_num),
                            "section": clean_metadata_value(current_section)
                        }
                    })
                buffer = ""

            current_section = match.group(1)
            buffer += line + "\n"
        else:
            buffer += line + "\n"

    if buffer:
        sub_chunks = splitter.split_text(buffer)
        for sub_chunk in sub_chunks:
            all_chunks.append({
                "text": sub_chunk,
                "metadata": {
                    "source": clean_metadata_value(file_path),
                    "page": clean_metadata_value(page_num),
                    "section": clean_metadata_value(current_section)
                }
            })

# 输出预览
# print("分块结果预览：")
# for i, chunk in enumerate(all_chunks[:3], start=1):
#     print(f"Chunk {i}:")
#     print("Section:", chunk['metadata']['section'])
#     print("Page:", chunk['metadata']['page'])
#     print("Text:", chunk['text'][:200], "...\n")

# 存储到 ChromaDB
print("开始存储到 ChromaDB...")

# embedding_function 参数的包装
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5"  # 中文高性能模型
)

client = chromadb.PersistentClient(path="laborContract_db")
collection = client.get_or_create_collection(
    name="contract_documents",
    metadata={"description": "劳动合同文档存储"},
    embedding_function=ChromaEmbeddingWrapper(embedding) # # 包装后传入 Chroma
)

# 准备数据
documents = [chunk["text"] for chunk in all_chunks]
metadatas = [chunk["metadata"] for chunk in all_chunks]
ids = [f"chunk_{i+1}" for i in range(len(all_chunks))]

# 添加到 ChromaDB
collection.add(
    documents=documents,
    metadatas=metadatas,
    ids=ids
)

print(f"成功存储 {len(documents)} 个文档块到 ChromaDB")

# 验证
print("\n验证存储结果：")
print("集合中的文档数量:", collection.count())

# 测试查询
test_results = collection.query(
    query_texts=["工资支付"],
    n_results=2
)

print("查询结果：")
for i, doc in enumerate(test_results['documents'][0]):
    print(f"结果 {i+1}:")
    print("文本:", doc[:500] + "...")
    print("元数据:", test_results['metadatas'][0][i])
    print("---")