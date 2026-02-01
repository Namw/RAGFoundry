import json
import random

# 金融关键词列表
finance_keywords = ["股票", "基金", "理财", "金融", "投资", "银行", "债券"]

# 读取 JSONL 数据
data = []
path = "/App/Fine-tuning/datasets"
with open(f"{path}/train_2M_CN.json", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            data.append(json.loads(line))

# 筛选 instruction 或 input 中包含金融关键词的样本
financial_data = [
    item for item in data
    if any(kw in (item["instruction"] + item["input"]) for kw in finance_keywords)
]

# 随机抽取 5000 条（如果不足 5000，取全部）
num_samples = min(500, len(financial_data))
sampled_data = random.sample(financial_data, num_samples)

# 保存为新 JSONL 文件
with open(f"{path}/train_financial_5.jsonl", "w", encoding="utf-8") as f:
    for item in sampled_data:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

print(f"总样本数：{len(data)}, 抽取金融样本：{len(sampled_data)}")