# 🔄 Multi-API Strategy dengan Auto-Fallback

## 💡 Konsep: Resilient Dataset Generation

Script sekarang support **auto-fallback** - jika satu API fail/rate limit, otomatis switch ke API berikutnya!

### 🎯 Fallback Chain (Priority Order):

```
1. Public Dataset (Code Alpaca) ← PRIORITAS UTAMA (GRATIS & RELIABLE)
   ↓ (jika butuh custom)
2. Gemini Pro (Google) ← FREE & UNLIMITED ⭐⭐⭐⭐⭐
   ↓ (jika rate limit/fail)
3. Groq (Llama 3 70B) ← FREE & FAST ⭐⭐⭐⭐⭐
   ↓ (jika rate limit/fail)
4. Qwen3 Coder Plus ← Specialized untuk coding
   ↓ (jika rate limit/fail)
5. OpenAI (GPT-3.5) ← $5 credit
   ↓ (jika rate limit/fail)
6. Anthropic (Claude 3 Haiku) ← $5 credit (backup terakhir)
```

## 🚀 Usage

### Mode 1: AUTO (RECOMMENDED) ⭐

```bash
# Auto-fallback: coba semua API sampai berhasil
python scripts/generate_dataset_from_api.py \
  --provider=auto \
  --num_samples=1000 \
  --task_file=tasks/react_express_tasks.txt
```

**Keuntungan:**
- ✅ Tidak perlu khawatir rate limit
- ✅ Otomatis switch ke API lain jika fail
- ✅ Maximize free tier dari semua provider
- ✅ Resilient terhadap API downtime

**Example Flow:**
```
[1/1000] [gemini] Creating React component... ✅
[2/1000] [gemini] Express middleware... ✅
...
[500/1000] [gemini] API endpoint... ⚠️ Rate limit!
🔄 Switching to: groq
[501/1000] [groq] Database query... ✅
[502/1000] [groq] WebSocket server... ✅
...
```

### Mode 2: Specific Provider

```bash
# Gunakan provider tertentu saja (no fallback)
python scripts/generate_dataset_from_api.py \
  --provider=gemini \
  --num_samples=500
```

### Mode 3: Hybrid dengan Auto-Fallback

```bash
# Run hybrid script dengan auto-fallback
bash scripts/hybrid_training.sh

# Script akan otomatis gunakan auto mode!
```

## ⚙️ Setup Multi-API

### Step 1: Get API Keys (Semua GRATIS!)

```bash
# 1. Gemini Pro (UNLIMITED - Priority #1)
# https://ai.google.dev → Get API Key
export GOOGLE_API_KEY="your-key"

# 2. Groq (FREE - Priority #2)
# https://console.groq.com → API Keys
export GROQ_API_KEY="your-key"

# 3. Qwen3 Coder (Optional - untuk coding specialist)
# https://dashscope.console.aliyun.com
export QWEN_API_KEY="your-key"

# 4. OpenAI ($5 credit - backup)
export OPENAI_API_KEY="your-key"

# 5. Claude ($5 credit - backup terakhir)
export ANTHROPIC_API_KEY="your-key"
```

### Step 2: Configure

```bash
# Copy template
cp .env.example .env

# Edit .env dan isi API keys yang Anda punya
# (tidak perlu semua, minimal 2 sudah cukup untuk fallback)
```

### Step 3: Run!

```bash
python scripts/generate_dataset_from_api.py \
  --provider=auto \
  --num_samples=1000
```

## 📊 Output Example

```
================================================================
🎓 Generating Dataset
================================================================
Mode: AUTO (with fallback chain)
Providers: gemini → groq → qwen → gpt → claude
Current: gemini
Samples: 1000
Output: data/generated_dataset.json
================================================================

[1/1000] [gemini] Creating login form... ✅
[2/1000] [gemini] JWT middleware... ✅
[3/1000] [gemini] Database migration... ✅
...
[450/1000] [gemini] WebSocket server... ⚠️ Rate limit hit on gemini
  🔄 Switching to next provider...
✅ Switched to: groq
[451/1000] [groq] React component... ✅
[452/1000] [groq] API endpoint... ✅
...
  💾 Saved 460 samples | gemini: ✅450 ❌0 | groq: ✅10 ❌0
  ⏱️  Elapsed: 7.8m | ETA: 9.2m
...

================================================================
✅ Dataset Generation Complete!
================================================================
Samples: 1000/1000 (100.0%)
Output: data/generated_dataset.json
Time: 17.2 minutes
Avg: 1.0s per sample

Provider Statistics:
  gemini: 450 success, 0 fail (100.0% success rate)
  groq: 550 success, 0 fail (100.0% success rate)
================================================================
```

## 💡 Smart Fallback Features

### 1. Auto-Retry dengan Backoff
```python
# Jika error, retry 3x dengan increasing delay
# Attempt 1: wait 5s
# Attempt 2: wait 10s  
# Attempt 3: wait 15s
# Masih fail? → Switch provider
```

### 2. Rate Limit Detection
```python
# Detect rate limit errors:
# - "rate limit exceeded"
# - "quota exceeded"
# - "too many requests"
# - HTTP 429
# → Langsung switch provider (no retry)
```

### 3. Auth Error Detection
```python
# Detect auth errors:
# - "unauthorized"
# - "invalid api key"
# - HTTP 401/403
# → Skip provider, coba yang lain
```

### 4. Provider Statistics
```python
# Track per provider:
# - Success count
# - Fail count
# - Success rate
# → Optimize future runs
```

## 🎯 Best Practices

### Strategy 1: All Free Tier (RECOMMENDED)

```bash
# Setup 2-3 free APIs
export GOOGLE_API_KEY="..."
export GROQ_API_KEY="..."

# Generate dengan auto mode
python scripts/generate_dataset_from_api.py \
  --provider=auto \
  --num_samples=2000
  
# Result:
# - Gemini: 1000 samples (rate limit)
# - Groq: 1000 samples
# Total: 2000 samples, $0 cost! 🎉
```

### Strategy 2: Mix Free + Paid (Safety Net)

```bash
# Setup free + backup paid
export GOOGLE_API_KEY="..."
export GROQ_API_KEY="..."
export OPENAI_API_KEY="..."  # $5 credit as backup

# Generate
python scripts/generate_dataset_from_api.py \
  --provider=auto \
  --num_samples=3000

# Result:
# - Gemini: 1000 samples ($0)
# - Groq: 1000 samples ($0)
# - OpenAI: 1000 samples (~$2)
# Total: 3000 samples, $2 cost
```

### Strategy 3: Overnight Batch

```bash
# Generate large dataset overnight
nohup python scripts/generate_dataset_from_api.py \
  --provider=auto \
  --num_samples=5000 \
  --output_file=data/large_dataset.json \
  > generation.log 2>&1 &

# Check progress
tail -f generation.log

# Next morning: 5000 samples ready! ☕
```

## 🔧 Troubleshooting

### All APIs Failed?

```bash
# Check API keys
echo $GOOGLE_API_KEY
echo $GROQ_API_KEY

# Test individually
python scripts/generate_dataset_from_api.py \
  --provider=gemini \
  --num_samples=1

# Check logs for specific errors
```

### Rate Limits on All Providers?

```bash
# Increase delay
python scripts/generate_dataset_from_api.py \
  --provider=auto \
  --num_samples=500 \
  --delay=2.0  # 2 seconds per request

# Or run in batches
# Batch 1: 500 samples (morning)
# Wait 6 hours
# Batch 2: 500 samples (evening)
```

### Want More Control?

```bash
# Customize fallback order in script:
# Edit: scripts/generate_dataset_from_api.py
PROVIDER_CHAIN = [
    'gemini',    # Your preferred
    'groq',      # Backup 1
    'qwen',      # Backup 2
    # Remove providers you don't want
]
```

## 📈 Expected Performance

### With Auto-Fallback:

| Scenario | Success Rate | Avg Time/Sample | Total Time (1000) |
|----------|--------------|-----------------|-------------------|
| Single API (no fallback) | 60-80% | 1.5s | 25-30min |
| **Auto-fallback (2 APIs)** | **95-99%** ⭐ | **1.2s** | **~20min** |
| **Auto-fallback (3+ APIs)** | **99.9%** ⭐⭐⭐ | **1.0s** | **~17min** |

### Cost Breakdown (1000 samples):

| Providers Used | Cost | Reliability |
|----------------|------|-------------|
| Gemini only | $0 | 80% (rate limits) |
| Gemini + Groq | $0 | 95% ⭐ |
| **Gemini + Groq + Qwen** | **$0** | **99%** ⭐⭐⭐ |
| All (with OpenAI backup) | $0-2 | 99.9% ⭐⭐⭐⭐⭐ |

## 🎉 Benefits

1. **Resilience**: Tidak khawatir 1 API fail
2. **Cost Optimization**: Maximize free tier dulu
3. **Speed**: Auto-switch = no manual intervention
4. **Scale**: Bisa generate lebih banyak samples
5. **Reliability**: 99%+ success rate dengan 3+ APIs

---

**Ready?** Just run with `--provider=auto` and let the magic happen! 🚀

```bash
python scripts/generate_dataset_from_api.py --provider=auto --num_samples=1000
```
