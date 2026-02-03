#!/usr/bin/env python3
"""
Script untuk inference dengan model yang sudah di-train
Usage: python scripts/inference.py --prompt "Your prompt here"
"""
import fire
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.model import CodingAssistantModel
from src.utils.logger import log


def inference(
    prompt: str,
    model_path: str = None,
    max_new_tokens: int = 512,
    temperature: float = 0.7,
    top_p: float = 0.95,
    top_k: int = 50
):
    """
    Jalankan inference dengan model
    
    Args:
        prompt: Prompt atau instruksi
        model_path: Path ke model (jika None, gunakan base model)
        max_new_tokens: Maksimal token yang di-generate
        temperature: Sampling temperature
        top_p: Nucleus sampling
        top_k: Top-k sampling
    """
    log.info("Loading model...")
    
    if model_path:
        # Load fine-tuned model
        model = CodingAssistantModel.from_pretrained(model_path)
    else:
        # Load base model
        model = CodingAssistantModel()
    
    log.info("Model loaded. Generating response...")
    
    # Generate
    result = model.generate(
        prompt=prompt,
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        top_p=top_p,
        top_k=top_k
    )
    
    print("\n" + "=" * 50)
    print("PROMPT:")
    print("=" * 50)
    print(prompt)
    print("\n" + "=" * 50)
    print("RESPONSE:")
    print("=" * 50)
    print(result)
    print("=" * 50 + "\n")


if __name__ == "__main__":
    fire.Fire(inference)
