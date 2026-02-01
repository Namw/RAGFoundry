from langchain_community.vectorstores import Chroma
from langchain.docstore.document import Document
from langchain_huggingface import HuggingFaceEmbeddings

from BaseTool.EmbeddingBasedTextSplitter import EmbeddingBasedTextSplitter

# ============ 1. 初始化 embedding 模型 ============
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",
    model_kwargs={"local_files_only": True}
)

# ============ 2. 初始化语义分块器 ============
splitter = EmbeddingBasedTextSplitter(
    embedding_model=embedding,
    chunk_size=300,
    chunk_overlap=0.1,
    base_threshold=0.8,
    dynamic_threshold=True
)

# ============ 3. 加载 PDF 文本 ============
import fitz
file_path = "/Users/wangchunyang/Downloads/ai/ai分块的文档/劳动合同-深圳市明源云空间电子商务有限公司.pdf"
doc = fitz.open(file_path)
text = "".join(page.get_text("text") for page in doc)

# ============ 4. 分块 ============
chunks = splitter.split_text(text)
print(f"共生成 {len(chunks)} 个分块")

# ============ 5. 封装为 LangChain 的 Document ============
documents = [Document(page_content=chunk, metadata={"source": file_path, "chunk_id": i}) for i, chunk in enumerate(chunks)]

# ============ 6. 初始化 Chroma ============
persist_dir = "./laborContract_ebd_db"

vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embedding,
    persist_directory=persist_dir
)

# 落地保存
# vectorstore.persist()
print(f"✅ 数据已保存到 Chroma 向量数据库：{persist_dir}")
# ============ 3. 加载 PDF 文本 ============
import fitz
file_path = "/Users/wangchunyang/Downloads/ai/ai分块的文档/劳动合同-深圳市明源云空间电子商务有限公司.pdf"
doc = fitz.open(file_path)
text = "".join(page.get_text("text") for page in doc)

# ============ 4. 分块 ============
chunks = splitter.split_text(text)
print(f"共生成 {len(chunks)} 个分块")

# ============ 5. 封装为 LangChain 的 Document ============
documents = [Document(page_content=chunk, metadata={"source": file_path, "chunk_id": i}) for i, chunk in enumerate(chunks)]

# ============ 6. 初始化 Chroma ============
persist_dir = "./laborContract_ebd_db"

vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embedding,
    persist_directory=persist_dir
)

# 落地保存
# vectorstore.persist()
print(f"✅ 数据已保存到 Chroma 向量数据库：{persist_dir}")