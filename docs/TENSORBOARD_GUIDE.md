# 🎨 TensorBoard Monitoring Guide

Panduan lengkap menggunakan TensorBoard untuk monitoring training AI model.

## 🚀 Quick Start

### 1. Start Training (Auto-enable TensorBoard)

```bash
# Training akan otomatis log ke TensorBoard
python scripts/train.py --output_dir=./checkpoints/run1
```

### 2. Start TensorBoard

**Option A: Script Otomatis (Recommended)**
```bash
python scripts/tensorboard_quick_start.py
```

**Option B: Manual**
```bash
bash scripts/start_tensorboard.sh
```

**Option C: Command Line**
```bash
tensorboard --logdir=./logs
```

### 3. Akses Web UI

Buka browser:
```
http://localhost:6006
```

## 📊 Fitur TensorBoard

### SCALARS Tab

Menampilkan metrics dalam bentuk grafik:

**Metrics yang tersedia:**
- `train/loss` - Training loss (harus turun)
- `train/learning_rate` - Learning rate schedule
- `eval/loss` - Validation loss (monitor overfitting)
- `train/epoch` - Current epoch
- `train/global_step` - Training steps

**Fitur interaktif:**
- 🔍 **Zoom**: Scroll pada grafik
- 🖱️ **Pan**: Drag grafik
- 📍 **Hover**: Lihat nilai exact
- 🎚️ **Smoothing**: Slider di kiri atas (0.0 - 0.99)
- 📥 **Download**: Button download SVG/PNG

### IMAGES Tab (Optional)

Jika enabled, menampilkan:
- Generated code samples
- Model predictions vs ground truth
- Attention visualizations

### GRAPHS Tab

Visualisasi arsitektur model:
- Layer connections
- Data flow
- Operation nodes

### DISTRIBUTIONS Tab

Histogram dari:
- Weights distribution
- Gradients distribution
- Activations
- Bias terms

### HPARAMS Tab

Compare hyperparameters across runs:
- Learning rate
- Batch size
- Model size
- Final metrics

## 🌐 Remote Access (Vast.ai/Cloud)

### Setup 1: SSH Tunnel (Recommended)

**Di komputer lokal:**
```bash
# Otomatis
bash scripts/start_tensorboard_tunnel.sh <vast-ip> <ssh-port>

# Manual
ssh -p <port> -L 6006:localhost:6006 root@<vast-ip>
```

**Di Vast.ai instance:**
```bash
tensorboard --logdir=./logs --host=0.0.0.0
```

**Akses:**
```
http://localhost:6006
```

### Setup 2: Public URL (TensorBoard.dev)

Upload ke cloud (gratis, public):
```bash
# Install plugin
pip install tensorboard-plugin-profile

# Upload
tensorboard dev upload --logdir=./logs \
  --name "DeepSeek Coding Training" \
  --description "Fine-tuning untuk coding assistant"

# Output: https://tensorboard.dev/experiment/XyZ123/
# Link bisa di-share ke siapa saja
```

**Delete setelah selesai:**
```bash
tensorboard dev delete --experiment_id XyZ123
```

## 📱 Multi-Run Comparison

Compare beberapa eksperimen sekaligus:

```bash
# Struktur logs:
logs/
├── run1_lr1e-4/
├── run2_lr5e-5/
└── run3_batch8/

# Start TensorBoard
tensorboard --logdir=./logs

# Di UI: Semua run akan muncul dengan warna berbeda
# Toggle visibility dengan checkbox
```

**Compare scenarios:**
- Different learning rates
- Different batch sizes
- With vs without distillation
- Different models (7B vs 33B)

## 🎯 Best Practices

### 1. Naming Runs

Gunakan nama yang deskriptif:
```python
# Dalam config atau CLI
output_dir = f"./checkpoints/deepseek-33b-lr{lr}-batch{batch}-{timestamp}"
```

### 2. Regular Checkpoints

Log metrics setiap N steps:
```yaml
# configs/config.yaml
training:
  logging_steps: 10
  eval_steps: 100
  save_steps: 500
```

### 3. Custom Scalars

Log metrics custom Anda:
```python
from torch.utils.tensorboard import SummaryWriter

writer = SummaryWriter('./logs')

# During training
writer.add_scalar('custom/gpu_memory', gpu_mem_used, step)
writer.add_scalar('custom/throughput', samples_per_sec, step)
```

### 4. Smoothing

Adjust smoothing untuk data noisy:
```
Smoothing = 0.0  → Raw data (noisy)
Smoothing = 0.6  → Default (balanced)
Smoothing = 0.9  → Very smooth
```

## 🔧 Troubleshooting

### "No dashboards are active"

**Penyebab:** Training belum log data atau logdir salah

**Solusi:**
```bash
# 1. Check logdir
ls -la logs/

# 2. Verify event files exist
find logs/ -name "events.out.tfevents.*"

# 3. Restart training dengan logging enabled
python scripts/train.py --output_dir=./checkpoints/run1
```

### Port sudah digunakan

**Error:** `Address already in use`

**Solusi:**
```bash
# Kill existing TensorBoard
pkill -f tensorboard

# Atau gunakan port lain
tensorboard --logdir=./logs --port=6007
```

### Grafik tidak update

**Solusi:**
```bash
# Refresh browser (F5)
# Atau restart dengan reload interval lebih cepat
tensorboard --logdir=./logs --reload_interval=1
```

### SSH Tunnel disconnect

**Solusi:**
```bash
# Gunakan autossh (auto-reconnect)
autossh -M 0 -p <port> -L 6006:localhost:6006 root@<vast-ip>

# Atau tambah keep-alive
ssh -p <port> -L 6006:localhost:6006 \
    -o ServerAliveInterval=60 \
    root@<vast-ip>
```

## 📊 Example Workflow

### Complete Monitoring Setup

```bash
# === TERMINAL 1: Training ===
tmux new -s training
python scripts/train.py --output_dir=./checkpoints/run1
# Ctrl+B, D

# === TERMINAL 2: TensorBoard ===
tmux new -s tensorboard
python scripts/tensorboard_quick_start.py
# Ctrl+B, D

# === TERMINAL 3: GPU Monitor ===
watch -n 1 nvidia-smi

# === BROWSER ===
# http://localhost:6006
```

### Remote Vast.ai Setup

```bash
# === LOKAL ===
ssh -p 41234 -L 6006:localhost:6006 root@123.45.67.89

# === VAST.AI ===
# Terminal 1
tmux new -s training
python scripts/train.py --output_dir=./checkpoints/run1

# Terminal 2
tmux new -s tb
tensorboard --logdir=./logs --host=0.0.0.0

# === BROWSER LOKAL ===
http://localhost:6006
```

## 🎨 TensorBoard UI Overview

```
┌────────────────────────────────────────────────────────┐
│ TensorBoard                            ⚙ Settings  ?  │
├────────────────────────────────────────────────────────┤
│                                                         │
│ [SCALARS] [IMAGES] [GRAPHS] [DISTRIBUTIONS] [HPARAMS] │
│                                                         │
│ ┌─ Runs ───────────────────────────────────────────┐  │
│ │ ☑ run1_deepseek_lr1e-4_20260203                  │  │
│ │ ☐ run2_deepseek_lr5e-5_20260203                  │  │
│ └──────────────────────────────────────────────────┘  │
│                                                         │
│ Smoothing: ────●──────────── 0.6                       │
│                                                         │
│ ┌─ train/loss ──────────────────────────────────────┐ │
│ │                                                    │ │
│ │ 1.5 ┐                                             │ │
│ │     │\                                            │ │
│ │ 1.0 │ \___                                        │ │
│ │     │     \____                                   │ │
│ │ 0.5 │          \______                            │ │
│ │     │                 \________                   │ │
│ │ 0.0 └─────────────────────────────────           │ │
│ │     0    500   1000  1500  2000  2500   steps    │ │
│ │                                                    │ │
│ │                                     [⬇ Download]  │ │
│ └────────────────────────────────────────────────────┘ │
│                                                         │
│ ┌─ eval/loss ───────────────────────────────────────┐ │
│ │ 0.8 ┐                                             │ │
│ │     │   •        •        •                       │ │
│ │ 0.6 │                              •              │ │
│ │     │                                      •      │ │
│ │ 0.4 └─────────────────────────────────           │ │
│ └────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────┘
```

## 🔗 Resources

- **Official Docs**: https://www.tensorflow.org/tensorboard
- **TensorBoard.dev**: https://tensorboard.dev
- **Plugin Gallery**: https://github.com/tensorflow/tensorboard/tree/master/tensorboard/plugins

## ✅ Checklist

Sebelum training, pastikan:

- [ ] TensorBoard terinstall: `pip install tensorboard`
- [ ] Logs directory ada: `mkdir -p logs`
- [ ] Port 6006 available
- [ ] Browser modern (Chrome/Firefox recommended)
- [ ] SSH tunnel setup (untuk remote)

---

**Updated**: 3 Februari 2026  
**Version**: 1.0
