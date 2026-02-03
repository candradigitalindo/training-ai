# 🚀 Complete Deployment Guide - GitHub to Production

**From Zero to Hero: Deploy AI Coding Assistant ke Production**

Panduan lengkap dari save ke GitHub, setup Vast.ai, sampai running production.

---

## 📋 Table of Contents

1. [Save Project ke GitHub](#1-save-project-ke-github)
2. [Setup Account Vast.ai](#2-setup-account-vastai)
3. [Rent GPU Instance](#3-rent-gpu-instance)
4. [SSH Connection Setup](#4-ssh-connection-setup)
5. [Upload Script & Configuration](#5-upload-script--configuration)
6. [Environment Configuration](#6-environment-configuration)
7. [Training Execution](#7-training-execution)
8. [Production Deployment](#8-production-deployment)
9. [Monitoring & Maintenance](#9-monitoring--maintenance)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Save Project ke GitHub

### Step 1.1: Initialize Git Repository

```bash
cd /Users/candrasyahputra/PROJEK-APLIKASI/model-ai

# Initialize git (jika belum)
git init

# Check status
git status
```

### Step 1.2: Create .gitignore (Jika Belum Ada)

File `.gitignore` sudah ada, tapi pastikan isinya:

```bash
cat .gitignore
```

Should include:
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/

# Sensitive files
.env
*.key
*.pem

# Large files
checkpoints/
*.safetensors
*.bin
*.pt
*.pth
data/*.json
data/*.jsonl
logs/
wandb/

# IDE
.vscode/
.idea/
*.swp
*.swo
```

### Step 1.3: Create GitHub Repository

**Option A: Use existing repo (Recommended)**

Repository sudah ada: `https://github.com/candradigitalindo/training-ai.git`

Skip to Step 1.4 untuk push!

**Option B: Create new repo**

1. **Buka GitHub**: https://github.com/new
2. **Repository name**: `training-ai` (atau nama lain)
3. **Description**: "AI Coding Assistant dengan QLoRA + RAG"
4. **Visibility**: Private (recommended karena ada konfigurasi)
5. **Don't initialize** with README (karena sudah ada)
6. **Click**: Create repository

### Step 1.4: Push ke GitHub

```bash
# Add remote (gunakan repository Anda)
git remote add origin https://github.com/candradigitalindo/training-ai.git

# Add all files (yang tidak di-ignore)
git add .

# Commit
git commit -m "Initial commit: AI Coding Assistant dengan QLoRA + RAG

- Complete training pipeline dengan QLoRA
- Free API auto-fallback system
- RAG system untuk instant learning
- 575+ expert tasks (Laravel, Go, Express, Vue, React, Flutter, DevOps, Networking)
- Production-ready scripts
- Comprehensive documentation"

# Push ke GitHub
git push -u origin main

# Jika branch name adalah 'master', gunakan:
# git push -u origin master
```

### Step 1.5: Verify Upload

1. Buka repository di browser: `https://github.com/candradigitalindo/training-ai`
2. Pastikan semua file ter-upload kecuali yang di .gitignore
3. Check README.md tampil dengan baik

### Step 1.6: Create Personal Access Token (untuk Clone)

**Why?** Untuk clone repository di Vast.ai nanti.

1. **GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)**
2. **Generate new token (classic)**
3. **Note**: "Vast.ai deployment"
4. **Expiration**: 90 days (atau sesuai kebutuhan)
5. **Select scopes**: 
   - ✅ `repo` (full control of private repositories)
6. **Generate token**
7. **COPY TOKEN** - Save di tempat aman (akan digunakan nanti)

```
Example token: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 2. Setup Account Vast.ai

### Step 2.1: Create Account

1. **Visit**: https://vast.ai
2. **Sign Up** dengan:
   - Email
   - Password
   - Verify email

### Step 2.2: Add Credit

1. **Console → Billing → Add Credit**
2. **Minimum**: $10 (recommended: $25-50 untuk safety)
3. **Payment method**: Credit card atau Crypto
4. **Confirm payment**

### Step 2.3: Setup SSH Key (IMPORTANT!)

**Generate SSH key di Mac:**

```bash
# Generate SSH key (jika belum punya)
ssh-keygen -t ed25519 -C "your_email@example.com"

# Press Enter untuk default location: ~/.ssh/id_ed25519
# Enter passphrase (optional, tekan Enter untuk skip)

# Copy public key
cat ~/.ssh/id_ed25519.pub
```

**Add ke Vast.ai:**

1. **Vast.ai Console → Account → SSH Keys**
2. **Click**: "Add SSH Key"
3. **Paste**: Public key dari `~/.ssh/id_ed25519.pub`
4. **Label**: "MacBook Pro" (atau nama device)
5. **Save**

---

## 3. Rent GPU Instance

### Step 3.1: Search Instance

1. **Vast.ai Console → GPU Rentals → SEARCH**
2. **Filter configuration:**

```
GPU Type:
  ✅ RTX 4090 (24GB) - RECOMMENDED for 33B model
  ✅ RTX 3090 (24GB) - Alternative
  ⚠️ A6000 (48GB) - Overkill but works

Location:
  ✅ Singapore
  ✅ Hong Kong
  ✅ Tokyo
  (Closest to Indonesia untuk speed)

Disk Space:
  ✅ Minimum: 100GB
  ✅ Recommended: 200GB+

Bandwidth:
  ✅ Download: 500+ Mbps
  ✅ Upload: 100+ Mbps

Connection:
  ✅ Verified
  ✅ DLPerf Score: 90+
```

### Step 3.2: Sort & Select

**Sort by:**
- ✅ **$/hr** (lowest first)
- Check **DLPerf Score** (higher is better)
- Check **Reliability** (90%+)

**Expected price:**
- RTX 4090: $0.40 - $0.70/hour
- RTX 3090: $0.30 - $0.50/hour

### Step 3.3: Rent Instance

1. **Click**: "RENT" pada instance pilihan
2. **Select image**: 
   - **Recommended**: `pytorch/pytorch:2.1.0-cuda12.1-cudnn8-devel`
   - Or: `nvidia/cuda:12.1.0-devel-ubuntu22.04`
3. **Disk Space**: 200GB (minimum 100GB)
4. **On-start script** (optional, kosongkan dulu)
5. **Click**: "RENT"

### Step 3.4: Wait for Instance Ready

Status akan berubah:
```
Pending... → Starting... → Running ✅
```

**Time:** 2-5 menit

---

## 4. SSH Connection Setup

### Step 4.1: Get SSH Connection Details

1. **Vast.ai Console → Instances**
2. **Click**: Instance yang sedang running
3. **Copy**: SSH command

Example:
```bash
ssh -p 12345 root@123.45.67.89 -L 8080:localhost:8080
```

### Step 4.2: Test Connection

```bash
# Test SSH connection
ssh -p 12345 root@123.45.67.89

# First time akan muncul:
# The authenticity of host can't be established...
# Type: yes

# Jika berhasil, akan masuk ke terminal remote:
root@vast-instance:~#
```

### Step 4.3: Setup SSH Config (Optional - Recommended)

**Di Mac, edit `~/.ssh/config`:**

```bash
nano ~/.ssh/config
```

**Add:**
```
Host vastai-training
    HostName 123.45.67.89
    Port 12345
    User root
    IdentityFile ~/.ssh/id_ed25519
    LocalForward 6006 localhost:6006
    LocalForward 8888 localhost:8888
    ServerAliveInterval 60
    ServerAliveCountMax 3
```

**Save:** `Ctrl+O`, Enter, `Ctrl+X`

**Connect:**
```bash
# Sekarang bisa connect dengan command simpel:
ssh vastai-training
```

---

## 5. Upload Script & Configuration

### Step 5.1: Clone dari GitHub (RECOMMENDED)

**Di Vast.ai instance:**

```bash
# Install git (jika belum ada)
apt-get update && apt-get install -y git

# Clone repository (ganti YOUR_TOKEN dengan PAT Anda)
git clone https://YOUR_TOKEN@github.com/candradigitalindo/training-ai.git

# Atau dengan token langsung:
git clone https://ghp_xxxxxxxxxxxxx@github.com/candradigitalindo/training-ai.git

# Enter directory
cd training-ai

# Verify files
ls -la
```

### Step 5.2: Alternative - Upload via SCP (Manual)

**Di Mac (jika tidak pakai GitHub):**

```bash
# Create tarball
cd /Users/candrasyahputra/PROJEK-APLIKASI
tar -czf training-ai.tar.gz model-ai/ \
  --exclude='model-ai/checkpoints' \
  --exclude='model-ai/logs' \
  --exclude='model-ai/__pycache__' \
  --exclude='model-ai/.git'

# Upload to Vast.ai
scp -P 12345 training-ai.tar.gz root@123.45.67.89:~/

# Or using config:
scp training-ai.tar.gz vastai-training:~/
```

**Di Vast.ai instance:**

```bash
# Extract
tar -xzf training-ai.tar.gz
cd model-ai

# Verify
ls -la
```

---

## 6. Environment Configuration

### Step 6.1: Setup Python Environment

**Di Vast.ai instance:**

```bash
# Update system
apt-get update && apt-get upgrade -y

# Install system dependencies
apt-get install -y \
  build-essential \
  python3-dev \
  python3-pip \
  git \
  vim \
  htop \
  tmux \
  wget \
  curl

# Upgrade pip
pip3 install --upgrade pip setuptools wheel
```

### Step 6.2: Install Python Dependencies

```bash
cd ~/training-ai  # atau ~/model-ai jika extract dari tarball

# Install core dependencies
pip3 install -r requirements.txt

# Install API dependencies (untuk dataset generation)
pip3 install -r requirements-api.txt

# Install RAG dependencies (optional)
pip3 install -r requirements-rag.txt
```

**Expected time:** 10-15 menit

### Step 6.3: Create .env File

```bash
# Create .env dari template
cp .env.example .env

# Edit .env
nano .env
```

**Configure .env:**

```bash
# ============================================
# API Keys (untuk Dataset Generation)
# ============================================

# Gemini Pro (FREE & UNLIMITED) - RECOMMENDED
# Get from: https://ai.google.dev
GOOGLE_API_KEY=AIzaSy_your_actual_gemini_api_key_here

# Groq (FREE & FAST) - RECOMMENDED
# Get from: https://console.groq.com
GROQ_API_KEY=gsk_your_actual_groq_api_key_here

# Qwen (Optional - if you have trial access)
# QWEN_API_KEY=sk-your-qwen-key
# DASHSCOPE_API_KEY=sk-your-dashscope-key

# OpenAI (Optional - $5 free credit)
# Get from: https://platform.openai.com
# OPENAI_API_KEY=sk-your-openai-key

# Anthropic Claude (Optional - $5 free credit)
# Get from: https://console.anthropic.com
# ANTHROPIC_API_KEY=sk-ant-your-claude-key

# ============================================
# Hugging Face (untuk download model & backup)
# ============================================

# Get from: https://huggingface.co/settings/tokens
HF_TOKEN=hf_your_huggingface_token_here

# ============================================
# Weights & Biases (untuk monitoring - Optional)
# ============================================

# Get from: https://wandb.ai/authorize
# WANDB_API_KEY=your_wandb_key_here
# WANDB_PROJECT=ai-coding-assistant
# WANDB_ENTITY=your_username

# ============================================
# Training Configuration
# ============================================

# Enable monitoring (optional)
# ENABLE_WANDB=false
# ENABLE_TENSORBOARD=true

# Checkpoint backup (optional)
# AUTO_BACKUP_TO_HF=false
# HF_REPO_NAME=your-username/ai-coding-assistant
```

**Save:** `Ctrl+O`, Enter, `Ctrl+X`

### Step 6.4: Verify Configuration

```bash
# Verify .env loaded
source .env
echo $GOOGLE_API_KEY  # Should show your key
echo $HF_TOKEN        # Should show your token

# Or use pre-training check
python3 scripts/pre_training_check.py
```

### Step 6.5: Create Required Directories

```bash
# Create directories jika belum ada
mkdir -p data checkpoints logs wandb

# Set permissions
chmod 755 scripts/*.py
chmod 755 scripts/*.sh
```

---

## 7. Training Execution

### Step 7.1: Setup Screen/Tmux (IMPORTANT!)

**Why?** Agar training tetap jalan meskipun SSH terputus.

**Using tmux (Recommended):**

```bash
# Start tmux session
tmux new -s training

# Tmux commands:
# Ctrl+B, D  → Detach (keluar tanpa stop)
# tmux attach -t training → Reattach
# Ctrl+B, [  → Scroll mode (arrows to scroll, Q to exit)
```

**Using screen (Alternative):**

```bash
# Start screen session
screen -S training

# Screen commands:
# Ctrl+A, D  → Detach
# screen -r training → Reattach
```

### Step 7.2: Generate Dataset (Option 1 - Recommended)

**FREE dengan Auto-Fallback:**

```bash
# Inside tmux/screen session
cd ~/training-ai

# Generate expert dataset (3000 samples, ~60 min, FREE!)
python3 scripts/generate_dataset_from_api.py \
  --provider=auto \
  --task_file=tasks/expert_professional_stack.txt \
  --num_samples=3000 \
  --output_file=data/expert_dataset.json \
  --delay=1.0

# Monitor progress
# Will show provider stats, ETA, etc.
```

**Expected output:**
```
🎓 Generating Dataset
======================================================================
Mode: AUTO (with fallback chain)
Providers: gemini → groq → qwen → gpt → claude
Current: gemini
Samples: 3000
Output: data/expert_dataset.json
Estimated time: 50.0 minutes
======================================================================

[1/3000] [gemini] Buat Laravel Repository Pattern untuk User...
✅ Generated
  💾 Saved 10 samples | gemini: ✅9 ❌1
  ⏱️  Elapsed: 2.5m | ETA: 47.5m
...
```

### Step 7.3: Download Public Dataset (Option 2 - Hybrid)

**For better quality:**

```bash
# Download Code Alpaca (20K samples, ~5 min)
python3 scripts/download_dataset.py \
  --dataset=yahma/alpaca-cleaned \
  --num_samples=20000 \
  --output_file=data/code-alpaca-20k.json

# Generate custom expert dataset (1K samples, ~15 min)
python3 scripts/generate_dataset_from_api.py \
  --provider=auto \
  --task_file=tasks/expert_professional_stack.txt \
  --num_samples=1000 \
  --output_file=data/expert_custom.json

# Combine datasets
python3 scripts/combine_datasets.py \
  --inputs data/code-alpaca-20k.json data/expert_custom.json \
  --output data/hybrid_dataset.json
```

### Step 7.4: Pre-Training Validation

```bash
# Validate everything before training
python3 scripts/pre_training_check.py

# Should show all ✅
```

**Expected output:**
```
=== Pre-Training Validation ===

✅ Python version: 3.10.x
✅ PyTorch installed: 2.1.x
✅ CUDA available: True
✅ GPU: NVIDIA GeForce RTX 4090
✅ VRAM: 24GB
✅ Config file exists
✅ Data file exists: data/expert_dataset.json
✅ Samples: 3000

All checks passed! Ready to train.
```

### Step 7.5: Start Training

```bash
# Make sure inside tmux/screen!
# Start training dengan default config
python3 scripts/train.py \
  --data_path=data/expert_dataset.json

# Or with custom parameters
python3 scripts/train.py \
  --data_path=data/hybrid_dataset.json \
  --output_dir=checkpoints/expert-v1 \
  --num_epochs=3 \
  --batch_size=4 \
  --learning_rate=2e-4
```

**Expected output:**
```
🚀 Starting Training
======================================================================
Model: deepseek-ai/deepseek-coder-33b-instruct
Dataset: data/expert_dataset.json (3000 samples)
Output: checkpoints/final
Epochs: 3
Batch size: 4
Learning rate: 2e-4
QLoRA: Enabled (4-bit NF4)
======================================================================

Loading model...
✅ Model loaded: 33B parameters
✅ QLoRA applied: 64M trainable parameters (0.19%)

Loading dataset...
✅ Dataset loaded: 3000 samples
✅ Split: 2700 train, 300 eval

Training...
Epoch 1/3:
[1/675] Loss: 2.345 | LR: 2.0e-4 | Time: 3.2s | ETA: 36m
...
```

### Step 7.6: Monitor Training

**Option A: TensorBoard (Recommended)**

**Terminal 1 (Vast.ai):**
```bash
# Start TensorBoard
tensorboard --logdir=logs --host=0.0.0.0 --port=6006
```

**Terminal 2 (Your Mac):**
```bash
# SSH tunnel (jika belum ada di config)
ssh -L 6006:localhost:6006 -p 12345 root@123.45.67.89

# Or dengan config:
ssh vastai-training

# Open browser:
# http://localhost:6006
```

**Option B: Check Logs**

```bash
# Watch training logs
tail -f logs/training.log

# Or
watch -n 5 tail -20 logs/training.log
```

**Option C: Weights & Biases (if enabled)**

Visit: https://wandb.ai/your-username/ai-coding-assistant

### Step 7.7: Training Duration

**Expected time:**
```
Dataset Size    RTX 4090    RTX 3090
1K samples      1-2 hours   2-3 hours
3K samples      3-4 hours   4-6 hours
5K samples      5-6 hours   7-9 hours
20K samples     18-24 hours 24-30 hours
```

### Step 7.8: Detach & Monitor Later

```bash
# Detach from tmux
# Press: Ctrl+B, then D

# You can now close SSH connection
exit

# Later, reconnect:
ssh vastai-training
tmux attach -t training
```

---

## 8. Production Deployment

### Step 8.1: Verify Training Complete

```bash
# Check final checkpoint
ls -lh checkpoints/final/

# Should have:
# - config.json
# - adapter_model.safetensors (LoRA weights)
# - adapter_config.json
# - tokenizer files
```

### Step 8.2: Test Inference

```bash
# Quick test
python3 scripts/inference.py \
  --model_path=checkpoints/final \
  --prompt="Buat Laravel Repository Pattern untuk User model"

# Expected: Complete working code!
```

### Step 8.3: Setup RAG (Optional - Recommended)

```bash
# Install RAG dependencies (if not yet)
pip3 install -r requirements-rag.txt

# Index your codebase (example)
python3 scripts/rag_system.py index \
  --path=/root/projects \
  --db_path=rag_database

# Test RAG
python3 scripts/coding_assistant_rag.py \
  --interactive \
  --rag=True \
  --model_path=checkpoints/final
```

### Step 8.4: Start Production API Server

```bash
# Inside tmux/screen
tmux new -s api-server

# Start API server
python3 scripts/run_server.py \
  --model_path=checkpoints/final \
  --host=0.0.0.0 \
  --port=8000

# Detach: Ctrl+B, D
```

**Test API:**

```bash
# From Mac (with SSH tunnel)
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Buat React component untuk login form",
    "max_length": 2048
  }'
```

### Step 8.5: Backup Model to Hugging Face

```bash
# Backup checkpoint
python3 scripts/backup_to_hf.py \
  --checkpoint_dir=checkpoints/final \
  --repo_name=candradigitalindo/training-ai-33b \
  --commit_message="Expert model v1 - 3K samples"

# Model will be available at:
# https://huggingface.co/candradigitalindo/training-ai-33b
```

### Step 8.6: Download Model to Local

**Option A: Download dari Vast.ai**

```bash
# From Mac
scp -r vastai-training:~/training-ai/checkpoints/final ./checkpoints/

# Or with port:
scp -P 12345 -r root@123.45.67.89:~/training-ai/checkpoints/final ./checkpoints/
```

**Option B: Download dari Hugging Face**

```bash
# From anywhere
pip install huggingface_hub

python3 -c "
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id='candradigitalindo/training-ai-33b',
    local_dir='./checkpoints/final',
    token='YOUR_HF_TOKEN'
)
"
```

---

## 9. Monitoring & Maintenance

### Step 9.1: Monitor GPU Usage

```bash
# Watch GPU utilization
watch -n 1 nvidia-smi

# Or
htop
```

### Step 9.2: Monitor Disk Space

```bash
# Check disk usage
df -h

# Check directory sizes
du -sh */
```

### Step 9.3: Auto-Save Checkpoints

**Already configured in trainer!**

Checkpoints saved every:
- ✅ 500 steps
- ✅ End of each epoch
- ✅ Best model (lowest loss)

### Step 9.4: Log Rotation

```bash
# Check log size
du -sh logs/

# Compress old logs
gzip logs/*.log.old

# Or delete
rm logs/*.log.old
```

### Step 9.5: Cost Monitoring

**Check Vast.ai billing:**
1. Console → Billing → Usage
2. Monitor hourly rate
3. Set budget alerts

**Expected costs:**
```
RTX 4090 @ $0.50/hour × 6 hours = $3.00
Storage 200GB @ $0.01/GB/month = $2.00
Total: ~$5 for one training run
```

---

## 10. Troubleshooting

### Issue 1: Out of Memory (OOM)

**Symptoms:**
```
CUDA out of memory. Tried to allocate 2.5 GB
```

**Solution:**
```bash
# Reduce batch size in config
nano configs/config.yaml

# Change:
training:
  per_device_train_batch_size: 2  # Was 4
  gradient_accumulation_steps: 4   # Was 2
```

### Issue 2: SSH Connection Lost

**Solution:**
```bash
# Reconnect
ssh vastai-training

# Reattach to tmux
tmux attach -t training

# Training should still be running!
```

### Issue 3: Dataset Generation Slow

**Solution:**
```bash
# Use multiple API keys (parallel)
# Or reduce delay
python3 scripts/generate_dataset_from_api.py \
  --provider=auto \
  --delay=0.5  # Faster but risk rate limit
```

### Issue 4: Model Not Loading

**Check:**
```bash
# Verify files
ls -lh checkpoints/final/

# Test loading
python3 -c "
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained('checkpoints/final')
print('✅ Model loaded successfully')
"
```

### Issue 5: Port Already in Use

**Solution:**
```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 <PID>

# Or use different port
python3 scripts/run_server.py --port=8080
```

---

## 🎯 Quick Command Reference

### GitHub
```bash
git add .
git commit -m "Update"
git push
```

### Vast.ai Connection
```bash
ssh vastai-training
tmux attach -t training
```

### Training
```bash
# Inside tmux
python3 scripts/generate_dataset_from_api.py --provider=auto --num_samples=3000
python3 scripts/train.py --data_path=data/expert_dataset.json
```

### Monitoring
```bash
watch -n 1 nvidia-smi
tail -f logs/training.log
tensorboard --logdir=logs --host=0.0.0.0
```

### Production
```bash
python3 scripts/run_server.py --model_path=checkpoints/final
python3 scripts/coding_assistant_rag.py --interactive --rag=True
```

---

## 📞 Next Steps After Deployment

1. ✅ Test model extensively
2. ✅ Collect user feedback
3. ✅ Fine-tune dengan feedback data
4. ✅ Setup monitoring dashboard
5. ✅ Plan for scaling
6. ✅ Document API usage
7. ✅ Create user guides

---

## 🎉 Congratulations!

Your AI Coding Assistant is now **LIVE IN PRODUCTION**! 🚀

**Summary:**
- ✅ Code di GitHub
- ✅ GPU di Vast.ai
- ✅ Model trained
- ✅ API server running
- ✅ RAG enabled
- ✅ Production ready

**Total Time:** ~8-10 hours (including training)  
**Total Cost:** ~$5-10 (one-time)  
**Result:** Expert-level AI coding assistant! 💪

Happy coding! 🎊
