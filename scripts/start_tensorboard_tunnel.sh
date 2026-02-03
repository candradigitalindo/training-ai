#!/bin/bash
# Start TensorBoard dengan SSH tunnel untuk Vast.ai
# Usage: bash scripts/start_tensorboard_tunnel.sh <vast-ip> <port>

if [ $# -lt 2 ]; then
    echo "Usage: bash scripts/start_tensorboard_tunnel.sh <vast-ip> <ssh-port>"
    echo ""
    echo "Example:"
    echo "  bash scripts/start_tensorboard_tunnel.sh 123.45.67.89 12345"
    echo ""
    exit 1
fi

VAST_IP=$1
SSH_PORT=$2
TB_PORT=6006

echo "🎨 TensorBoard Remote Access Setup"
echo "======================================"
echo "Remote host: $VAST_IP:$SSH_PORT"
echo "TensorBoard port: $TB_PORT"
echo "======================================"
echo ""
echo "📝 Instructions:"
echo ""
echo "1. Di Vast.ai instance, jalankan:"
echo "   tensorboard --logdir=./logs --host=0.0.0.0 --port=$TB_PORT"
echo ""
echo "2. Di terminal ini, tekan ENTER untuk membuat SSH tunnel..."
read -p "Press ENTER when TensorBoard is running on remote..."

echo ""
echo "🔌 Creating SSH tunnel..."
echo "   Local port $TB_PORT → Remote port $TB_PORT"
echo ""
echo "🌐 Access TensorBoard at:"
echo "   http://localhost:$TB_PORT"
echo ""
echo "Press Ctrl+C to close tunnel"
echo ""

# Create SSH tunnel
ssh -p $SSH_PORT -L $TB_PORT:localhost:$TB_PORT -N root@$VAST_IP

# -L : Local port forwarding
# -N : No remote command execution
# -p : SSH port
