#!/usr/bin/env python3
"""
Script untuk validasi setup sebelum training
Usage: python scripts/pre_training_check.py
"""
import os
import sys
import torch
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.logger import log
from src.utils.config import get_config


def check_gpu():
    """Check GPU availability"""
    log.info("Checking GPU...")
    
    if not torch.cuda.is_available():
        log.warning("⚠️ CUDA tidak tersedia! Training akan sangat lambat di CPU")
        return False
    
    gpu_count = torch.cuda.device_count()
    log.info(f"✅ Ditemukan {gpu_count} GPU")
    
    for i in range(gpu_count):
        gpu_name = torch.cuda.get_device_name(i)
        gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1024**3
        log.info(f"   GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
    
    return True


def check_dataset():
    """Check dataset exists"""
    log.info("Checking dataset...")
    
    # Check data directory
    if not os.path.exists('./data'):
        log.error("❌ Folder data/ tidak ditemukan!")
        log.info("   Jalankan: mkdir data")
        return False
    
    # Check train.json
    if not os.path.exists('./data/train.json'):
        log.warning("⚠️ Dataset train.json tidak ditemukan!")
        log.info("   Opsi:")
        log.info("   1. Buat sample: python scripts/train.py --create_sample_data=True")
        log.info("   2. Download dataset: python scripts/download_dataset.py code_alpaca")
        log.info("   3. Siapkan dataset sendiri di data/train.json")
        return False
    
    # Check dataset size
    import json
    with open('./data/train.json', 'r') as f:
        data = json.load(f)
    
    sample_count = len(data)
    log.info(f"✅ Dataset ditemukan: {sample_count} samples")
    
    if sample_count < 100:
        log.warning(f"⚠️ Dataset kecil ({sample_count} samples). Recommended: 1000+ samples")
    
    return True


def check_huggingface_token():
    """Check HuggingFace token"""
    log.info("Checking HuggingFace authentication...")
    
    try:
        from huggingface_hub import HfFolder
        token = HfFolder.get_token()
        
        if token:
            log.info("✅ HuggingFace token ditemukan")
            return True
        else:
            log.warning("⚠️ HuggingFace token tidak ditemukan!")
            log.info("   Jalankan: huggingface-cli login")
            return False
    except Exception as e:
        log.error(f"❌ Error checking HF token: {e}")
        return False


def check_disk_space():
    """Check available disk space"""
    log.info("Checking disk space...")
    
    import shutil
    total, used, free = shutil.disk_usage("/")
    free_gb = free / (1024**3)
    
    log.info(f"   Free space: {free_gb:.1f} GB")
    
    if free_gb < 50:
        log.warning(f"⚠️ Disk space rendah! Recommended: 100+ GB free")
        log.info("   Model + checkpoints bisa memakan 50-100 GB")
        return False
    
    log.info("✅ Disk space cukup")
    return True


def check_dependencies():
    """Check required packages"""
    log.info("Checking dependencies...")
    
    required_packages = {
        'transformers': '4.36.0',
        'peft': '0.7.0',
        'bitsandbytes': '0.41.0',
        'accelerate': '0.25.0',
        'datasets': '2.14.0',
        'torch': '2.1.0'
    }
    
    all_ok = True
    for package, min_version in required_packages.items():
        try:
            module = __import__(package)
            version = getattr(module, '__version__', 'unknown')
            log.info(f"   {package}: {version}")
        except ImportError:
            log.error(f"❌ {package} tidak terinstall!")
            all_ok = False
    
    if all_ok:
        log.info("✅ Semua dependencies terinstall")
    else:
        log.error("❌ Ada dependencies yang kurang!")
        log.info("   Jalankan: pip install -r requirements.txt")
    
    return all_ok


def check_config():
    """Check configuration"""
    log.info("Checking configuration...")
    
    try:
        config = get_config()
        
        # Check model config
        base_model = config.get('model.base_model')
        if not base_model:
            log.error("❌ model.base_model tidak di-set di config.yaml")
            return False
        
        log.info(f"   Base model: {base_model}")
        
        # Check training config
        batch_size = config.get('training.per_device_train_batch_size')
        log.info(f"   Batch size: {batch_size}")
        
        log.info("✅ Configuration OK")
        return True
        
    except Exception as e:
        log.error(f"❌ Error loading config: {e}")
        return False


def estimate_memory():
    """Estimate memory requirements"""
    log.info("Estimating memory requirements...")
    
    config = get_config()
    base_model = config.get('model.base_model', '')
    batch_size = config.get('training.per_device_train_batch_size', 2)
    
    # Rough estimates
    memory_estimates = {
        '7b': 12,
        '13b': 18,
        '33b': 22,
        '34b': 22,
        '70b': 45
    }
    
    model_size = None
    for size_key in memory_estimates:
        if size_key in base_model.lower():
            model_size = size_key
            break
    
    if model_size:
        estimated_vram = memory_estimates[model_size]
        log.info(f"   Estimated VRAM: ~{estimated_vram} GB (dengan QLoRA)")
        log.info(f"   Batch size {batch_size} × gradient accumulation")
        
        if torch.cuda.is_available():
            available_vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
            log.info(f"   Available VRAM: {available_vram:.1f} GB")
            
            if available_vram < estimated_vram:
                log.warning(f"⚠️ VRAM mungkin tidak cukup!")
                log.info(f"   Saran: Kurangi batch_size atau gunakan GPU lebih besar")
            else:
                log.info("✅ VRAM cukup untuk training")
    
    return True


def main():
    """Run all checks"""
    log.info("="*60)
    log.info("PRE-TRAINING VALIDATION CHECK")
    log.info("="*60)
    log.info("")
    
    checks = [
        ("GPU", check_gpu),
        ("Dependencies", check_dependencies),
        ("Configuration", check_config),
        ("HuggingFace Auth", check_huggingface_token),
        ("Dataset", check_dataset),
        ("Disk Space", check_disk_space),
        ("Memory Estimation", estimate_memory)
    ]
    
    results = {}
    for name, check_func in checks:
        log.info("")
        try:
            results[name] = check_func()
        except Exception as e:
            log.error(f"Error in {name} check: {e}")
            results[name] = False
    
    # Summary
    log.info("")
    log.info("="*60)
    log.info("SUMMARY")
    log.info("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        log.info(f"{status} - {name}")
    
    log.info("")
    log.info(f"Total: {passed}/{total} checks passed")
    
    if passed == total:
        log.info("")
        log.info("🎉 Semua checks PASS! Ready untuk training!")
        log.info("")
        log.info("Next steps:")
        log.info("  python scripts/train.py --output_dir=./checkpoints/run1")
        return 0
    else:
        log.info("")
        log.warning("⚠️ Ada issues yang perlu diperbaiki sebelum training")
        log.info("Perbaiki issues di atas dan jalankan check lagi")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
