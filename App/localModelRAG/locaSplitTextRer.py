import ollama

query = "中国的首都是哪里？"
docs = [
    "中国的首都是北京。",
    "中国有很多大城市，比如上海和广州。",
    "首尔是韩国的首都。"
]

results = []
for doc in docs:
    res = ollama.embeddings(
        model="qllama/bge-reranker-v2-m3",
        prompt=f"query: {query}\ndocument: {doc}"
    )
    score = res["embedding"][0]  # 这里模型输出的是相关性分数
    results.append((doc, score))

# 排序
results = sorted(results, key=lambda x: x[1])

for doc, score in results:
    print(score, doc)