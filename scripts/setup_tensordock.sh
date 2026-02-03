#!/bin/bash
# Setup script untuk training di TensorDock instance

set -e

echo "🚀 Setting up AI Coding Assistant di TensorDock..."

# 1. Check if running in TensorDock environment
if [ -f "/etc/tensordock-version" ]; then
    echo "✅ Running in TensorDock environment"
else
    echo "⚠️ Warning: Not detected as TensorDock environment"
fi

# 2. Update system
echo "📦 Updating system packages..."
sudo apt-get update
sudo apt-get install -y git vim tmux htop nvtop

# 3. Verify GPU
echo "🎮 Checking GPU..."
nvidia-smi

# 4. Setup conda environment (TensorDock usually has conda)
if command -v conda &> /dev/null; then
    echo "🐍 Setting up conda environment..."
    conda create -n coding-assistant python=3.10 -y
    conda activate coding-assistant
else
    echo "🐍 Conda not found, using system Python..."
fi

# 5. Install PyTorch with CUDA
echo "🔥 Installing PyTorch..."
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 6. Install other dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# 7. Login ke HuggingFace
echo "🤗 HuggingFace Login..."
echo "Run: huggingface-cli login"

# 8. Setup environment
echo "⚙️ Setting up environment..."
cp .env.example .env

# 9. Verify setup
echo "✅ Verifying QLoRA setup..."
python scripts/verify_qlora.py

echo ""
echo "======================================"
echo "✨ Setup selesai!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. huggingface-cli login"
echo "2. Prepare dataset: data/train.json & data/eval.json"
echo "3. Start training in tmux:"
echo "   tmux new -s train"
echo "   python scripts/train.py --output_dir=./checkpoints/run1"
echo ""
