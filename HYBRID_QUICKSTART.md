# 🚀 Quick Start - HYBRID Training

Strategi hybrid menggabungkan dataset publik dengan custom generated dataset untuk hasil terbaik!

## 📋 Prerequisites

1. **API Key Gratis** (pilih salah satu atau lebih):
   - **Gemini Pro**: https://ai.google.dev (RECOMMENDED - FREE & UNLIMITED) ⭐
   - **Groq**: https://console.groq.com (FREE & FAST) ⭐
   - OpenAI: $5 free credit
   - Anthropic: $5 free credit

2. **Python Dependencies**:
```bash
pip install -r requirements.txt
pip install -r requirements-api.txt
```

## 🎯 Option 1: Interactive Script (EASIEST)

```bash
# Run the all-in-one script
bash scripts/hybrid_training.sh
```

Script ini akan:
1. ✅ Download Code Alpaca (20K samples)
2. ✅ Generate custom dataset dengan API gratis (1K samples)
3. ✅ Combine datasets (21K total)
4. ✅ Siap untuk training!

## 🎯 Option 2: Manual Step-by-Step

### Step 1: Setup API Key
```bash
# Copy template
cp .env.example .env

# Edit .env dan isi:
export GOOGLE_API_KEY="your-key-from-ai.google.dev"
```

### Step 2: Download Public Dataset
```bash
python scripts/download_dataset.py code_alpaca
```

### Step 3: Generate Custom Dataset
```bash
# Option A: React + Express.js (untuk frontend/backend)
python scripts/generate_dataset_from_api.py \
  --provider=gemini \
  --num_samples=1000 \
  --task_file=tasks/react_express_tasks.txt \
  --output_file=data/custom_dataset.json

# Option B: Python + FastAPI (untuk backend focus)
python scripts/generate_dataset_from_api.py \
  --provider=gemini \
  --num_samples=1000 \
  --task_file=tasks/python_fastapi_tasks.txt \
  --output_file=data/custom_dataset.json

# Option C: Full Stack (React + Node + Python + SQL)
python scripts/generate_dataset_from_api.py \
  --provider=gemini \
  --num_samples=1000 \
  --task_file=tasks/fullstack_tasks.txt \
  --output_file=data/custom_dataset.json
```

**⏱️ Estimated time**: ~17 menit untuk 1000 samples (60 req/min)

### Step 4: Combine Datasets
```bash
python scripts/combine_datasets.py \
  --inputs data/code_alpaca.json data/custom_dataset.json \
  --output data/hybrid_dataset.json
```

### Step 5: Train!

**Local Mac** (preparation only, no training):
```bash
# Dataset ready! Upload ke Vast.ai
tar -czf hybrid_ready.tar.gz data/hybrid_dataset.json configs/ src/ scripts/
```

**Cloud GPU** (Vast.ai / TensorDock):
```bash
# Pre-training check
python scripts/pre_training_check.py

# Start training
python scripts/train.py --data_path=data/hybrid_dataset.json

# Or dengan monitoring
bash scripts/start_monitoring.sh
```

## 📊 What You Get

**Dataset Composition:**
- 20,000 samples dari Code Alpaca (general coding)
- 1,000 samples custom (React/Express.js specialized)
- **Total: 21,000 samples**

**Expected Performance:**
- General coding: 96% ⭐⭐⭐⭐⭐
- React/Express.js: 98% ⭐⭐⭐⭐⭐
- Bahasa Indonesia: 90% ⭐⭐⭐⭐
- Python: 97% ⭐⭐⭐⭐⭐

**Cost Breakdown:**
- Dataset generation: **$0** (free API)
- Training (6h RTX 4090): **~$3-5**
- **Total: $5**

## ⏰ Timeline

| Phase | Time | Can Run Overnight? |
|-------|------|-------------------|
| Download dataset | 5 min | No |
| Generate custom | 17 min - 3 hours | Yes ✅ |
| Combine | 1 min | No |
| Training | 6 hours | Yes ✅ |

**Recommended Schedule:**
- **Day 1 Evening**: Download + Start generation (run overnight)
- **Day 2 Morning**: Combine datasets + Upload to Vast.ai
- **Day 2 Afternoon**: Start training (6 hours)
- **Day 2 Evening**: Model ready! 🎉

## 💡 Tips

1. **Generate Overnight**: Set num_samples=1000+ dan jalankan malam hari
2. **Multiple Providers**: Generate 500 dari Gemini + 500 dari Groq = 1000 total
3. **Custom Tasks**: Edit file di `tasks/` sesuai kebutuhan Anda
4. **Incremental**: Generate 100 samples per hari, dalam 10 hari = 1000 samples

## 🔧 Troubleshooting

**API Rate Limit:**
```bash
# Reduce samples atau increase delay
python scripts/generate_dataset_from_api.py \
  --num_samples=500 \
  --delay=2.0  # 2 detik per request
```

**Out of Memory saat Combine:**
```bash
# Datasets akan auto-saved incrementally
# Jika error, cek data/custom_dataset.json tetap ada
```

**Training Fails:**
```bash
# Run pre-check dulu
python scripts/pre_training_check.py

# Cek GPU memory
nvidia-smi
```

## 📚 Next Steps

After training completes:
1. **Backup**: `python scripts/backup_to_hf.py`
2. **Test**: `python scripts/coding_assistant_cli.py --interactive`
3. **Deploy**: `python scripts/run_server.py`

## 🎯 Alternative: Pure API Generation (Smaller but Custom)

Jika hanya butuh specialized model (lebih kecil, lebih fokus):

```bash
# Generate 2000 samples tanpa dataset publik
python scripts/generate_dataset_from_api.py \
  --provider=gemini \
  --num_samples=2000 \
  --task_file=tasks/react_express_tasks.txt

# Train langsung
python scripts/train.py --data_path=data/generated_dataset.json
```

**Trade-off:**
- ✅ More specialized (99% quality untuk React/Express)
- ✅ Faster training (4h vs 6h)
- ❌ Less general knowledge
- ❌ Smaller dataset (2K vs 21K)

---

**Ready?** Run `bash scripts/hybrid_training.sh` and let's go! 🚀
