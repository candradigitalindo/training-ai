#!/bin/bash
# Setup script untuk training di Vast.ai instance
# Jalankan script ini setelah SSH ke Vast.ai instance

set -e

echo "🚀 Setting up AI Coding Assistant di Vast.ai..."

# 1. Update system
echo "📦 Updating system packages..."
apt-get update
apt-get install -y git vim tmux htop nvtop

# 2. Verify GPU
echo "🎮 Checking GPU..."
nvidia-smi

# 3. Install Python dependencies
echo "🐍 Installing Python packages..."
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt

# 4. Login ke HuggingFace
echo "🤗 HuggingFace Login..."
echo "Jalankan: huggingface-cli login"
echo "Paste your token dari: https://huggingface.co/settings/tokens"

# 5. Setup environment
echo "⚙️ Setting up environment..."
cp .env.example .env
echo "Edit .env file dengan: vim .env"

# 6. Verify setup
echo "✅ Verifying QLoRA setup..."
python scripts/verify_qlora.py

echo ""
echo "======================================"
echo "✨ Setup selesai!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. huggingface-cli login"
echo "2. Edit .env jika perlu: vim .env"
echo "3. Prepare dataset di data/train.json"
echo "4. Start training:"
echo "   tmux new -s training"
echo "   python scripts/train.py --output_dir=./checkpoints/run1"
echo "   # Press Ctrl+B then D to detach"
echo ""
echo "Monitor training:"
echo "   tmux attach -t training"
echo "   # atau"
echo "   watch -n 1 nvidia-smi"
echo ""
