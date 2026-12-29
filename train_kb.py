import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

MODEL_ID = "HuggingFaceTB/SmolLM2-135M-Instruct"

print("1. Loading tokenizer and base model on CPU...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32)

print("2. Attaching LoRA adapter...")
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

print("3. Loading private KB dataset...")
dataset = load_dataset("json", data_files="kb_data.jsonl", split="train")

print("4. Starting CPU training...")
training_args = SFTConfig(
    output_dir="./checkpoints",
    per_device_train_batch_size=2,
    num_train_epochs=4,
    learning_rate=5e-4,
    logging_steps=10,
    use_cpu=True,
    save_strategy="no",
    max_length=256
)

trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    args=training_args,
)
trainer.train()

print("5. Merging LoRA adapter into base model...")
merged_model = model.merge_and_unload()
merged_model.save_pretrained("./my-trained-kb-model")
tokenizer.save_pretrained("./my-trained-kb-model")
print("Done! Model saved to ./my-trained-kb-model")
