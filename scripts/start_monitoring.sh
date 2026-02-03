#!/bin/bash
# Quick monitoring setup untuk Vast.ai atau lokal
# Usage: bash scripts/start_monitoring.sh

echo "🔥 Starting AI Training Monitoring Dashboard"
echo ""

# Check if tmux is available
if ! command -v tmux &> /dev/null; then
    echo "❌ tmux tidak terinstall!"
    echo "Install: apt install tmux (Ubuntu) atau brew install tmux (macOS)"
    exit 1
fi

# Session name
SESSION="ai-monitor"

# Check if session already exists
tmux has-session -t $SESSION 2>/dev/null

if [ $? == 0 ]; then
    echo "⚠️  Session '$SESSION' sudah ada!"
    echo "Attach dengan: tmux attach -t $SESSION"
    exit 1
fi

# Create new session
tmux new-session -d -s $SESSION -n "Training"

# Window 1: Training logs
tmux send-keys -t $SESSION:0 "echo 'Waiting for training to start...'" C-m
tmux send-keys -t $SESSION:0 "tail -f logs/training.log 2>/dev/null || echo 'Log file belum ada'" C-m

# Split horizontal - GPU monitoring
tmux split-window -h -t $SESSION:0
tmux send-keys -t $SESSION:0.1 "watch -n 1 nvidia-smi" C-m

# Split the right pane vertical - Custom monitor
tmux split-window -v -t $SESSION:0.1
tmux send-keys -t $SESSION:0.2 "python scripts/monitor_training.py --checkpoint_dir=./checkpoints/run1" C-m

# Select first pane
tmux select-pane -t $SESSION:0.0

echo "✅ Monitoring dashboard started!"
echo ""
echo "Attach dengan: tmux attach -t $SESSION"
echo ""
echo "Tmux commands:"
echo "  Ctrl+B, arrow keys - Navigate antar pane"
echo "  Ctrl+B, D          - Detach (background)"
echo "  Ctrl+B, X          - Close pane"
echo "  Ctrl+C             - Exit monitoring"
echo ""
echo "Attaching in 2 seconds..."
sleep 2

tmux attach -t $SESSION
