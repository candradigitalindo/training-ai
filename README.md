# AI Coding Assistant

> 🚀 **Fine-tune Large Language Models untuk Coding dengan QLoRA + RAG** - Efficient, Scalable, Production-Ready

AI Assistant berbasis Language Model untuk membantu dalam programming dan pengembangan kode.

**Repository:** https://github.com/candradigitalindo/training-ai.git

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.1+-red.svg)](https://pytorch.org/)
[![Transformers](https://img.shields.io/badge/🤗%20Transformers-4.36+-yellow.svg)](https://huggingface.co/docs/transformers)
[![PEFT](https://img.shields.io/badge/PEFT-LoRA%20%26%20QLoRA-green.svg)](https://github.com/huggingface/peft)

## 📊 Project Status

**✅ Status:** PRODUCTION READY  
**🐛 Critical Errors:** 0  
**📦 Total Files:** 50+ (30 Python, 20 Docs)  
**📝 Lines of Code:** 15,000+  
**🧪 Test Coverage:** Core components tested  

**Last Updated:** 3 Februari 2026

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for detailed health check.

---

### 💡 Mengapa QLoRA?

| Model | Method | GPU Memory | Training Time | Quality |
|-------|--------|-----------|---------------|---------|
| CodeLlama-7B | Full Fine-tuning | ~80GB 🔴 | 24h | 100% |
| CodeLlama-7B | LoRA | ~40GB 🟠 | 12h | 95% |
| **CodeLlama-7B** | **QLoRA** | **~12GB** ✅ | **8h** | **94%** |
| **CodeLlama-34B** | **QLoRA** | **~24GB** ✅ | **16h** | **96%** |

🎯 **Fine-tune model 34B di GPU consumer dengan quality hampir sama dengan full fine-tuning!**

## 🎯 Fitur Utama

- **Code Generation**: Generate kode dari deskripsi natural language
- **Code Review**: Review kode dan berikan saran perbaikan
- **Code Explanation**: Jelaskan kode dengan detail
- **QLoRA Fine-tuning**: Efficient fine-tuning dengan 4-bit quantization + LoRA
  - Fine-tune model 7B dengan GPU 12GB
  - Fine-tune model 34B dengan GPU 24GB
  - Memory efficient tanpa mengorbankan quality
- **Knowledge Distillation**: Training dengan teacher-student learning
- **RunPod Integration**: Support untuk training di RunPod GPU cloud
- **REST API**: API server untuk inference
- **Modular & Scalable**: Arsitektur yang clean dan mudah dikembangkan

## 📁 Struktur Project

```
model-ai/
├── src/
│   ├── models/           # Model architecture dan wrapper
│   │   ├── model.py      # CodingAssistantModel class
│   │   └── teacher_student.py  # Teacher-student learning
│   ├── training/         # Training pipeline
│   │   ├── trainer.py    # Training logic
│   │   └── runpod_integration.py  # RunPod integration
│   ├── api/              # API server
│   │   ├── server.py     # FastAPI server
│   │   └── client.py     # API client
│   ├── utils/            # Utilities
│   │   ├── config.py     # Configuration management
│   │   ├── logger.py     # Logging setup
│   │   └── data_utils.py # Data processing
│   └── data/             # Dataset storage
├── configs/              # Configuration files
│   └── config.yaml       # Main configuration
├── scripts/              # Executable scripts
│   ├── train.py          # Training script
│   ├── inference.py      # Inference script
│   ├── run_server.py     # API server launcher
│   └── create_sample_data.py  # Dataset creation
├── checkpoints/          # Model checkpoints
├── logs/                 # Log files
├── tests/                # Unit tests
├── requirements.txt      # Python dependencies
└── README.md            # Dokumentasi ini
```

## 🚀 Quick Start

### Option 1: Full Production Deployment (Recommended)

**Complete guide from GitHub to Production:**

👉 **[PRODUCTION DEPLOYMENT GUIDE](docs/PRODUCTION_DEPLOYMENT.md)** - Step-by-step: GitHub → Vast.ai → SSH → Training → Production

**Quick Reference:**
👉 **[DEPLOYMENT QUICK REF](DEPLOYMENT_QUICKREF.md)** - TL;DR command cheatsheet

**Timeline:** ~8 hours total | **Cost:** ~$4-5

---

### Option 2: Local Development (Quick Test)

#### 1. Setup Environment

```bash
# Clone repository
cd /path/to/model-ai

# Install dependencies
pip install -r requirements.txt

# Copy dan edit file environment
cp .env.example .env
# Edit .env dengan API keys dan konfigurasi Anda
```

### 2. Konfigurasi

Edit `configs/config.yaml` untuk menyesuaikan:
- Model yang digunakan (base model dan teacher model)
- Hyperparameter training
- API settings
- RunPod configuration

### 3. Buat Sample Dataset

```bash
python scripts/create_sample_data.py
```

### 4. Training

#### Training Lokal (tanpa teacher model)

```bash
python scripts/train.py \
    --output_dir=./checkpoints/run1 \
    --use_teacher=False \
    --create_sample_data=True
```

#### Training dengan Knowledge Distillation

```bash
python scripts/train.py \
    --output_dir=./checkpoints/run1 \
    --use_teacher=True
```

#### Training di RunPod

```python
from src.training.runpod_integration import RunPodTrainingManager

manager = RunPodTrainingManager()
pod_id = manager.launch_training(
    training_script="./scripts/train.py",
    pod_name="ai-coding-training"
)
```

#### Training di Cloud GPU Asia (RECOMMENDED untuk Indonesia)

**Vast.ai** (Paling murah - $0.39-0.69/jam):
```bash
# 1. Rent RTX 4090 di Singapore: https://vast.ai
# 2. SSH ke instance
ssh -p <port> root@<vast-ip>

# 3. Setup environment
bash scripts/setup_vastai.sh

# 4. Training dalam tmux
tmux new -s training
python scripts/train.py --output_dir=./checkpoints/run1
```

**TensorDock** (Recommended - $0.69/jam):
```bash
# 1. Create instance: https://tensordock.com
# 2. Run setup
bash scripts/setup_tensordock.sh

# 3. Training
python scripts/train.py --output_dir=./checkpoints/run1
```

📖 **Detail lengkap**: [Cloud GPU Asia Guide](docs/CLOUD_GPU_ASIA.md)

### 5. Inference

#### Command Line

```bash
# Quick test
python scripts/inference.py \
    --prompt="Buatkan fungsi Python untuk binary search" \
    --model_path=./checkpoints/run1

# Interactive mode (REPL)
python scripts/coding_assistant_cli.py \
    --model_path=./checkpoints/run1 \
    --interactive
```

#### Python Script

```python
from src.models.model import CodingAssistantModel

# Load model
model = CodingAssistantModel.from_pretrained("./checkpoints/run1")

# Generate code
result = model.generate(
    prompt="Buatkan fungsi Python untuk quick sort",
    max_new_tokens=512,
    temperature=0.7
)

print(result)
```

### 6. API Server

#### Jalankan Server

```bash
python scripts/run_server.py --host=0.0.0.0 --port=8000
```

#### Gunakan API

```bash
# Generate code
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Buatkan REST API dengan Express.js"}'

# Code review
curl -X POST http://localhost:8000/code-review \
  -H "Content-Type: application/json" \
  -d '{"code": "def add(a,b): return a+b"}'
```

```python
from src.api.client import CodingAssistantClient

client = CodingAssistantClient("http://localhost:8000")

# Generate code
code = client.generate_code("Buatkan fungsi untuk merge sort")
print(code)

# Review code
review = client.review_code("""
def calculate(a, b):
    return a+b*2
""")
print(review)

# Explain code
explanation = client.explain_code("""
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
""")
print(explanation)
```

#### API Endpoints

- `GET /health` - Health check
- `POST /generate` - Generate code
- `POST /generate-stream` - Generate code dengan streaming
- `POST /code-review` - Review code
- `POST /explain-code` - Explain code

API documentation tersedia di `http://localhost:8000/docs`

## 📝 Konfigurasi Detail

### Model Configuration

```yaml
model:
  base_model: "codellama/CodeLlama-7b-Instruct-hf"
  teacher_model: "codellama/CodeLlama-34b-Instruct-hf"
  
  lora:
    r: 16                    # Rank untuk LoRA
    lora_alpha: 32           # Alpha parameter
    lora_dropout: 0.05       # Dropout rate
    target_modules:          # Modules untuk apply LoRA
      - q_proj
      - k_proj
      - v_proj
```

### Training Configuration

```yaml
training:
  num_epochs: 3
  per_device_train_batch_size: 4
  gradient_accumulation_steps: 4
  learning_rate: 2.0e-5
  
  # Knowledge Distillation
  distillation:
    enabled: true
    temperature: 2.0       # Temperature untuk softmax
    alpha: 0.5            # Balance CE loss dan distillation loss
```

### RunPod Configuration

```yaml
runpod:
  gpu_type: "NVIDIA A100 80GB"
  gpu_count: 1
  container_image: "runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel"
```

## 🏗️ Pengembangan

### Menambah Dataset Baru

1. Buat file JSON dengan format:

```json
[
  {
    "instruction": "Instruksi atau task",
    "input": "Input tambahan (opsional)",
    "output": "Expected output"
  }
]
```

2. Tambahkan ke `configs/config.yaml`:

```yaml
data:
  datasets:
    - name: "dataset_baru"
      path: "./src/data/dataset_baru.json"
      weight: 1.0
```

### Menambah Endpoint API Baru

1. Edit `src/api/server.py`
2. Tambahkan route baru:

```python
@app.post("/new-endpoint")
async def new_endpoint(request: GenerationRequest):
    # Implementation
    pass
```

### Custom Training Logic

Extend `CodingAssistantTrainer` class di `src/training/trainer.py`:

```python
class CustomTrainer(CodingAssistantTrainer):
    def custom_training_step(self):
        # Your custom logic
        pass
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_model.py

# With coverage
pytest --cov=src tests/
```

## 📊 Monitoring

### TensorBoard

```bash
tensorboard --logdir=./logs
```

### Weights & Biases

Set `WANDB_API_KEY` di `.env` file, training metrics akan otomatis di-log ke W&B.

## 🐛 Troubleshooting

### Out of Memory (OOM)

- Kurangi `per_device_train_batch_size`
- Tingkatkan `gradient_accumulation_steps`
- Enable `gradient_checkpointing`
- Gunakan quantization (4-bit atau 8-bit)

### Model Loading Error

- Pastikan HuggingFace token sudah diset
- Check koneksi internet untuk download model
- Verify model name di config

### RunPod Connection Error

- Verify `RUNPOD_API_KEY` di `.env`
- Check RunPod account balance
- Ensure GPU availability

## 🤖 Model Selection

### Recommended Models untuk Coding Assistant

| Use Case | Model | GPU Memory | Quality |
|----------|-------|-----------|---------|
| **Production** | DeepSeek-Coder-33B | 24GB | ⭐⭐⭐⭐⭐ |
| **All-rounder** | CodeLlama-34B | 24GB | ⭐⭐⭐⭐⭐ |
| **Balanced** | CodeLlama-13B | 16GB | ⭐⭐⭐⭐ |
| **Budget** | CodeLlama-7B | 12GB | ⭐⭐⭐ |

**👉 Lihat [Model Selection Guide](docs/MODEL_SELECTION.md) untuk rekomendasi lengkap!**

## 📚 Resources

### 🚀 Quick Start & Deployment
- **[PRODUCTION DEPLOYMENT](docs/PRODUCTION_DEPLOYMENT.md) - 📦 Complete guide: GitHub → Vast.ai → Production**
- **[PROJECT STATUS](PROJECT_STATUS.md) - 🔍 Complete health check & file inventory**
- **[HYBRID QUICKSTART](HYBRID_QUICKSTART.md) - ⚡ Quick start for hybrid training**

### 🧠 Training & Features
- **[RAG System](docs/RAG_SYSTEM.md) - 🧠 Model "belajar" dari codebase Anda (FREE, Instant!)**
- **[Expert Professional Training](docs/EXPERT_PROFESSIONAL_TRAINING.md) - 🎓 Training untuk Laravel, Go, Express, Vue, React, Flutter Expert**
- **[Training with Free API](docs/TRAINING_WITH_FREE_API.md) - 🎁 Generate dataset GRATIS dengan API (Gemini, Groq)**
- **[Multi-API Fallback](docs/MULTI_API_FALLBACK.md) - 🔄 Auto-fallback system untuk resilient dataset generation**
- **[Dataset Strategy Comparison](docs/DATASET_STRATEGY_COMPARISON.md) - 📊 Public vs API vs Hybrid**

### 💻 Usage & Infrastructure
- **[Using Model Guide](docs/USING_MODEL.md) - 🚀 Cara menggunakan model untuk coding**
- **[Inference on Normal PC](docs/INFERENCE_ON_NORMAL_PC.md) - 💻 Jalankan model di komputer biasa**
- **[Cloud GPU Asia](docs/CLOUD_GPU_ASIA.md) - ☁️ Cloud GPU options untuk Asia**
- **[TensorBoard Guide](docs/TENSORBOARD_GUIDE.md) - 📊 Monitoring training**
- [Model Selection Guide](docs/MODEL_SELECTION.md) - Pilih model terbaik untuk use case Anda
- **[Cloud GPU Asia Guide](docs/CLOUD_GPU_ASIA.md) - ⭐ GPU murah untuk Indonesia & Asia**
- **[TensorBoard Guide](docs/TENSORBOARD_GUIDE.md) - 🎨 Monitoring training dengan Web UI**
- [QLoRA Implementation Guide](docs/QLORA.md) - Dokumentasi lengkap QLoRA
- [QLoRA Paper](https://arxiv.org/abs/2305.14314) - Efficient Finetuning of Quantized LLMs
- [LoRA Paper](https://arxiv.org/abs/2106.09685) - Low-Rank Adaptation
- [DeepSeek-Coder](https://github.com/deepseek-ai/DeepSeek-Coder) - Best coding model
- [CodeLlama](https://ai.meta.com/blog/code-llama-large-language-model-coding/)
- [Hugging Face Transformers](https://huggingface.co/docs/transformers)

## 🤝 Contributing

Kontribusi sangat welcome! Silakan:

1. Fork repository
2. Buat feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push ke branch (`git push origin feature/AmazingFeature`)
5. Buat Pull Request

## 📄 License

Project ini untuk keperluan pembelajaran dan penelitian.

## 👤 Author

Candra Syahputra

## 🙏 Acknowledgments

- Meta AI untuk CodeLlama
- Hugging Face untuk Transformers library
- RunPod untuk GPU cloud infrastructure
