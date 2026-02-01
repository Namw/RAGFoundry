from transformers import AutoModelForCausalLM, AutoTokenizer

# 模型本地路径（替换成你自己保存的目录）
path = "/App/Fine-tuning"
model_path = f"{path}/Qwen1.5-0.5B"

# 加载 tokenizer 和模型
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map="cpu",
    dtype="float16",   # 或 "float32"，float16会省内存
    trust_remote_code=True
)

# 测试问题（你可以改成金融领域的问题）
questions = [
    "生成一篇关于“个人理财”的文章。"
]

tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
for q in questions:
    inputs = tokenizer(q, return_tensors="pt").to(model.device)
    outputs = model.generate(
        **inputs,
        max_new_tokens=256,   # 控制回答长度
        do_sample=True,       # 让输出更自然
        temperature=0.7       # 控制随机性，越低越稳定
    )
    answer = tokenizer.decode(outputs[0], skip_special_tokens=True)
    print(f"Q: {q}\nA: {answer}\n{'-'*50}")