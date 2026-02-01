from typing import List, Dict
import requests

class DashScopeReranker:
    def __init__(self, api_key: str, model: str = "gte-rerank", base_url: str = "https://dashscope.aliyuncs.com/api/v1"):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    def rerank(self, query: str, documents: List[str]) -> List[Dict]:
        url = f"{self.base_url}/services/rerank"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "query": query,
            "documents": documents
        }
        resp = requests.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        # 返回 [{"doc": 文本, "score": 分数}, ...]
        results = []
        for doc, item in zip(documents, data["results"]):
            results.append({"doc": doc, "score": item["score"]})
        # 按分数降序
        return sorted(results, key=lambda x: x["score"], reverse=True)