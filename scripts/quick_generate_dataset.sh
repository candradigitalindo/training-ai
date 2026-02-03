#!/bin/bash
# Quick start: Generate dataset dengan Gemini (FREE & UNLIMITED)

echo "🎓 AI Coding Assistant - Dataset Generator"
echo "=========================================="
echo ""

# Check for API key
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ GOOGLE_API_KEY not set!"
    echo ""
    echo "Get FREE API key:"
    echo "1. Go to: https://ai.google.dev"
    echo "2. Click 'Get API Key'"
    echo "3. Create key (it's FREE!)"
    echo "4. Run: export GOOGLE_API_KEY='your-key-here'"
    echo ""
    echo "Alternative FREE providers:"
    echo "  - Groq: https://console.groq.com (Super fast!)"
    echo "  - OpenAI: $5 free credit"
    echo "  - Anthropic Claude: $5 free credit"
    echo ""
    exit 1
fi

echo "✅ API key found!"
echo ""

# Ask for number of samples
read -p "How many samples to generate? (default: 100): " NUM_SAMPLES
NUM_SAMPLES=${NUM_SAMPLES:-100}

echo ""
echo "Starting dataset generation..."
echo "  Provider: Gemini Pro (FREE)"
echo "  Samples: $NUM_SAMPLES"
echo "  Rate: 60 requests/minute"
echo "  Estimated time: ~$((NUM_SAMPLES / 60)) minutes"
echo ""

# Generate
python scripts/generate_dataset_from_api.py \
    --provider=gemini \
    --num_samples=$NUM_SAMPLES \
    --output_file=data/generated_dataset.json

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Success! Dataset generated at: data/generated_dataset.json"
    echo ""
    read -p "Start training now? (y/n): " START_TRAINING
    
    if [ "$START_TRAINING" = "y" ]; then
        echo ""
        echo "Note: Training requires RTX 4090 or A100 GPU"
        echo "If you don't have GPU, rent from Vast.ai ($0.50/hour)"
        echo ""
        read -p "Continue with training? (y/n): " CONFIRM
        
        if [ "$CONFIRM" = "y" ]; then
            python scripts/train.py \
                --data_path=data/generated_dataset.json \
                --output_dir=./checkpoints/api-distilled
        fi
    fi
fi
