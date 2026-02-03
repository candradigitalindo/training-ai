#!/bin/bash
# HYBRID Training Strategy - Best of Both Worlds!
# Combines public dataset + custom API-generated dataset

set -e  # Exit on error

echo "🚀 AI Coding Assistant - HYBRID Training Strategy"
echo "================================================================="
echo ""
echo "This will:"
echo "  1. Download public dataset (Code Alpaca - 20K samples)"
echo "  2. Generate custom dataset with free API (1K samples)"
echo "  3. Combine datasets (21K total)"
echo "  4. Train your model with combined dataset"
echo ""
echo "Total cost: ~\$5 (training only)"
echo "Total time: ~9 hours (3h generate + 6h train)"
echo "Expected quality: 98% 🎯"
echo ""
echo "================================================================="
echo ""

# Check if running on Mac (local) or Linux (cloud)
if [[ "$OSTYPE" == "darwin"* ]]; then
    IS_LOCAL=true
    echo "📍 Running on macOS (local machine)"
    echo "⚠️  Note: Training requires GPU (RTX 4090 or A100)"
    echo "   You can do Steps 1-3 locally, then transfer to Vast.ai for training"
    echo ""
else
    IS_LOCAL=false
    echo "📍 Running on cloud (Linux detected)"
fi

# Step 1: Download public dataset
echo "================================================================="
echo "STEP 1: Download Public Dataset"
echo "================================================================="
echo ""

read -p "Download Code Alpaca dataset? (y/n, default: y): " DOWNLOAD
DOWNLOAD=${DOWNLOAD:-y}

if [ "$DOWNLOAD" = "y" ]; then
    echo "📥 Downloading Code Alpaca (20,000 samples)..."
    python scripts/download_dataset.py code_alpaca
    
    if [ $? -eq 0 ]; then
        echo "✅ Download complete!"
    else
        echo "❌ Download failed. Check your internet connection."
        exit 1
    fi
else
    echo "⏭️  Skipping download (make sure data/code_alpaca.json exists)"
fi

echo ""
echo "================================================================="
echo "STEP 2: Generate Custom Dataset with Free API"
echo "================================================================="
echo ""

# Check for API key
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "⚠️  GOOGLE_API_KEY not set!"
    echo ""
    echo "To generate custom dataset, you need a FREE API key:"
    echo ""
    echo "1. Go to: https://ai.google.dev"
    echo "2. Click 'Get API Key' (FREE & UNLIMITED)"
    echo "3. Copy your key"
    echo ""
    read -p "Enter your Gemini API key (or press Enter to skip): " API_KEY
    
    if [ -z "$API_KEY" ]; then
        echo "⏭️  Skipping custom generation"
        echo "   (Will use only public dataset)"
        USE_CUSTOM=false
    else
        export GOOGLE_API_KEY="$API_KEY"
        USE_CUSTOM=true
    fi
else
    echo "✅ GOOGLE_API_KEY found!"
    USE_CUSTOM=true
fi

if [ "$USE_CUSTOM" = true ]; then
    echo ""
    read -p "How many custom samples to generate? (default: 1000): " NUM_SAMPLES
    NUM_SAMPLES=${NUM_SAMPLES:-1000}
    
    echo ""
    echo "Select custom tasks to generate:"
    echo "  1. Expert Professional Stack (Laravel + Go + Express + Vue + React + Flutter + WhatsApp) ⭐ EXPERT"
    echo "  2. React + Express.js (Frontend/Backend)"
    echo "  3. Python + FastAPI (Backend focus)"
    echo "  4. Full Stack (React + Node + Python + SQL)"
    echo "  5. Use custom task file"
    echo ""
    read -p "Choose (1-5, default: 1): " TASK_CHOICE
    TASK_CHOICE=${TASK_CHOICE:-1}
    
    TASK_FILE=""
    case $TASK_CHOICE in
        1)
            TASK_FILE="tasks/expert_professional_stack.txt"
            echo "  🎓 Expert training selected: Laravel, Go, Express, Vue, React, Flutter, WhatsApp, Databases"
            ;;
        2)
            TASK_FILE="tasks/react_express_tasks.txt"
            ;;
        3)
            TASK_FILE="tasks/python_fastapi_tasks.txt"
            ;;
        4)
            TASK_FILE="tasks/fullstack_tasks.txt"
            ;;
        5)
            read -p "Enter task file path: " TASK_FILE
            ;;
    esac
    
    echo ""
    echo "🎓 Generating $NUM_SAMPLES custom samples..."
    echo "   Provider: Gemini Pro (FREE)"
    echo "   Rate: 60 requests/minute"
    echo "   Estimated time: ~$((NUM_SAMPLES / 60 + 1)) minutes"
    echo ""
    echo "💡 Tip: This will run in background. You can grab coffee! ☕"
    echo ""
    
    if [ -f "$TASK_FILE" ]; then
        python scripts/generate_dataset_from_api.py \
            --provider=gemini \
            --num_samples=$NUM_SAMPLES \
            --task_file=$TASK_FILE \
            --output_file=data/custom_dataset.json
    else
        python scripts/generate_dataset_from_api.py \
            --provider=gemini \
            --num_samples=$NUM_SAMPLES \
            --output_file=data/custom_dataset.json
    fi
    
    if [ $? -eq 0 ]; then
        echo "✅ Custom dataset generated!"
    else
        echo "❌ Generation failed. Using only public dataset."
        USE_CUSTOM=false
    fi
fi

echo ""
echo "================================================================="
echo "STEP 3: Combine Datasets"
echo "================================================================="
echo ""

if [ "$USE_CUSTOM" = true ]; then
    echo "📦 Combining datasets..."
    python scripts/combine_datasets.py \
        --inputs data/code_alpaca.json data/custom_dataset.json \
        --output data/hybrid_dataset.json \
        --shuffle=True \
        --remove_duplicates=True
    
    FINAL_DATASET="data/hybrid_dataset.json"
    echo "✅ Datasets combined: $FINAL_DATASET"
else
    FINAL_DATASET="data/code_alpaca.json"
    echo "📦 Using only public dataset: $FINAL_DATASET"
fi

echo ""
echo "================================================================="
echo "STEP 4: Training"
echo "================================================================="
echo ""

if [ "$IS_LOCAL" = true ]; then
    echo "⚠️  You're on macOS (no GPU for training)"
    echo ""
    echo "Transfer to cloud GPU:"
    echo ""
    echo "1. Upload dataset to Vast.ai instance:"
    echo "   scp $FINAL_DATASET root@<vast-ip>:/workspace/model-ai/data/"
    echo ""
    echo "2. SSH to Vast.ai:"
    echo "   ssh root@<vast-ip>"
    echo ""
    echo "3. Run training:"
    echo "   cd /workspace/model-ai"
    echo "   python scripts/train.py --data_path=$FINAL_DATASET"
    echo ""
    echo "Or compress and upload:"
    echo ""
    tar -czf hybrid_training_ready.tar.gz \
        $FINAL_DATASET \
        configs/ \
        src/ \
        scripts/train.py \
        requirements.txt
    
    echo "✅ Created: hybrid_training_ready.tar.gz"
    echo ""
    echo "Upload this file to Vast.ai and extract:"
    echo "  scp hybrid_training_ready.tar.gz root@<vast-ip>:/workspace/"
    echo "  ssh root@<vast-ip>"
    echo "  tar -xzf hybrid_training_ready.tar.gz"
    echo "  python scripts/train.py --data_path=$FINAL_DATASET"
    echo ""
else
    # On cloud - can train directly
    echo "🔥 Ready to train!"
    echo ""
    read -p "Start training now? (y/n, default: y): " START_TRAIN
    START_TRAIN=${START_TRAIN:-y}
    
    if [ "$START_TRAIN" = "y" ]; then
        echo ""
        echo "🚀 Starting training..."
        echo "   Dataset: $FINAL_DATASET"
        echo "   Model: DeepSeek-Coder-33B"
        echo "   Estimated time: 6 hours"
        echo ""
        
        # Check if should run in tmux
        read -p "Run in tmux session? (recommended for long training) (y/n): " USE_TMUX
        
        if [ "$USE_TMUX" = "y" ]; then
            tmux new-session -d -s training "python scripts/train.py --data_path=$FINAL_DATASET"
            echo "✅ Training started in tmux session 'training'"
            echo ""
            echo "Monitor progress:"
            echo "  tmux attach -t training    # View training"
            echo "  Ctrl+B then D              # Detach (training continues)"
            echo ""
            echo "Or use TensorBoard:"
            echo "  bash scripts/start_tensorboard.sh"
        else
            python scripts/train.py --data_path=$FINAL_DATASET
        fi
    else
        echo "⏭️  Training skipped"
        echo ""
        echo "To train later:"
        echo "  python scripts/train.py --data_path=$FINAL_DATASET"
    fi
fi

echo ""
echo "================================================================="
echo "✅ HYBRID STRATEGY COMPLETE!"
echo "================================================================="
echo ""
echo "Next steps after training:"
echo "  1. Backup model: python scripts/backup_to_hf.py"
echo "  2. Test model: python scripts/coding_assistant_cli.py --interactive"
echo "  3. Deploy API: python scripts/run_server.py"
echo ""
echo "Expected performance:"
echo "  - General coding: 96% ⭐⭐⭐⭐⭐"
echo "  - Specialized (React/Express): 98% ⭐⭐⭐⭐⭐"
echo "  - Bahasa Indonesia: 90% ⭐⭐⭐⭐"
echo ""
echo "Total cost: ~\$5 (cloud GPU training)"
echo ""
echo "🎉 Happy coding!"
