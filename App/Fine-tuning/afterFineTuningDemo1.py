from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

path = "/App/Fine-tuning"
base_model_path = f"{path}/Qwen1.5-0.5B"  # 基础模型
lora_model_path = f"{path}/qwen_finetuned_demo"  # 你训练输出的目录

# 加载基础模型
base_model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    device_map="cpu",
    dtype="float16",   # 或 "float32"，float16会省内存
    trust_remote_code=True
)

# 加载 LoRA 权重
model = PeftModel.from_pretrained(base_model, lora_model_path)

# 加载 tokenizer
tokenizer = AutoTokenizer.from_pretrained(lora_model_path, trust_remote_code=True)
# 推理示例
inputs = tokenizer("问题：生成一篇关于“个人理财”的文章。\n", return_tensors="pt")
outputs = model.generate(
    **inputs,
    max_new_tokens=400,
    temperature=0.9,   # 控制多样性
    top_p=0.9,         # nucleus sampling
    repetition_penalty=1.2  # 避免重复
)
print(tokenizer.decode(outputs[0]))