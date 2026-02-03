# Cloud GPU Providers untuk Indonesia & Asia

## 🌏 Rekomendasi untuk User di Indonesia

### 1. **Vast.ai** ⭐ PALING MURAH
- **Lokasi**: Singapore, Hong Kong, Japan, Korea
- **Harga A100 (80GB)**: $1.09 - $1.89/jam (spot pricing)
- **Harga A100 (40GB)**: $0.89 - $1.49/jam
- **Latency dari Indonesia**: ~30-60ms ke Singapore
- **Keuntungan**:
  - P2P marketplace - harga sangat kompetitif
  - Banyak pilihan GPU di Asia
  - Billing per menit
  - SSH access penuh
- **Kekurangan**:
  - Reliability bervariasi (tergantung host)
  - Setup lebih manual
- **Setup**:
  ```bash
  # 1. Daftar di vast.ai
  # 2. Filter: Asia region + A100
  # 3. Rent instance
  # 4. SSH ke instance
  ssh root@<vast-ip> -p <port>
  
  # 5. Clone project
  git clone <your-repo>
  cd model-ai
  pip install -r requirements.txt
  
  # 6. Training
  python scripts/train.py --output_dir=./checkpoints/run1
  ```

### 2. **TensorDock** ⭐ RECOMMENDED
- **Lokasi**: Singapore (primary untuk Asia)
- **Harga A100 (80GB)**: $1.89/jam
- **Harga RTX 4090**: $0.69/jam (cocok untuk DeepSeek-33B!)
- **Latency dari Indonesia**: ~20-40ms
- **Keuntungan**:
  - Sangat stabil dan reliable
  - Network cepat di Asia
  - Dashboard mudah digunakan
  - Persistent storage
- **Kekurangan**:
  - Sedikit lebih mahal dari Vast.ai
  - Availability kadang terbatas
- **Website**: https://tensordock.com

### 3. **Jarvis Labs**
- **Lokasi**: Singapore
- **Harga A100 (40GB)**: $1.89/jam
- **Harga A6000 (48GB)**: $0.99/jam (alternatif bagus!)
- **Latency**: ~25-45ms
- **Keuntungan**:
  - Khusus untuk ML/AI workloads
  - Jupyter pre-configured
  - Automatic syncing
- **Website**: https://jarvislabs.ai

### 4. **Lambda Cloud**
- **Lokasi**: Asia Pacific (location varies)
- **Harga A100 (40GB)**: $1.10/jam
- **Keuntungan**:
  - Very stable infrastructure
  - ML-optimized environment
  - Good documentation
- **Kekurangan**:
  - Waitlist untuk A100
  - Limited Asia availability
- **Website**: https://lambdalabs.com/service/gpu-cloud

### 5. **FluidStack**
- **Lokasi**: Singapore
- **Harga A100**: $1.49/jam
- **Keuntungan**:
  - Good Asia coverage
  - Kubernetes support
- **Website**: https://fluidstack.io

## 💰 Perbandingan Harga (per jam)

| Provider | A100 80GB | A100 40GB | RTX 4090 | Lokasi Asia | Latency ID |
|----------|-----------|-----------|----------|-------------|------------|
| **Vast.ai** | $1.09-1.89 | $0.89-1.49 | $0.39-0.69 | ✅ Banyak | 30-60ms |
| **TensorDock** | $1.89 | - | $0.69 | ✅ Singapore | 20-40ms |
| **Jarvis Labs** | - | $1.89 | - | ✅ Singapore | 25-45ms |
| **Lambda Cloud** | - | $1.10 | - | ⚠️ Limited | 40-80ms |
| **RunPod** | $1.89 | $1.39 | $0.59 | ❌ Tidak ada | 150-250ms |

## 🎯 Rekomendasi untuk DeepSeek-Coder-33B

### Option 1: Budget Optimal (RECOMMENDED)
**Provider**: Vast.ai
**GPU**: RTX 4090 (24GB)
**Harga**: ~$0.39-0.69/jam
**Training time**: ~8-12 jam untuk 3 epochs
**Total cost**: ~$4-8 per training run
**Setup**:
```bash
# Filter di Vast.ai:
# - GPU: RTX 4090
# - Region: Singapore/Hong Kong
# - VRAM: 24GB+
# - Storage: 100GB+
```

### Option 2: Fastest Training
**Provider**: TensorDock
**GPU**: A100 80GB
**Harga**: $1.89/jam
**Training time**: ~4-6 jam untuk 3 epochs
**Total cost**: ~$8-12 per training run

### Option 3: Balanced
**Provider**: Vast.ai
**GPU**: A100 40GB
**Harga**: ~$0.89-1.49/jam
**Training time**: ~5-8 jam
**Total cost**: ~$5-10 per training run

## 🚀 Quick Start dengan Vast.ai (Paling Murah)

### Step 1: Setup Account
```bash
# 1. Daftar di https://vast.ai
# 2. Deposit minimal $10
# 3. Setup SSH key
```

### Step 2: Cari GPU di Asia
```
Filter:
- GPU Name: RTX 4090 atau A100
- Location: Singapore, Hong Kong, atau Japan
- VRAM: >= 24GB
- Storage: >= 100GB
- Sort by: $/hr (ascending)
```

### Step 3: Rent Instance
```bash
# Click "Rent" pada instance pilihan
# Template: PyTorch (recommended)
# Atau: Ubuntu 22.04 + Manual setup
```

### Step 4: SSH Connection
```bash
# Copy SSH command dari Vast.ai dashboard
ssh -p <port> root@<ip-address> -L 8080:localhost:8080

# Install dependencies
apt update && apt install -y git
git clone <your-repo-url>
cd model-ai
pip install -r requirements.txt
```

### Step 5: Training
```bash
# Verify GPU
nvidia-smi

# Start training
python scripts/train.py \
  --output_dir=./checkpoints/deepseek-33b-vast \
  --num_epochs=3 \
  --per_device_train_batch_size=2

# Monitor dengan tmux (agar tetap jalan saat disconnect)
tmux new -s training
python scripts/train.py --output_dir=./checkpoints/run1
# Press Ctrl+B then D to detach
# Reconnect: tmux attach -t training
```

### Step 6: Download Model
```bash
# Setelah training selesai
# Option 1: SCP
scp -P <port> -r root@<ip>:/path/to/checkpoints ./local-checkpoints

# Option 2: Upload ke HuggingFace
python scripts/upload_model.py --checkpoint=./checkpoints/run1
```

## 💡 Tips Hemat Biaya

1. **Gunakan Spot Instances** di Vast.ai (lebih murah 40-60%)
2. **Training di malam hari** (harga lebih murah)
3. **Gunakan tmux/screen** untuk avoid interruption
4. **Set budget limit** di dashboard
5. **Monitoring aktif** - stop jika tidak digunakan
6. **Compress checkpoints** sebelum download

## ⚠️ Catatan Penting untuk Indonesia

1. **Internet Speed**: Pastikan koneksi stabil untuk SSH
2. **Time Zone**: Singapore = WIB+1, sesuaikan scheduling
3. **Payment**: Gunakan Wise/PayPal untuk deposit (credit card kadang reject)
4. **Backup**: Selalu backup checkpoint ke cloud storage (GCS/S3)
5. **VPN**: Kadang butuh VPN jika koneksi ke provider tertentu lambat

## 📊 Estimasi Biaya Total Training

### DeepSeek-Coder-33B dengan QLoRA

**Dataset**: 10K samples (coding tasks)
**Config**: 
- 3 epochs
- Batch size: 2
- Gradient accumulation: 8
- Max length: 2048 tokens

| GPU | Training Time | Cost/Hour | Total Cost |
|-----|--------------|-----------|------------|
| RTX 4090 | 10 jam | $0.50 | **$5** |
| A100 40GB | 6 jam | $1.20 | **$7.20** |
| A100 80GB | 4 jam | $1.60 | **$6.40** |

**Rekomendasi**: RTX 4090 di Vast.ai Singapore = **$5 per training run**

## 🔗 Useful Links

- **Vast.ai**: https://vast.ai
- **TensorDock**: https://tensordock.com
- **Jarvis Labs**: https://jarvislabs.ai
- **GPU Price Comparison**: https://cloud-gpus.com

---

**Updated**: 3 Februari 2026
**Region Focus**: Indonesia & Southeast Asia
