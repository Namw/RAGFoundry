# 假设我们有一些查询 (queries)，系统返回的结果 (retrieved)，以及正确答案 (ground_truth)

queries = ["退货流程是什么？", "你们的客服电话？", "发票怎么开？"]

# 系统返回的检索结果（每个 query 返回前5个结果）
retrieved = {
    "退货流程是什么？": ["退货流程在这里", "客服电话是...", "发票申请方法", "退货条件说明", "会员权益"],
    "你们的客服电话？": ["客服电话是...", "发票申请方法", "会员权益", "退货流程在这里", "门店地址"],
    "发票怎么开？": ["发票申请方法", "退货条件说明", "客服电话是...", "发票开具说明", "会员权益"]
}

# 每个 query 的正确答案（ground truth）
ground_truth = {
    "退货流程是什么？": ["退货流程在这里", "退货条件说明"],
    "你们的客服电话？": ["客服电话是..."],
    "发票怎么开？": ["发票申请方法", "发票开具说明"]
}

# -----------------------------
# 评估指标实现
# -----------------------------

def precision_at_k(query, k=3):
    retrieved_k = retrieved[query][:k]
    relevant = set(ground_truth[query])
    true_positives = len([doc for doc in retrieved_k if doc in relevant])
    return true_positives / len(retrieved_k)

def recall_at_k(query, k=3):
    retrieved_k = retrieved[query][:k]
    relevant = set(ground_truth[query])
    true_positives = len([doc for doc in retrieved_k if doc in relevant])
    return true_positives / len(relevant)

def f1_score(p, r):
    if p + r == 0:
        return 0
    return 2 * p * r / (p + r)

def mrr():
    scores = []
    for q in queries:
        relevant = ground_truth[q]
        rank = None
        for idx, doc in enumerate(retrieved[q], start=1):
            if doc in relevant:
                rank = idx
                break
        if rank:
            scores.append(1 / rank)
        else:
            scores.append(0)
    return sum(scores) / len(scores)

# -----------------------------
# 测试
# -----------------------------
for q in queries:
    p = precision_at_k(q, k=3)
    r = recall_at_k(q, k=3)
    f1 = f1_score(p, r)
    print(f"Query: {q}")
    print(f" Precision@3: {p:.2f}, Recall@3: {r:.2f}, F1: {f1:.2f}")
    print("-" * 50)

print("整体 MRR:", round(mrr(), 2))