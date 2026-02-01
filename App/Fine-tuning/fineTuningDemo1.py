import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments
from peft import LoraConfig, get_peft_model, TaskType

# 目标 → 数据准备 → 模型准备 → 数据处理 → 参数配置 → 微调训练 → 测试效果 → 迭代优化

# ====== 1. 基本路径 ======
dataset_path = "/App/Fine-tuning/datasets/train_financial_5.json"
model_path = "/App/Fine-tuning/Qwen1.5-0.5B"

# ====== 2. 加载模型和 tokenizer ======
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map="cpu",      # 使用 CPU 避免 MPS 显存不足
    dtype=torch.float16,   # float16 节省内存
    trust_remote_code=True
)

# 启用 gradient checkpointing，节省内存
model.gradient_checkpointing_enable()

# ====== 3. LoRA 配置 ======
lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=["q_proj", "v_proj"]  # 只训练注意力层
)

model = get_peft_model(model, lora_config)

# ====== 4. 读取 JSON 数据集 ======
with open(dataset_path, "r", encoding="utf-8") as f:
    raw_data = [json.loads(line) for line in f]

train_texts = []
for item in raw_data:
    instruction = item.get("instruction", "").strip()
    input_text = item.get("input", "").strip()
    output_text = item.get("output", "").strip()

    if input_text:
        full_text = f"问题：{instruction}\n输入：{input_text}\n答案：{output_text}"
    else:
        full_text = f"问题：{instruction}\n答案：{output_text}"
    train_texts.append(full_text)

# ====== 5. tokenizer 编码 ======
train_encodings = tokenizer(train_texts, truncation=True, padding=True, return_tensors="pt")

class SimpleDataset(torch.utils.data.Dataset):
    def __init__(self, encodings):
        self.encodings = encodings
        # 将 labels 指向 input_ids
        self.encodings["labels"] = self.encodings["input_ids"]

    def __len__(self):
        return self.encodings["input_ids"].shape[0]

    def __getitem__(self, idx):
        return {key: tensor[idx] for key, tensor in self.encodings.items()}

train_dataset = SimpleDataset(train_encodings)

# ====== 6. Trainer 参数 ======
training_args = TrainingArguments(
    output_dir="qwen_finetuned_demo",
    per_device_train_batch_size=1,   # 一次只放1条，避免OOM
    gradient_accumulation_steps=8,   # 相当于 batch_size=8
    num_train_epochs=3,              # 小数据集多跑几遍，防止学不够
    learning_rate=5e-5,              # 稳妥的微调学习率，避免过拟合
    logging_steps=10,                # 方便观察loss
    save_steps=50,                   # 数据少，50步存一次
    save_total_limit=2,              # 最多保存2个checkpoint
    fp16=False,                      # MPS不支持
    bf16=True,                       # M芯片推荐
    remove_unused_columns=False,     # 不丢弃dataset字段
    optim="adamw_torch",             # Torch内置优化器
    report_to="none"                 # 控制台输出
)

trainer = Trainer(
    model=model,
    train_dataset=train_dataset,
    args=training_args
)

# ====== 7. 开始微调 ======
trainer.train()

# ====== 8. 保存微调模型 ======
model.save_pretrained("./qwen_finetuned_demo")
tokenizer.save_pretrained("./qwen_finetuned_demo")