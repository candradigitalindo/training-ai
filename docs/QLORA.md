# QLoRA Implementation Guide

## Apa itu QLoRA?

**QLoRA (Quantized Low-Rank Adaptation)** adalah teknik efisien untuk fine-tuning Large Language Models yang menggabungkan:

1. **4-bit NormalFloat (NF4) Quantization** - Mengurangi memory footprint model
2. **Double Quantization** - Quantization pada quantization constants
3. **LoRA Adapters** - Low-rank matrices untuk efficient fine-tuning
4. **Paged Optimizers** - Menggunakan CPU RAM sebagai backup untuk GPU memory

## Keuntungan QLoRA

✅ **Memory Efficient**: Fine-tune model 65B dengan GPU 24GB  
✅ **Quality Preserved**: Performance hampir sama dengan full fine-tuning  
✅ **Fast Training**: Lebih cepat dari full fine-tuning  
✅ **Cost Effective**: Bisa menggunakan GPU consumer-grade  

### Perbandingan Memory Usage

| Method | Model Size | GPU Memory Required |
|--------|-----------|---------------------|
| Full Fine-tuning | 7B | ~80GB |
| LoRA | 7B | ~40GB |
| **QLoRA** | **7B** | **~12GB** |
| **QLoRA** | **34B** | **~24GB** |

## Implementation di Project Ini

### 1. 4-bit Quantization

```yaml
# configs/config.yaml
model:
  quantization:
    load_in_4bit: true                      # Enable 4-bit quantization
    bnb_4bit_compute_dtype: "bfloat16"     # Compute dalam bfloat16
    bnb_4bit_use_double_quant: true        # Double quantization
    bnb_4bit_quant_type: "nf4"             # NormalFloat 4-bit
```

**Penjelasan:**
- `load_in_4bit: true` - Model weights disimpan dalam 4-bit
- `bnb_4bit_compute_dtype: bfloat16` - Computation tetap dalam precision tinggi
- `bnb_4bit_use_double_quant: true` - Mengquantize quantization constants (extra saving)
- `bnb_4bit_quant_type: nf4` - Menggunakan NormalFloat 4-bit (optimal untuk normally distributed weights)

### 2. LoRA Configuration

```yaml
# configs/config.yaml
model:
  lora:
    r: 16                    # Rank (ukuran bottleneck)
    lora_alpha: 32           # Scaling factor (biasanya 2*r)
    lora_dropout: 0.05       # Dropout untuk regularization
    target_modules:          # Modules yang akan di-adapt
      - q_proj               # Query projection
      - k_proj               # Key projection
      - v_proj               # Value projection
      - o_proj               # Output projection
      - gate_proj            # Gate (untuk LLaMA/CodeLLaMA)
      - up_proj              # Up projection (MLP)
      - down_proj            # Down projection (MLP)
    bias: "none"
    task_type: "CAUSAL_LM"
```

**Penjelasan:**
- `r: 16` - Rank matrices (higher = more capacity, more memory)
- `lora_alpha: 32` - Scaling factor untuk stabilitas training
- Target semua attention dan MLP layers untuk hasil optimal

### 3. Paged Optimizer

```yaml
# configs/config.yaml
training:
  optim: "paged_adamw_8bit"  # 8-bit paged AdamW optimizer
  bf16: true                  # BFloat16 training
  gradient_checkpointing: true # Trade computation for memory
```

**Penjelasan:**
- `paged_adamw_8bit` - Optimizer states disimpan dalam 8-bit dengan CPU paging
- `bf16: true` - Training dalam BFloat16 (lebih stabil dari FP16)
- `gradient_checkpointing` - Recompute gradients saat backward (save memory)

### 4. Code Implementation

```python
# src/models/model.py - _load_model()

# Setup 4-bit quantization
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4"
)

# Load model dengan quantization
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    quantization_config=bnb_config,
    device_map="auto",
    torch_dtype=torch.bfloat16
)
```

```python
# src/models/model.py - _apply_lora()

# Prepare model untuk k-bit training (CRITICAL untuk QLoRA!)
model = prepare_model_for_kbit_training(model)

# Apply LoRA
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", ...],
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora_config)
```

## Memory Breakdown

### QLoRA untuk CodeLlama-7B

```
Base Model (4-bit):        ~3.5 GB
LoRA Adapters:            ~0.1 GB
Optimizer States (8-bit): ~4.0 GB
Gradients:                ~2.0 GB
Activations (batch=4):    ~3.0 GB
--------------------------------
Total:                    ~12.6 GB ✅ Fit di GPU 16GB!
```

### QLoRA untuk CodeLlama-34B

```
Base Model (4-bit):        ~17 GB
LoRA Adapters:            ~0.3 GB
Optimizer States (8-bit): ~10 GB
Gradients:                ~5 GB
Activations (batch=2):    ~5 GB
--------------------------------
Total:                    ~37 GB
Dengan gradient_checkpointing: ~24 GB ✅ Fit di GPU A100 40GB!
```

## Usage Examples

### Training dengan QLoRA

```bash
# Default settings sudah menggunakan QLoRA
python scripts/train.py \
    --output_dir=./checkpoints/qlora-run1 \
    --use_teacher=False
```

### Customize QLoRA Parameters

```python
# Custom LoRA rank untuk more/less capacity
from src.models.model import CodingAssistantModel

model = CodingAssistantModel(
    load_in_4bit=True,  # QLoRA
    use_lora=True
)

# Model sudah otomatis menggunakan settings dari config.yaml
```

### Untuk Model Lebih Besar (34B, 70B)

```yaml
# configs/config.yaml - adjust untuk bigger models
training:
  per_device_train_batch_size: 1    # Reduce batch size
  gradient_accumulation_steps: 16   # Increase accumulation
  gradient_checkpointing: true      # MUST enable
  
model:
  lora:
    r: 8                             # Reduce rank jika perlu
```

## Advanced: Merge LoRA untuk Inference

Setelah training, merge LoRA weights ke base model untuk inference yang lebih cepat:

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM

# Load base model
base_model = AutoModelForCausalLM.from_pretrained("codellama/CodeLlama-7b-Instruct-hf")

# Load LoRA adapters
model = PeftModel.from_pretrained(base_model, "./checkpoints/run1/final_model")

# Merge!
merged_model = model.merge_and_unload()

# Save merged model
merged_model.save_pretrained("./models/merged-model")
```

## Tips untuk Optimal QLoRA Training

### 1. Tuning LoRA Rank

```yaml
# Low rank (r=8): Faster, less memory, lower quality
# Medium rank (r=16): Good balance ✅ RECOMMENDED
# High rank (r=32): Better quality, more memory
```

### 2. Target Modules Selection

```yaml
# Minimal (fastest): ["q_proj", "v_proj"]
# Standard (balanced): ["q_proj", "k_proj", "v_proj", "o_proj"]
# Full (best quality): all attention + MLP layers ✅ CURRENT SETTING
```

### 3. Batch Size Optimization

```python
# Formula: effective_batch_size = batch_size * accumulation_steps * num_gpus
# Target: 32-64 untuk optimal training

# Example untuk GPU 16GB:
per_device_train_batch_size: 2
gradient_accumulation_steps: 16
# Effective batch size = 2 * 16 = 32 ✅
```

### 4. Learning Rate

```yaml
# QLoRA biasanya butuh learning rate lebih tinggi dari full fine-tuning
learning_rate: 2e-4  # Good starting point untuk QLoRA
# vs
learning_rate: 1e-5  # Full fine-tuning
```

## Troubleshooting

### OOM (Out of Memory) Errors

```yaml
# Solution 1: Reduce batch size
per_device_train_batch_size: 1

# Solution 2: Enable gradient checkpointing
gradient_checkpointing: true

# Solution 3: Reduce sequence length
max_length: 1024  # Instead of 2048

# Solution 4: Reduce LoRA rank
lora.r: 8  # Instead of 16

# Solution 5: Use int8 instead of 4bit (counterintuitive but sometimes more stable)
load_in_4bit: false
load_in_8bit: true
```

### Slow Training

```yaml
# Enable these optimizations:
bf16: true                    # Faster than fp16 on modern GPUs
torch_compile: true           # PyTorch 2.0 compilation (if supported)
dataloader_num_workers: 4     # Parallel data loading
```

### Poor Quality Results

```yaml
# Increase model capacity:
lora.r: 32                    # Higher rank
lora.lora_alpha: 64           # Scale with rank

# Train longer:
num_epochs: 5                 # Instead of 3

# Better learning rate:
learning_rate: 1e-4           # Experiment with values
warmup_ratio: 0.05            # More warmup
```

## References

- **QLoRA Paper**: [Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314)
- **LoRA Paper**: [Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)
- **Hugging Face PEFT**: [Parameter-Efficient Fine-Tuning](https://huggingface.co/docs/peft)
- **BitsAndBytes**: [8-bit & 4-bit Optimizers](https://github.com/TimDettmers/bitsandbytes)

## Conclusion

QLoRA implementation di project ini sudah **production-ready** dan mengikuti best practices:

✅ NF4 quantization dengan double quantization  
✅ Optimal LoRA configuration (r=16, all modules)  
✅ Paged 8-bit optimizer  
✅ BFloat16 mixed precision  
✅ Gradient checkpointing  
✅ Automatic device mapping  

Anda bisa langsung menggunakan untuk fine-tune model hingga 34B parameter di GPU consumer-grade! 🚀
