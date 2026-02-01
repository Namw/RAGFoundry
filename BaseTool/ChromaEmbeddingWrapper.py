# 兼容包装类
class ChromaEmbeddingWrapper:
    def __init__(self, embedding_model):
        self.embedding_model = embedding_model  # 这里一定要写 self.embedding_model

    def __call__(self, input):
        # 调用 LangChain embedding 的方法
        # 注意这里参数必须叫 input
        return self.embedding_model.embed_documents(input)

    def name(self):
        return "huggingface-bge-large-zh-v1.5"