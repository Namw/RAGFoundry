import asyncio
import re
import fitz
import chromadb

from typing import List
from langchain.schema import HumanMessage
from langchain_huggingface import HuggingFaceEmbeddings
from BaseTool.ChatDashScope import ChatDashScope
from BaseTool.ChromaEmbeddingWrapper import ChromaEmbeddingWrapper

"""
本案例是通过llm进行语义分块的；效果好，但是有额外的tokens费用
优化：增加了llm分块请求的异步处理
"""

# === 1. 加载 PDF 文本 ===
def load_pdf_text(file_path: str) -> str:
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text("text") + "\n"
    return text.strip()

# === 2. 文本分段 ===
def split_text_to_segments(text: str, max_chars: int = 1000, overlap: int = 0) -> List[str]:
    """
        把超长文本拆成若干段，优先在自然语义边界（句号、换行等）断开。
        overlap 默认为 0（因为后面我用 residual 拼接语义，不依赖重叠）
    """
    puncts = ['\n\n', '。', '！', '？', '\n', '.', '?', '!']
    segments = []
    L = len(text)
    start = 0
    while start < L:
        end = min(start + max_chars, L)
        if end < L:
            window = text[start:end]
            # 找到最近的句末/段落断点（优先换行/中文句号）
            best_pos = -1
            best_len = 0
            for p in puncts:
                pos = window.rfind(p)
                if pos > best_pos:
                    best_pos = pos
                    best_len = len(p)
            # 如果找到了合理的断点且不是太靠前（避免太短的 segment），就把 end 移到断点后
            if best_pos != -1 and best_pos > int(max_chars * 0.3):
                end = start + best_pos + best_len
        seg = text[start:end].strip()
        if seg:
            segments.append(seg)
        if end >= L:
            break
        # 下一段从 end - overlap 开始（保证重叠）
        start = max(0, end - overlap)
    return segments

# === 3. 构造 prompt ===
def make_semantic_chunk_prompt(segment: str, seg_index: int, total: int) -> HumanMessage:
    """
    生成用于 LLM 语义分块的 prompt，支持标注 incomplete_chunk。
    """
    prompt = f"""
你是一个专业的语义分析专家。
请仔细阅读以下文本，并根据语义逻辑把它拆分为若干段落。

要求：
1. 每个段落（chunk）应表达一个独立的完整语义，不要截断句子；
2. 完整段落请使用 <chunk>...</chunk> 包裹；
3. 不要输出任何额外文字、编号、解释。

示例输出格式：
<chunk>第一段内容...</chunk>
<chunk>第二段内容...</chunk>

这是第 {seg_index + 1} / {total} 段文本：
{segment}
"""
    return HumanMessage(content=prompt)

# === 4. 异步请求 LLM ===
async def process_segment(llm, segment: str, seg_index: int, total: int) -> List[str]:
    print(f"[START] Segment {seg_index+1}/{total} 发送 LLM 请求...")
    message = make_semantic_chunk_prompt(segment, seg_index, total)
    try:
        resp = await llm.async_chat([message])
        chunks = re.findall(r"<chunk>(.*?)</chunk>", resp, re.S)
        if not chunks:
            raise ValueError("未解析到 <chunk> 标签")
        result = [c.strip() for c in chunks if c.strip()]
    except Exception:
        fallback = re.split(r'\n{2,}|(?<=[。！？\.\?!])\s+', segment)
        result = [c.strip() for c in fallback if c.strip()]
    print(f"[DONE]  Segment {seg_index+1}/{total} 返回 {len(result)} 个 chunk")
    return result


async def semantic_chunk_all(llm, segments: List[str]) -> List[str]:
    all_chunks = []
    residual = ""
    tasks = []

    total_segments = len(segments)
    for i, seg in enumerate(segments):
        current_input = residual + seg
        tasks.append(process_segment(llm, current_input, i, total_segments))

    print(f"[INFO] 开始并发发送 {total_segments} 个 LLM 请求...")
    results = await asyncio.gather(*tasks)
    print(f"[INFO] 所有 LLM 请求完成，共返回 {len(results)} 个 segment 结果")

    # 处理 residual 保持顺序
    for idx, chunk_list in enumerate(results):
        if not chunk_list:
            continue
        residual = chunk_list.pop()  # 最后一块作为 residual
        all_chunks.extend(chunk_list)
        print(f"[MERGE] 处理第 {idx+1} 条 segment 结果，当前总 chunk 数：{len(all_chunks)}")

    if residual:
        all_chunks.append(residual)
        print(f"[MERGE] 处理最后 residual，最终总 chunk 数：{len(all_chunks)}")

    return all_chunks

# === 5. 持久化到 Chroma ===
def persist_with_chromadb_direct(chunks: List[str], embedding, collection_name="contract_chunks"):
    client = chromadb.PersistentClient(path="laborContract_llm_db")
    collection = client.get_or_create_collection(
        name="contract_documents",
        metadata={"description": "劳动合同文档存储"},
        embedding_function=ChromaEmbeddingWrapper(embedding)  # # 包装后传入 Chroma
    )

    # 准备数据
    documents = [chunk for chunk in all_chunks]
    ids = [f"chunk_{i + 1}" for i in range(len(all_chunks))]

    # 添加到 ChromaDB
    collection.add(
        documents=documents,
        ids=ids
    )
    return collection

# === 6. 主流程 ===
if __name__ == "__main__":
    file_path = "/Users/wangchunyang/Downloads/ai/ai分块的文档/劳动合同-深圳市明源云空间电子商务有限公司.pdf"
    text = load_pdf_text(file_path)
    segments = split_text_to_segments(text)

    from config import config

    llm = ChatDashScope(
        api_key=config.dashscope_api_key,
        model="qwen-turbo",
        base_url=config.dashscope_base_url
    )

    # 异步生成语义块
    all_chunks = asyncio.run(semantic_chunk_all(llm, segments))
    print(f"最终生成 {len(all_chunks)} 个语义块")

    # 向量化并落地
    embedding = HuggingFaceEmbeddings(
        model_name="BAAI/bge-large-zh-v1.5",
        model_kwargs={"local_files_only": True}
    )
    vectors = persist_with_chromadb_direct(all_chunks, embedding)