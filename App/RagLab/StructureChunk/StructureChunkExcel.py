import json
import os
import re

from langchain_chroma import Chroma
from langchain.docstore.document import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_huggingface import HuggingFaceEmbeddings
from App.RagLab.StructureChunk.ExcelChunker import ExcelChunker
from BaseTool.ChatDashScope import ChatDashScope

# ======================
# 将json后的数据传输给llm，让llm协助语义内容组合
# ======================
def safe_json_loads(text):
    try:
        json_text = re.search(r'\[.*\]', text, re.S).group(0)
        return json.loads(json_text)
    except Exception as e:
        print("[WARN] JSON 解析失败：", e)
        print("原始输出：", text[:500])
        return []

def make_semantic_chunk_prompt(segment: str) -> str:
    return f"""
下面是一份从 Excel 读取的 JSON 数据：
{segment}

请将其转换成语义化 JSON，每条记录应清晰表示一行的含义。

输出要求：
- 只输出 JSON 数组，不要解释。
- 字段名应根据内容自动命名。
- 若同一行中存在角色和姓名字段，请将它们合并为一个“对接人”字段（例如“产品负责人李晓明”）。
    """

def process_segment(llm, message) -> json:
    """
        输入 message：为从 Excel 转成的 JSON 字符串（可含多行或多个 sheet）。
        输出：LLM 生成的语义化 JSON。
        """
    system_prompt = """
你是一名结构化数据分析专家，擅长从混乱或半结构化表格中提取语义信息。
输入的数据来自 Excel 转换的 JSON，键名可能是数字（代表列号），部分列名出现在首行。

你的任务：
1. 自动识别表头行（如“序号”、“业务线”、“产品线”、“对接人”等）。
2. 将后续行转换为清晰的 JSON 数组，每个元素为一个对象。
3. 为每个字段生成有意义的中文键名（如 “业务线”、“产品线”、“对接人” 等）。
4. 若发现多列信息属于同一语义（如 “角色” 与 “负责人”、“对接人” 与 “姓名”），请将它们 **合并为一个字段**，拼接内容以保持语义完整，例如：
   - “对接人: 产品负责人 + 李晓明” → `"对接人": "产品负责人李晓明"`
5. 忽略无意义字段（如 NaN、空值、纯序号列、空行）。
6. 输出纯 JSON 数组，不要包含解释说明或额外文本。
7. 若输入中包含 sheet_name，请将其作为每条记录的附加字段。

输出要求：
- 输出为标准 JSON 数组；
- 不添加多余的说明性文字；
- 同一行中相关字段（如角色+姓名）应融合成一条完整描述。
        """
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=message)
    ]
    resp = llm.chat(messages)
    return safe_json_loads(resp)

# ======================
# 1. 文件路径和文件名,处理之后，按照sheet的次数让llm返回json格式
# ======================
path = "/Users/wangchunyang/PycharmProjects/ai_study_913/App/resource/"
file_name = "MTBG产研团队&作战中心对接人.xlsx"
chunker = ExcelChunker(path=path + file_name)
df_datas = chunker.load()  # 已返回清洗后的 DataFrame，带 sheet_name 列
from config import config

llm = ChatDashScope(
        api_key=config.dashscope_api_key,
        model="qwen-turbo",
        base_url=config.dashscope_base_url
    )
excel_llm_datas = {}
for stn, item in df_datas.items():
    records_text = item.to_dict(orient="records")
    table_text = json.dumps(records_text, ensure_ascii=False, indent=2)
    message = make_semantic_chunk_prompt(table_text)
    json_datas = process_segment(llm, message)
    excel_llm_datas[stn] = json_datas

# 进行二次处理，用简单模板语义化，然后准备向量化，json原始内容存入到metadata当中
documents = []
def make_semantic_text(item: dict) -> str:
    parts = [f"{k}：{v}" for k, v in item.items() if v]
    return "，".join(parts) + "。"
for stn, datas in excel_llm_datas.items():
    for i, record in enumerate(datas):
        parts = make_semantic_text(record)
        documents.append(
            Document(
                page_content=parts,
                metadata={
                    "row_idx": i,
                    "source": file_name,
                    'sheet_name': stn
                }
            )
        )

# ======================
# 3. 初始化嵌入模型
# ======================
embedding = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-zh-v1.5",
    model_kwargs={"local_files_only": True}
)

# ======================
# 4. 存入 Chroma 向量数据库
# ======================
import shutil
persist_dir = "./chroma_excel_ebd_db2"
shutil.rmtree(persist_dir, ignore_errors=True)
vectorstore = Chroma(
    collection_name="excel_chunks",
    embedding_function=embedding,
    persist_directory=persist_dir
)

vectorstore.add_documents(documents)
print(f"[INFO] 数据已写入并持久化到 {persist_dir}")