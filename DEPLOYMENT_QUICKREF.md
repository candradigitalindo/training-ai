# 🚀 Deployment Quick Reference

**TL;DR Command Cheatsheet untuk Production Deployment**

---

## 📦 1. GitHub Setup (5 min)

```bash
# Initialize & push
cd /Users/candrasyahputra/PROJEK-APLIKASI/model-ai
git init
git add .
git commit -m "Initial: AI Coding Assistant dengan QLoRA + RAG"
git remote add origin https://github.com/candradigitalindo/training-ai.git
git push -u origin main

# Get token for clone
# GitHub → Settings → Developer settings → PAT → Generate
# Save: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## ☁️ 2. Vast.ai Setup (10 min)

```bash
# 1. Create account: https://vast.ai
# 2. Add credit: $25-50
# 3. Add SSH key:
ssh-keygen -t ed25519 -C "your@email.com"
cat ~/.ssh/id_ed25519.pub  # Copy & paste ke Vast.ai

# 4. Rent GPU:
# - RTX 4090 (24GB) - Singapore/HK
# - $0.40-0.70/hour
# - 200GB disk
# - Image: pytorch/pytorch:2.1.0-cuda12.1-cudnn8-devel
```

---

## 🔌 3. SSH Connection (2 min)

```bash
# Get SSH command from Vast.ai console
ssh -p 12345 root@123.45.67.89

# Or setup config (~/.ssh/config):
Host vastai
    HostName 123.45.67.89
    Port 12345
    User root
    LocalForward 6006 localhost:6006
    LocalForward 8000 localhost:8000

# Connect:
ssh vastai
```

---

## 📥 4. Upload Code (5 min)

```bash
# On Vast.ai instance:
apt-get update && apt-get install -y git
git clone https://ghp_YOUR_TOKEN@github.com/candradigitalindo/training-ai.git
cd training-ai
```

---

## ⚙️ 5. Setup Environment (15 min)

```bash
# Install dependencies
pip3 install -r requirements.txt requirements-api.txt requirements-rag.txt

# Create .env
cp .env.example .env
nano .env

# Add API keys:
GOOGLE_API_KEY=AIzaSy_your_gemini_key      # https://ai.google.dev
GROQ_API_KEY=gsk_your_groq_key             # https://console.groq.com
HF_TOKEN=hf_your_huggingface_token         # https://huggingface.co/settings/tokens

# Verify
python3 scripts/pre_training_check.py
```

---

## 🎓 6. Generate Dataset (60 min)

```bash
# Start tmux (IMPORTANT!)
tmux new -s training

# Generate dataset (FREE!)
python3 scripts/generate_dataset_from_api.py \
  --provider=auto \
  --task_file=tasks/expert_professional_stack.txt \
  --num_samples=3000 \
  --output_file=data/expert_dataset.json

# Detach: Ctrl+B, D
# Reattach: tmux attach -t training
```

---

## 🚂 7. Train Model (6 hours)

```bash
# Inside tmux!
python3 scripts/train.py --data_path=data/expert_dataset.json

# Monitor (separate terminal):
tensorboard --logdir=logs --host=0.0.0.0 --port=6006
# Browse: http://localhost:6006

# Or check logs:
tail -f logs/training.log
```

---

## 🚀 8. Deploy Production (10 min)

```bash
# Test inference
python3 scripts/inference.py \
  --model_path=checkpoints/final \
  --prompt="Buat Laravel Repository Pattern"

# Start API server (in tmux)
tmux new -s api
python3 scripts/run_server.py \
  --model_path=checkpoints/final \
  --host=0.0.0.0 \
  --port=8000

# Test API:
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Buat React login form","max_length":2048}'
```

---

## 💾 9. Backup Model (5 min)

```bash
# To Hugging Face
python3 scripts/backup_to_hf.py \
  --checkpoint_dir=checkpoints/final \
  --repo_name=candradigitalindo/training-ai-33b

# Download to Mac
scp -r vastai:~/training-ai/checkpoints/final ./checkpoints/
```

---

## 🧠 10. Setup RAG (Optional - 5 min)

```bash
# Index codebase
python3 scripts/rag_system.py index --path=/root/projects

# Use with RAG
python3 scripts/coding_assistant_rag.py \
  --interactive \
  --rag=True \
  --model_path=checkpoints/final
```

---

## 🔧 Common Commands

### Vast.ai Management
```bash
# Connect
ssh vastai

# Attach to training
tmux attach -t training

# Monitor GPU
watch -n 1 nvidia-smi

# Check disk
df -h

# Check logs
tail -f logs/training.log
```

### GitHub Updates
```bash
# Pull latest
git pull

# Push changes
git add .
git commit -m "Update"
git push
```

### Process Management
```bash
# List tmux sessions
tmux ls

# Kill session
tmux kill-session -t training

# New session
tmux new -s api
```

---

## ⏱️ Timeline

| Step | Duration | Cost |
|------|----------|------|
| GitHub setup | 5 min | $0 |
| Vast.ai setup | 10 min | $0 |
| SSH & upload | 7 min | $0 |
| Environment | 15 min | ~$0.25 |
| Dataset gen | 60 min | ~$0.50 |
| Training | 6 hours | ~$3.00 |
| Deploy | 10 min | ~$0.10 |
| **TOTAL** | **~8 hours** | **~$4** |

---

## 💡 Pro Tips

1. **Always use tmux/screen** - Training won't stop if SSH disconnects
2. **Use auto-fallback** - `--provider=auto` untuk 99% success rate
3. **Monitor costs** - Check Vast.ai billing regularly
4. **Save checkpoints** - Auto-saved every 500 steps
5. **Test before production** - Run inference tests first
6. **Backup early** - Upload to HuggingFace ASAP
7. **Use RAG** - 10-20% quality boost, $0 cost

---

## 🆘 Emergency Commands

```bash
# Training stuck? Check GPU
nvidia-smi

# Out of memory? Reduce batch size
nano configs/config.yaml
# Change: per_device_train_batch_size: 2

# Lost connection? Reconnect
ssh vastai
tmux attach -t training

# Kill process
pkill -f train.py

# Free disk space
rm -rf checkpoints/checkpoint-* logs/*.old

# Restart from checkpoint
python3 scripts/train.py \
  --data_path=data/expert_dataset.json \
  --resume_from_checkpoint=checkpoints/checkpoint-1000
```

---

## 📞 Support

**Full Guide:** [docs/PRODUCTION_DEPLOYMENT.md](docs/PRODUCTION_DEPLOYMENT.md)

**Issues?**
1. Check logs: `tail -f logs/training.log`
2. Verify GPU: `nvidia-smi`
3. Test config: `python3 scripts/pre_training_check.py`
4. Check docs: All guides in `docs/`

---

**Ready? Let's deploy!** 🚀

```bash
# The only commands you need:
ssh vastai
git clone https://ghp_YOUR_TOKEN@github.com/candradigitalindo/training-ai.git
cd training-ai
pip3 install -r requirements.txt requirements-api.txt
cp .env.example .env && nano .env
tmux new -s training
python3 scripts/generate_dataset_from_api.py --provider=auto --num_samples=3000
python3 scripts/train.py --data_path=data/expert_dataset.json
```

Done! 🎉
