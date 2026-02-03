# QLoRA Training UI (FastAPI MVC)

Aplikasi UI informasi pelatihan QLoRA berbasis FastAPI dengan struktur MVC.

## Struktur
- `app/controllers`: logika controller
- `app/models`: skema data (Pydantic)
- `app/services`: sumber data & business logic
- `app/routes`: routing HTTP
- `app/views`: template UI (Jinja2)
- `app/static`: aset statis (CSS)

## Menjalankan
1. Buat virtual environment
   - `python -m venv .venv`
   - `source .venv/bin/activate`
2. Install dependensi
   - `pip install -r requirements.txt`
3. Jalankan server
   - `uvicorn app.main:app --reload`
4. Buka
   - http://127.0.0.1:8000/

## Endpoints
- UI dashboard: `/`
- UI training info: `/training`
- API status: `/api/training/status`
- API dependencies: `/api/training/dependencies`
- API dependency check: `/api/training/dependencies/check`

## W&B Monitoring (paling umum untuk QLoRA)
Set environment variables berikut agar link run otomatis muncul di UI:
- `WANDB_ENTITY`
- `WANDB_PROJECT`
- `WANDB_RUN_ID`
- `WANDB_BASE_URL` (opsional, default https://wandb.ai)

## Training QLoRA (DeepSeek-Coder 33B Instruct)
Contoh dataset: [data/train.jsonl](data/train.jsonl)

Jalankan training:
- `TRAINING_LOG_DIR=outputs/qlora-deepseek-33b/logs` (agar UI membaca log)
- `python training/qlora_train.py`

Log akan muncul di `outputs/qlora-deepseek-33b/logs` (TensorBoard) dan W&B jika dikonfigurasi.

Gunakan `.env` (contoh: [.env.example](.env.example)) untuk menyimpan `TRAINING_LOG_DIR`.

## RAG Docs Resmi (Laravel/Vue/React/Flutter/Go/MikroTik/Express/TypeScript)
1) Edit sumber di [rag/sources.yaml](rag/sources.yaml)
2) Crawl docs: `python rag/crawl.py`
3) Build index: `python rag/index.py`
4) Query: `python rag/query.py`

## Catatan
Paket QLoRA (transformers, peft, bitsandbytes, accelerate, datasets) sudah disiapkan.
