from langchain.text_splitter import TextSplitter
from typing import List
import numpy as np

class EmbeddingBasedTextSplitter(TextSplitter):
    def __init__(self, embedding_model, chunk_size=300, chunk_overlap=0.1, base_threshold=0.8, dynamic_threshold=True):
        """
        :param embedding_model: embedding 模型对象（需实现 embed_documents 或 embed_query）
        :param chunk_size: 初始分块大小（字符数）
        :param chunk_overlap: 相邻块重叠比例，例如 0.1 表示 10%
        :param base_threshold: 基础相似度阈值
        :param dynamic_threshold: 是否根据全局相似度分布动态调整阈值
        """
        super().__init__()
        self.embedding_model = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.base_threshold = base_threshold
        self.dynamic_threshold = dynamic_threshold

    def split_text(self, text: str) -> List[str]:
        """主入口：执行语义分块"""
        # === 1. 初步固定分块 ===
        chunks = self._initial_split(text)
        if len(chunks) <= 1:
            return chunks

        # === 2. 计算相邻块 embedding ===
        embeddings = self.embedding_model.embed_documents(chunks)

        # === 3. 计算滑动窗口语义相似度 ===
        similarities = self._pairwise_similarities(embeddings)

        # === 4. 动态调整阈值 ===
        threshold = self._dynamic_threshold(similarities) if self.dynamic_threshold else self.base_threshold

        # === 5. 按相似度合并块 ===
        merged_chunks = self._merge_chunks(chunks, similarities, threshold)

        return merged_chunks

    def _initial_split(self, text: str) -> List[str]:
        """
        初步按固定长度进行分块，支持重复率（重叠率）控制。
        """
        text = text.strip()
        if not text:
            return []

        chunks = []
        text_length = len(text)
        overlap_len = int(self.chunk_size * self.chunk_overlap)
        overlap_len = max(overlap_len, 0)  # 防止负数
        step = self.chunk_size - overlap_len

        if step <= 0:
            raise ValueError(f"chunk_overlap {self.chunk_overlap} 太大，导致 step <= 0，请调整为小于 1。")

        start = 0
        while start < text_length:
            end = min(start + self.chunk_size, text_length)
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # 如果已经到末尾，就停止
            if end >= text_length:
                break

            # 向前推进，保留 overlap 部分
            start += step

        # 去重、清理空白
        cleaned_chunks = [c for c in chunks if len(c.strip()) > 0]
        return cleaned_chunks

    def _pairwise_similarities(self, embeddings: List[List[float]], window_size: int = 2) -> List[float]:
        """
        计算滑动窗口语义相似度。
        相邻块不仅与下一个比较，还与后续 window_size 个块比较，取平均值。

        :param embeddings: 每个分块的 embedding 向量
        :param window_size: 滑动窗口大小，默认为2表示当前块与后面2个块平均相似度
        """
        sims = []
        num_chunks = len(embeddings)
        window_size = max(1, window_size)  # 防止为0

        for i in range(num_chunks - 1):
            a = embeddings[i]
            window_sims = []
            # 向后查看多个块
            for j in range(1, window_size + 1):
                if i + j >= num_chunks:
                    break
                b = embeddings[i + j]
                sim = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
                window_sims.append(sim)

            # 当前块与后续 window_size 个块的平均相似度
            avg_sim = np.mean(window_sims) if window_sims else 0
            sims.append(avg_sim)

        return sims

    def _dynamic_threshold(self, sims: List[float]) -> float:
        """根据整体相似度分布动态调整阈值"""
        mean = np.mean(sims)
        std = np.std(sims)
        # 越密集的文本 => 阈值调高；越稀疏的文本 => 阈值调低
        dynamic = np.clip(mean + 0.5 * std, 0.6, 0.95)
        return dynamic

    def _merge_chunks(self, chunks: List[str], sims: List[float], threshold: float) -> List[str]:
        """相邻块按相似度进行合并"""
        merged = [chunks[0]]
        for i in range(1, len(chunks)):
            if sims[i - 1] >= threshold:
                merged[-1] += " " + chunks[i]
            else:
                merged.append(chunks[i])
        return merged