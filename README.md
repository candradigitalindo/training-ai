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

## Deployment ke Vast.ai (produksi)
Dokumentasi ini fokus pada setup sekali untuk lingkungan produksi di Vast.ai.

### 1) Upload project
- Upload repo ini ke instance Vast.ai (Git clone atau upload zip).
- Pastikan direktori kerja mengarah ke root project ini.

### 2) Buat virtual environment
- `python -m venv .venv`
- `source .venv/bin/activate`

### 3) Buat file .env
Buat file `.env` di root project (contoh di [.env.example](.env.example)).

Minimal isi:
- `TRAINING_LOG_DIR=outputs/qlora-deepseek-33b/logs`
- `WANDB_PROJECT=qlora-training` (opsional)
- `WANDB_ENTITY=<nama-entity>` (opsional)
- `WANDB_RUN_ID=<run-id>` (opsional)

### 4) Install semua dependensi
- `pip install -r requirements.txt`

### 5) Jalankan UI (opsional, untuk monitoring)
- `uvicorn app.main:app --host 0.0.0.0 --port 8000`

### 6) Crawl docs → dataset
Saat ini proses crawl dijalankan melalui CLI (belum ada tombol di UI).

1. Crawl dokumen:
   - `python rag/crawl.py`
2. Build dataset dari hasil crawl:
   - `python rag/build_dataset.py`

Output:
- `rag/data/docs.jsonl` (hasil crawl)
- `data/train.jsonl` (dataset training)

### 7) Training QLoRA hingga selesai
Jalankan training:
- `python training/qlora_train.py`

Log training:
- TensorBoard: `outputs/qlora-deepseek-33b/logs`
- W&B (jika env diset): tampil di UI training

### 8) Adapter aktif (lama/baru)
Adapter disimpan di:
- `outputs/qlora-deepseek-33b/adapters/<nama_adapter>`

Pilih adapter aktif:
- UI: halaman Training Info → dropdown Adapter
- atau env: `ACTIVE_ADAPTER=<nama_adapter>`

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
