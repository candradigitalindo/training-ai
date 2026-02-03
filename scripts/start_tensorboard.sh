#!/bin/bash
# Start TensorBoard web server
# Usage: bash scripts/start_tensorboard.sh [logdir] [port]

LOGDIR=${1:-"./logs"}
PORT=${2:-6006}

echo "🎨 Starting TensorBoard Web UI"
echo "======================================"
echo "Log directory: $LOGDIR"
echo "Port: $PORT"
echo "======================================"
echo ""

# Check if logdir exists
if [ ! -d "$LOGDIR" ]; then
    echo "⚠️  Log directory tidak ditemukan: $LOGDIR"
    echo "Creating directory..."
    mkdir -p "$LOGDIR"
fi

# Check if tensorboard is installed
if ! command -v tensorboard &> /dev/null; then
    echo "❌ TensorBoard tidak terinstall!"
    echo "Install dengan: pip install tensorboard"
    exit 1
fi

echo "✅ Starting TensorBoard server..."
echo ""
echo "🌐 Open in browser:"
echo "   http://localhost:$PORT"
echo ""
echo "📱 Remote access (via SSH tunnel):"
echo "   ssh -L $PORT:localhost:$PORT user@remote-host"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start TensorBoard
tensorboard --logdir="$LOGDIR" --port="$PORT" --host=0.0.0.0 --reload_interval=5

# Note:
# --host=0.0.0.0 : Allow access from any network interface
# --reload_interval=5 : Refresh every 5 seconds
# --bind_all : Bind to all network interfaces (alternative to --host)
