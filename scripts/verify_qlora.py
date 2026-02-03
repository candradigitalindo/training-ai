#!/usr/bin/env python3
"""
Script untuk verify QLoRA configuration
Usage: python scripts/verify_qlora.py
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.config import get_config
from src.utils.logger import log


def verify_qlora_config():
    """
    Verify bahwa semua komponen QLoRA configured dengan benar
    """
    config = get_config()
    
    print("\n" + "="*60)
    print("🔍 QLoRA Configuration Verification")
    print("="*60 + "\n")
    
    all_checks_passed = True
    
    # Check 1: 4-bit Quantization
    print("1️⃣  4-bit Quantization")
    load_in_4bit = config.get('model.quantization.load_in_4bit')
    quant_type = config.get('model.quantization.bnb_4bit_quant_type')
    double_quant = config.get('model.quantization.bnb_4bit_use_double_quant')
    compute_dtype = config.get('model.quantization.bnb_4bit_compute_dtype')
    
    if load_in_4bit and quant_type == "nf4" and double_quant:
        print(f"   ✅ 4-bit enabled: {load_in_4bit}")
        print(f"   ✅ Quant type: {quant_type}")
        print(f"   ✅ Double quantization: {double_quant}")
        print(f"   ✅ Compute dtype: {compute_dtype}")
    else:
        print(f"   ❌ 4-bit configuration incomplete!")
        all_checks_passed = False
    
    # Check 2: LoRA Configuration
    print("\n2️⃣  LoRA Configuration")
    lora_r = config.get('model.lora.r')
    lora_alpha = config.get('model.lora.lora_alpha')
    target_modules = config.get('model.lora.target_modules')
    
    if lora_r and lora_alpha and len(target_modules) >= 4:
        print(f"   ✅ LoRA rank: {lora_r}")
        print(f"   ✅ LoRA alpha: {lora_alpha}")
        print(f"   ✅ Target modules: {len(target_modules)} modules")
        print(f"      {', '.join(target_modules[:4])}...")
    else:
        print(f"   ❌ LoRA configuration incomplete!")
        all_checks_passed = False
    
    # Check 3: Paged Optimizer
    print("\n3️⃣  Paged Optimizer")
    optimizer = config.get('training.optim')
    
    if optimizer == "paged_adamw_8bit":
        print(f"   ✅ Optimizer: {optimizer}")
    else:
        print(f"   ⚠️  Optimizer: {optimizer} (recommended: paged_adamw_8bit)")
        all_checks_passed = False
    
    # Check 4: Mixed Precision
    print("\n4️⃣  Mixed Precision Training")
    bf16 = config.get('training.bf16')
    fp16 = config.get('training.fp16')
    
    if bf16 and not fp16:
        print(f"   ✅ BFloat16: {bf16}")
        print(f"   ✅ FP16: {fp16} (should be False)")
    else:
        print(f"   ⚠️  BFloat16: {bf16}, FP16: {fp16}")
        print(f"       Recommended: bf16=True, fp16=False")
    
    # Check 5: Gradient Checkpointing
    print("\n5️⃣  Memory Optimizations")
    grad_checkpoint = config.get('training.gradient_checkpointing')
    
    if grad_checkpoint:
        print(f"   ✅ Gradient checkpointing: {grad_checkpoint}")
    else:
        print(f"   ⚠️  Gradient checkpointing: {grad_checkpoint}")
        print(f"       Recommended: True untuk save memory")
    
    # Estimate Memory Usage
    print("\n" + "="*60)
    print("📊 Estimated Memory Usage")
    print("="*60)
    
    batch_size = config.get('training.per_device_train_batch_size', 4)
    grad_accum = config.get('training.gradient_accumulation_steps', 4)
    max_length = config.get('data.max_length', 2048)
    
    # Rough estimates untuk CodeLlama-7B
    base_model_memory = 3.5  # GB in 4-bit
    lora_memory = 0.1  # GB
    optimizer_memory = 4.0  # GB in 8-bit
    gradient_memory = 2.0  # GB
    activation_memory = batch_size * max_length * 0.0005  # GB (rough estimate)
    
    total_memory = (base_model_memory + lora_memory + optimizer_memory + 
                   gradient_memory + activation_memory)
    
    if grad_checkpoint:
        total_memory *= 0.7  # Gradient checkpointing saves ~30%
    
    print(f"\nCodeLlama-7B (estimated):")
    print(f"  Base Model (4-bit):     {base_model_memory:>6.1f} GB")
    print(f"  LoRA Adapters:          {lora_memory:>6.1f} GB")
    print(f"  Optimizer (8-bit):      {optimizer_memory:>6.1f} GB")
    print(f"  Gradients:              {gradient_memory:>6.1f} GB")
    print(f"  Activations (bs={batch_size}):   {activation_memory:>6.1f} GB")
    print(f"  " + "-"*35)
    print(f"  Total:                  {total_memory:>6.1f} GB")
    
    if total_memory < 12:
        print(f"\n  ✅ Should fit on RTX 4070/3090 (12GB)")
    elif total_memory < 16:
        print(f"\n  ✅ Should fit on RTX 4080 (16GB)")
    elif total_memory < 24:
        print(f"\n  ✅ Should fit on RTX 4090 (24GB)")
    else:
        print(f"\n  ⚠️  May need A100 40GB or larger")
    
    print(f"\n  Effective batch size: {batch_size} × {grad_accum} = {batch_size * grad_accum}")
    
    # Final Summary
    print("\n" + "="*60)
    if all_checks_passed:
        print("✅ QLoRA Configuration: VALID")
        print("\n🚀 Ready untuk training! Run: python scripts/train.py")
    else:
        print("⚠️  QLoRA Configuration: NEEDS ATTENTION")
        print("\nCheck konfigurasi di configs/config.yaml")
    print("="*60 + "\n")
    
    return all_checks_passed


if __name__ == "__main__":
    verify_qlora_config()
