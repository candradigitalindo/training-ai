import os
from dataclasses import dataclass
from typing import Optional

import torch  # type: ignore
from datasets import load_dataset  # type: ignore
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training  # type: ignore
from transformers import (  # type: ignore
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)


@dataclass
class TrainConfig:
    model_name: str = "deepseek-ai/deepseek-coder-33b-instruct"
    train_file: str = "data/train.jsonl"
    output_dir: str = "outputs/qlora-deepseek-33b"
    max_seq_len: int = 4096
    per_device_batch_size: int = 1
    grad_accum_steps: int = 16
    learning_rate: float = 2e-4
    num_train_epochs: float = 1.0
    warmup_ratio: float = 0.03
    logging_steps: int = 10
    save_steps: int = 200
    eval_steps: int = 200
    seed: int = 42


def format_example(example: dict) -> str:
    system = example.get("system", "")
    instruction = example.get("instruction", "")
    user_input = example.get("input", "")
    output = example.get("output", "")
    return (
        f"<|system|>\n{system}\n"
        f"<|user|>\n{instruction}\n{user_input}\n"
        f"<|assistant|>\n{output}"
    )


def main(cfg: Optional[TrainConfig] = None) -> None:
    cfg = cfg or TrainConfig()

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )

    tokenizer = AutoTokenizer.from_pretrained(cfg.model_name, use_fast=True)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        cfg.model_name,
        quantization_config=bnb_config,
        torch_dtype=torch.bfloat16,
        device_map="auto",
    )

    model = prepare_model_for_kbit_training(model)

    lora_config = LoraConfig(
        r=64,
        lora_alpha=128,
        lora_dropout=0.05,
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)

    dataset = load_dataset("json", data_files=cfg.train_file, split="train")

    def tokenize_fn(example):
        text = format_example(example)
        return tokenizer(
            text,
            max_length=cfg.max_seq_len,
            truncation=True,
            padding="max_length",
        )

    tokenized = dataset.map(tokenize_fn, remove_columns=dataset.column_names)

    data_collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    training_args = TrainingArguments(
        output_dir=cfg.output_dir,
        per_device_train_batch_size=cfg.per_device_batch_size,
        gradient_accumulation_steps=cfg.grad_accum_steps,
        learning_rate=cfg.learning_rate,
        num_train_epochs=cfg.num_train_epochs,
        warmup_ratio=cfg.warmup_ratio,
        logging_steps=cfg.logging_steps,
        save_steps=cfg.save_steps,
        eval_steps=cfg.eval_steps,
        save_total_limit=3,
        bf16=True,
        report_to=["tensorboard", "wandb"],
        run_name=os.getenv("WANDB_RUN_ID", "qlora-deepseek-33b"),
        logging_dir=os.path.join(cfg.output_dir, "logs"),
        seed=cfg.seed,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=data_collator,
    )

    trainer.train()
    trainer.save_model(cfg.output_dir)


if __name__ == "__main__":
    main()
