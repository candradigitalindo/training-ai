#!/usr/bin/env python3
"""
Script untuk download dataset coding dari HuggingFace
Usage: python scripts/download_dataset.py --dataset=code_alpaca --output=data/train.json
"""
import fire
import json
from pathlib import Path
from datasets import load_dataset
from src.utils.logger import log


def download_code_alpaca(output_path: str = "data/train.json", max_samples: int = None):
    """
    Download Code Alpaca dataset
    
    Args:
        output_path: Path untuk menyimpan dataset
        max_samples: Jumlah maksimal samples (None = semua)
    """
    log.info("Downloading Code Alpaca dataset...")
    
    dataset = load_dataset("sahil2801/CodeAlpaca-20k", split="train")
    
    if max_samples:
        dataset = dataset.select(range(min(max_samples, len(dataset))))
    
    log.info(f"Dataset size: {len(dataset)} samples")
    
    # Convert format
    formatted_data = []
    for item in dataset:
        formatted_data.append({
            "instruction": item.get("instruction", ""),
            "input": item.get("input", ""),
            "output": item.get("output", "")
        })
    
    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(formatted_data, f, indent=2, ensure_ascii=False)
    
    log.info(f"✅ Dataset disimpan di: {output_path}")


def download_evol_instruct(output_path: str = "data/train.json", max_samples: int = None):
    """
    Download WizardLM Evol-Instruct Code dataset
    
    Args:
        output_path: Path untuk menyimpan dataset
        max_samples: Jumlah maksimal samples
    """
    log.info("Downloading Evol-Instruct Code dataset...")
    
    dataset = load_dataset("nickrosh/Evol-Instruct-Code-80k-v1", split="train")
    
    if max_samples:
        dataset = dataset.select(range(min(max_samples, len(dataset))))
    
    log.info(f"Dataset size: {len(dataset)} samples")
    
    # Convert format
    formatted_data = []
    for item in dataset:
        formatted_data.append({
            "instruction": item.get("instruction", ""),
            "input": "",
            "output": item.get("output", "")
        })
    
    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(formatted_data, f, indent=2, ensure_ascii=False)
    
    log.info(f"✅ Dataset disimpan di: {output_path}")


def download_sql_create_context(output_path: str = "data/train_sql.json", max_samples: int = None):
    """
    Download SQL Create Context dataset (untuk SQL coding)
    
    Args:
        output_path: Path untuk menyimpan dataset
        max_samples: Jumlah maksimal samples
    """
    log.info("Downloading SQL Create Context dataset...")
    
    dataset = load_dataset("b-mc2/sql-create-context", split="train")
    
    if max_samples:
        dataset = dataset.select(range(min(max_samples, len(dataset))))
    
    log.info(f"Dataset size: {len(dataset)} samples")
    
    # Convert format
    formatted_data = []
    for item in dataset:
        context = item.get("context", "")
        question = item.get("question", "")
        answer = item.get("answer", "")
        
        formatted_data.append({
            "instruction": f"Generate SQL query untuk: {question}",
            "input": f"Database schema:\n{context}",
            "output": answer
        })
    
    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(formatted_data, f, indent=2, ensure_ascii=False)
    
    log.info(f"✅ Dataset disimpan di: {output_path}")


def combine_datasets(
    input_files: list,
    output_path: str = "data/train_combined.json",
    shuffle: bool = True
):
    """
    Combine multiple dataset files
    
    Args:
        input_files: List of input JSON files
        output_path: Output file path
        shuffle: Whether to shuffle combined data
    """
    log.info(f"Combining {len(input_files)} datasets...")
    
    combined_data = []
    
    for file_path in input_files:
        log.info(f"Loading {file_path}...")
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            combined_data.extend(data)
            log.info(f"  Added {len(data)} samples")
    
    if shuffle:
        import random
        random.shuffle(combined_data)
        log.info("Data shuffled")
    
    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(combined_data, f, indent=2, ensure_ascii=False)
    
    log.info(f"✅ Combined dataset: {len(combined_data)} samples")
    log.info(f"✅ Saved to: {output_path}")


if __name__ == "__main__":
    fire.Fire({
        'code_alpaca': download_code_alpaca,
        'evol_instruct': download_evol_instruct,
        'sql': download_sql_create_context,
        'combine': combine_datasets
    })
