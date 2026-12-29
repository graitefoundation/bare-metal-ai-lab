import torch
torch.set_num_threads(4)
from datasets import load_dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

MODEL_ID = "HuggingFaceTB/SmolLM2-135M-Instruct"
DATASET_FILE = "sns_kb_fast_18rows.jsonl"
OUTPUT_MODEL_DIR = "./sns-kb-135m-hf"

print("1. Loading cached base model on 4 CPU threads...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32)

print("2. Attaching lightweight LoRA adapter (q_proj, v_proj)...")
lora_config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

print(f"3. Loading dataset: {DATASET_FILE}...")
dataset = load_dataset("json", data_files=DATASET_FILE, split="train")

print("4. Starting fast CPU training (27 total steps)...")
training_args = SFTConfig(
    output_dir="./checkpoints",
    per_device_train_batch_size=2,
    num_train_epochs=3,
    learning_rate=8e-4,
    logging_steps=3,
    use_cpu=True,
    save_strategy="no",
    max_length=96
)

trainer = SFTTrainer(model=model, train_dataset=dataset, args=training_args)
trainer.train()

print(f"5. Merging LoRA adapter & saving Hugging Face model to {OUTPUT_MODEL_DIR}...")
merged_model = model.merge_and_unload()
merged_model.save_pretrained(OUTPUT_MODEL_DIR)
tokenizer.save_pretrained(OUTPUT_MODEL_DIR)
print("Training complete!")
