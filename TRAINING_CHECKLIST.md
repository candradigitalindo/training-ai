# Checklist Training AI Model

## ✅ Status Kelengkapan Script

### Core Components
- ✅ **Model Architecture** (`src/models/model.py`) - CodingAssistantModel dengan QLoRA
- ✅ **Training Pipeline** (`src/training/trainer.py`) - CodingAssistantTrainer
- ✅ **Configuration** (`configs/config.yaml`) - Full config untuk DeepSeek-33B
- ✅ **Data Processing** (`src/utils/data_utils.py`) - DataProcessor class
- ✅ **API Server** (`src/api/server.py`) - FastAPI untuk inference

### Training Scripts
- ✅ **scripts/train.py** - Main training script dengan error handling
- ✅ **scripts/pre_training_check.py** - Validasi sebelum training
- ✅ **scripts/verify_qlora.py** - Verify QLoRA implementation
- ✅ **scripts/create_sample_data.py** - Generate sample dataset
- ✅ **scripts/download_dataset.py** - Download dataset dari HuggingFace
- ✅ **scripts/backup_to_hf.py** - Auto-backup checkpoint ke HuggingFace Hub

### Cloud Setup Scripts
- ✅ **scripts/setup_vastai.sh** - Setup untuk Vast.ai instance
- ✅ **scripts/setup_tensordock.sh** - Setup untuk TensorDock instance

### Inference Scripts
- ✅ **scripts/inference.py** - Test model inference
- ✅ **scripts/run_server.py** - Run API server

### Dataset & Data
- ✅ **data/** directory - Created
- ✅ **data/train_sample.json** - Sample dataset (5 examples)
- ✅ **data/README.md** - Dataset documentation

### Documentation
- ✅ **README.md** - Project overview & quick start
- ✅ **docs/QLORA.md** - QLoRA implementation guide (320 lines)
- ✅ **docs/QLORA_QUICK_REF.md** - Quick reference (205 lines)
- ✅ **docs/QLORA_ARCHITECTURE.md** - Architecture details (256 lines)
- ✅ **docs/MODEL_SELECTION.md** - Model selection guide
- ✅ **docs/CLOUD_GPU_ASIA.md** - Cloud GPU guide untuk Indonesia
- ✅ **QLORA_CONFIRMATION.md** - QLoRA implementation proof

## 🚀 Yang Sudah Bisa Dilakukan

### 1. Setup & Preparation
```bash
# Pre-training validation
python scripts/pre_training_check.py

# Verify QLoRA setup
python scripts/verify_qlora.py
```

### 2. Dataset Preparation
```bash
# Option 1: Generate sample data
python scripts/train.py --create_sample_data=True

# Option 2: Download dari HuggingFace
python scripts/download_dataset.py code_alpaca --output=data/train.json

# Option 3: Siapkan sendiri di data/train.json
```

### 3. Training
```bash
# Training lokal
python scripts/train.py --output_dir=./checkpoints/run1

# Training dengan sample data
python scripts/train.py --create_sample_data=True --output_dir=./checkpoints/test

# Resume dari checkpoint
python scripts/train.py --resume_from_checkpoint=./checkpoints/run1/checkpoint-1000
```

### 4. Training di Cloud (Vast.ai)
```bash
# Dari komputer lokal:
# 1. Rent instance RTX 4090 di Vast.ai
# 2. SSH ke instance
ssh -p <port> root@<vast-ip>

# 3. Clone & setup
git clone <your-repo-url>
cd model-ai
bash scripts/setup_vastai.sh

# 4. Login HuggingFace
huggingface-cli login

# 5. Prepare dataset
python scripts/download_dataset.py code_alpaca

# 6. Training
tmux new -s training
python scripts/train.py --output_dir=./checkpoints/deepseek-run1
# Ctrl+B, D to detach

# 7. Auto-backup saat training
python scripts/backup_to_hf.py backup \
  --checkpoint_dir=./checkpoints/deepseek-run1 \
  --repo_name=deepseek-coder-finetuned
```

### 5. Model Management
```bash
# Backup checkpoint ke HuggingFace
python scripts/backup_to_hf.py backup \
  --checkpoint_dir=./checkpoints/run1 \
  --repo_name=my-coding-model

# Backup semua checkpoints
python scripts/backup_to_hf.py backup_all \
  --checkpoints_dir=./checkpoints \
  --repo_prefix=my-model
```

### 6. Inference & Testing
```bash
# Test model
python scripts/inference.py \
  --model_path=./checkpoints/run1 \
  --prompt="Buatkan fungsi binary search"

# Run API server
python scripts/run_server.py

# Test API
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Buatkan fungsi quicksort"}'
```

## ⚠️ Yang Perlu Disiapkan Sebelum Training

### 1. Dependencies
```bash
pip install -r requirements.txt
```

### 2. HuggingFace Authentication
```bash
huggingface-cli login
# Paste token dari: https://huggingface.co/settings/tokens
```

### 3. Dataset
Minimal salah satu:
- ✅ `data/train.json` - Dataset Anda sendiri
- ✅ Download via `scripts/download_dataset.py`
- ✅ Generate via `--create_sample_data=True`

### 4. GPU (untuk training lokal)
- Minimum: RTX 3090 (24GB) untuk DeepSeek-33B
- Recommended: RTX 4090 atau A100

### 5. Environment Variables (optional)
```bash
cp .env.example .env
# Edit .env dengan:
# - WANDB_API_KEY (optional, untuk logging)
# - RUNPOD_API_KEY (optional, untuk RunPod)
```

## 📋 Quick Start Checklist

### Minimal Setup (Lokal)
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Login HuggingFace: `huggingface-cli login`
- [ ] Prepare dataset: `data/train.json`
- [ ] Run check: `python scripts/pre_training_check.py`
- [ ] Start training: `python scripts/train.py --output_dir=./checkpoints/run1`

### Recommended Setup (Cloud - Vast.ai)
- [ ] Daftar di Vast.ai & deposit $10
- [ ] Setup SSH key
- [ ] Rent RTX 4090 di Singapore
- [ ] Clone repo & run `scripts/setup_vastai.sh`
- [ ] Download dataset: `python scripts/download_dataset.py code_alpaca`
- [ ] Training: `python scripts/train.py --output_dir=./checkpoints/run1`
- [ ] Auto-backup: `python scripts/backup_to_hf.py backup ...`
- [ ] Destroy instance setelah selesai

## 🎯 Kesimpulan

### ✅ SUDAH LENGKAP:
1. ✅ Semua core components (model, trainer, config)
2. ✅ QLoRA implementation lengkap & verified
3. ✅ Training scripts dengan error handling
4. ✅ Dataset preparation tools
5. ✅ Cloud setup scripts (Vast.ai, TensorDock)
6. ✅ Auto-backup ke HuggingFace
7. ✅ Pre-training validation
8. ✅ Inference & API server
9. ✅ Comprehensive documentation

### 🔧 TINGGAL JALANKAN:
1. Install dependencies
2. Login HuggingFace
3. Prepare dataset
4. Run training!

**Script ini SUDAH LENGKAP untuk training AI!** 🎉

Anda tinggal:
1. Siapkan dataset (atau download dari HuggingFace)
2. Jalankan training (lokal atau cloud)
3. Backup model ke HuggingFace

Semua infrastructure, error handling, dan best practices sudah di-implement! 🚀
