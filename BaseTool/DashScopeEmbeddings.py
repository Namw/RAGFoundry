from typing import List
from langchain_core.embeddings import Embeddings
from openai import OpenAI

class DashScopeEmbeddings(Embeddings):
    def __init__(self, api_key: str, model: str, base_url: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [
            self.client.embeddings.create(model=self.model, input=text).data[0].embedding
            for text in texts
        ]

    def embed_query(self, text: str) -> List[float]:
        return self.client.embeddings.create(model=self.model, input=text).data[0].embedding

if __name__ == '__main__':
    from config import config

    embeddings = DashScopeEmbeddings(
        api_key=config.dashscope_api_key,
        model="text-embedding-v4",
        base_url=config.dashscope_base_url
    )