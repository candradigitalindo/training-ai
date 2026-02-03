# Panduan Lengkap AI Coding Assistant

## Daftar Isi

1. [Pengenalan](#pengenalan)
2. [Konsep Utama](#konsep-utama)
3. [Arsitektur System](#arsitektur-system)
4. [Setup dan Instalasi](#setup-dan-instalasi)
5. [Training](#training)
6. [Deployment](#deployment)
7. [Best Practices](#best-practices)

## Pengenalan

AI Coding Assistant adalah sistem berbasis Large Language Model (LLM) yang didesain untuk membantu developer dalam berbagai task programming:

- **Code Generation**: Menghasilkan kode dari deskripsi natural language
- **Code Review**: Menganalisis kode dan memberikan saran perbaikan
- **Code Explanation**: Menjelaskan kode dengan bahasa yang mudah dipahami
- **Debugging**: Membantu menemukan dan memperbaiki bug

### Keunggulan

1. **Efficient Fine-tuning dengan LoRA**
   - Mengurangi parameter yang perlu di-train hingga <1%
   - Memory efficient - bisa training model besar di GPU consumer
   - Faster training time

2. **Knowledge Distillation**
   - Menggunakan model besar (teacher) untuk melatih model kecil (student)
   - Model student lebih cepat untuk inference
   - Mempertahankan kualitas dari model teacher

3. **Modular Architecture**
   - Clean separation of concerns
   - Mudah untuk extend dan customize
   - Test-friendly

## Konsep Utama

### LoRA (Low-Rank Adaptation)

LoRA adalah teknik untuk efficient fine-tuning LLM dengan:

- **Freezing** original model weights
- **Adding** small trainable matrices (low-rank decomposition)
- **Training** hanya adapter weights

Keuntungan:
- Drastically reduced trainable parameters
- Faster training
- Less memory usage
- Multiple adapters untuk different tasks

### Knowledge Distillation

Proses transfer knowledge dari model besar (teacher) ke model kecil (student):

1. **Teacher Model**: Model besar dengan performance tinggi
2. **Student Model**: Model kecil yang lebih efficient
3. **Soft Labels**: Probability distribution dari teacher
4. **Combined Loss**: 
   - Cross-Entropy loss (hard labels)
   - KL Divergence loss (soft labels)

Formula:
```
L_total = α * L_distillation + (1-α) * L_cross_entropy
```

### Quantization

Mengurangi precision dari weights untuk memory efficiency:

- **4-bit Quantization**: Reduce model size hingga 4x
- **Mixed Precision**: bfloat16 untuk computation
- **QLoRA**: Combine quantization dengan LoRA

## Arsitektur System

### High-Level Architecture

```
┌─────────────────┐
│   User Input    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   API Server    │ ◄─── FastAPI
│   (REST API)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Model Wrapper  │ ◄─── CodingAssistantModel
│   (Inference)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Base Model +   │ ◄─── CodeLlama + LoRA
│  LoRA Adapters  │
└─────────────────┘
```

### Training Pipeline

```
┌──────────────┐
│   Dataset    │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│  Data Processor  │ ◄─── Tokenization, Formatting
└──────┬───────────┘
       │
       ▼
┌──────────────────────────┐
│   Training Loop          │
│  ┌────────────────────┐  │
│  │ Student Model      │  │
│  │ (forward pass)     │  │
│  └─────────┬──────────┘  │
│            │              │
│  ┌─────────▼──────────┐  │
│  │ Teacher Model      │  │ ◄─── Optional
│  │ (soft labels)      │  │
│  └─────────┬──────────┘  │
│            │              │
│  ┌─────────▼──────────┐  │
│  │ Loss Calculation   │  │
│  │ (CE + KL Div)      │  │
│  └─────────┬──────────┘  │
│            │              │
│  ┌─────────▼──────────┐  │
│  │ Optimizer Step     │  │
│  └────────────────────┘  │
└──────────────────────────┘
```

## Setup dan Instalasi

### Prerequisites

- Python 3.10+
- CUDA 11.8+ (untuk GPU training)
- 16GB+ RAM (32GB+ recommended)
- GPU dengan 8GB+ VRAM (A100 recommended untuk model besar)

### Installation Steps

1. **Clone dan Setup Environment**

```bash
cd model-ai
python -m venv venv
source venv/bin/activate  # Linux/Mac
# atau
venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

2. **Setup API Keys**

```bash
cp .env.example .env
```

Edit `.env`:
```bash
# Hugging Face Token (untuk download model)
HF_TOKEN=hf_xxxxxxxxxxxxx

# RunPod API Key (untuk cloud training)
RUNPOD_API_KEY=xxxxxxxxxxxxx

# Weights & Biases (untuk monitoring)
WANDB_API_KEY=xxxxxxxxxxxxx
WANDB_PROJECT=ai-coding-assistant
```

3. **Verify Installation**

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "from transformers import AutoTokenizer; print('Transformers OK')"
```

## Training

### Prepare Dataset

Dataset harus dalam format JSON:

```json
[
  {
    "instruction": "Buatkan fungsi untuk sorting array",
    "input": "",
    "output": "def bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        for j in range(0, n-i-1):\n            if arr[j] > arr[j+1]:\n                arr[j], arr[j+1] = arr[j+1], arr[j]\n    return arr"
  }
]
```

### Local Training

#### 1. Basic Training (tanpa distillation)

```bash
python scripts/train.py \
    --output_dir=./checkpoints/experiment1 \
    --use_teacher=False \
    --create_sample_data=True
```

#### 2. Training dengan Knowledge Distillation

```bash
python scripts/train.py \
    --output_dir=./checkpoints/experiment2 \
    --use_teacher=True
```

Parameters yang bisa di-customize di `configs/config.yaml`:

```yaml
training:
  num_epochs: 3                       # Jumlah epoch
  per_device_train_batch_size: 4      # Batch size per GPU
  gradient_accumulation_steps: 4      # Accumulate gradients
  learning_rate: 2.0e-5              # Learning rate
  
  # Distillation settings
  distillation:
    enabled: true
    temperature: 2.0    # Higher = softer distribution
    alpha: 0.5         # 0.5 = equal weight CE dan distill loss
```

### Cloud Training (RunPod)

#### Setup RunPod Pod

```python
from src.training.runpod_integration import RunPodTrainingManager

manager = RunPodTrainingManager()

# Launch training
pod_id = manager.launch_training(
    training_script="./scripts/train.py",
    pod_name="ai-coding-training-v1",
    wait_for_completion=False
)

print(f"Training launched on pod: {pod_id}")
```

#### Monitor Training

```python
# Check pod status
status = manager.client.get_pod_status(pod_id)
print(f"GPU Utilization: {status['runtime']['gpus'][0]['gpuUtilPercent']}%")

# Download checkpoint setelah training
manager.download_checkpoint(
    pod_id=pod_id,
    remote_path="/workspace/checkpoints/final_model",
    local_path="./checkpoints/from_runpod"
)
```

### Resume Training

Jika training terinterupsi:

```bash
python scripts/train.py \
    --output_dir=./checkpoints/experiment1 \
    --resume_from_checkpoint=./checkpoints/experiment1/checkpoint-500
```

## Deployment

### 1. Local API Server

```bash
# Development mode (auto-reload)
python scripts/run_server.py --reload=True

# Production mode
python scripts/run_server.py --host=0.0.0.0 --port=8000
```

### 2. Docker Deployment

```dockerfile
# Dockerfile
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "scripts/run_server.py", "--host=0.0.0.0", "--port=8000"]
```

Build dan run:
```bash
docker build -t ai-coding-assistant .
docker run -p 8000:8000 --gpus all ai-coding-assistant
```

### 3. Production Deployment (dengan Nginx)

```nginx
# nginx.conf
upstream api_server {
    server localhost:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://api_server;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Best Practices

### 1. Dataset Preparation

- **Quality over Quantity**: 1000 high-quality samples > 10000 noisy samples
- **Diverse Examples**: Cover berbagai programming tasks
- **Clean Code**: Ensure output code follows best practices
- **Documentation**: Include docstrings dan comments
- **Error Handling**: Include examples dengan proper error handling

### 2. Training

- **Start Small**: Test dengan small dataset dulu
- **Monitor Metrics**: Watch training/validation loss
- **Early Stopping**: Stop jika validation loss meningkat
- **Experiment Tracking**: Gunakan W&B untuk track experiments
- **Checkpoint Regularly**: Save checkpoints every N steps

### 3. Inference Optimization

- **Quantization**: Gunakan 4-bit/8-bit untuk production
- **Batch Processing**: Process multiple requests together
- **Caching**: Cache common queries
- **GPU Warming**: Keep model loaded di memory

### 4. Code Quality

- **Type Hints**: Gunakan type hints di semua function
- **Docstrings**: Document semua public functions
- **Error Handling**: Handle edge cases properly
- **Logging**: Log important events
- **Testing**: Write unit tests untuk critical functions

### 5. Security

- **API Authentication**: Implement API key authentication
- **Rate Limiting**: Prevent abuse
- **Input Validation**: Validate dan sanitize inputs
- **Error Messages**: Don't expose internal details
- **HTTPS**: Use HTTPS di production

## Troubleshooting Guide

### Problem: CUDA Out of Memory

**Solution:**
```yaml
# Reduce batch size
per_device_train_batch_size: 2

# Increase gradient accumulation
gradient_accumulation_steps: 8

# Enable gradient checkpointing
gradient_checkpointing: true

# Use smaller model atau more aggressive quantization
```

### Problem: Poor Generation Quality

**Causes & Solutions:**

1. **Insufficient Training**
   - Train lebih lama (more epochs)
   - Check training loss convergence

2. **Bad Hyperparameters**
   - Tune temperature (lower = more deterministic)
   - Adjust top_p dan top_k
   - Modify repetition_penalty

3. **Low Quality Dataset**
   - Review dan clean dataset
   - Add more diverse examples

### Problem: Slow Inference

**Solutions:**

1. **Model Optimization**
   ```python
   # Use 4-bit quantization
   model = CodingAssistantModel(load_in_4bit=True)
   ```

2. **Reduce Max Tokens**
   ```python
   result = model.generate(prompt, max_new_tokens=256)  # Instead of 512
   ```

3. **Use Smaller Model**
   - Switch to CodeLlama-7b instead of 34b

## Monitoring dan Maintenance

### Metrics to Track

1. **Training Metrics**
   - Training loss
   - Validation loss
   - Learning rate
   - GPU utilization
   - Training time per epoch

2. **Inference Metrics**
   - Latency (p50, p95, p99)
   - Throughput (requests/second)
   - GPU memory usage
   - Error rate

3. **Quality Metrics**
   - Code correctness (unit tests pass rate)
   - User satisfaction (feedback)
   - Code quality (linting score)

### Logging

```python
from src.utils.logger import log

# Log levels
log.debug("Detailed information")
log.info("General information")
log.warning("Warning messages")
log.error("Error messages")
log.critical("Critical errors")
```

### Alerting

Setup alerts untuk:
- High error rate (>5%)
- High latency (>5s p95)
- Low GPU utilization (<50%)
- Disk space low
- API rate limit exceeded

## Kesimpulan

Sistem AI Coding Assistant ini dirancang untuk:

✅ **Mudah dikembangkan** - Modular architecture  
✅ **Code yang clean** - Best practices, type hints, documentation  
✅ **Scalable** - Dari local development hingga production  
✅ **Efficient** - LoRA, quantization, knowledge distillation  
✅ **Production-ready** - API server, monitoring, error handling

Untuk pertanyaan atau issue, silakan buat issue di repository atau hubungi maintainer.

**Happy Coding! 🚀**
