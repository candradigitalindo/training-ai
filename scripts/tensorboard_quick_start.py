#!/usr/bin/env python3
"""
Quick start TensorBoard dengan auto-detect setup
Usage: python scripts/tensorboard_quick_start.py
"""
import os
import sys
import subprocess
from pathlib import Path


def find_log_directories():
    """Find all potential log directories"""
    log_dirs = []
    
    # Check common locations
    locations = ['./logs', './runs', './tensorboard', './checkpoints']
    
    for loc in locations:
        if os.path.exists(loc):
            # Check if it contains event files
            for root, dirs, files in os.walk(loc):
                for file in files:
                    if file.startswith('events.out.tfevents'):
                        log_dirs.append(root)
                        break
    
    return list(set(log_dirs))  # Remove duplicates


def start_tensorboard(logdir='./logs', port=6006):
    """Start TensorBoard server"""
    
    print("🎨 TensorBoard Quick Start")
    print("="*60)
    
    # Check if logdir exists
    if not os.path.exists(logdir):
        print(f"⚠️  Creating log directory: {logdir}")
        os.makedirs(logdir, exist_ok=True)
    
    # Find existing logs
    log_dirs = find_log_directories()
    
    if log_dirs:
        print(f"✅ Found {len(log_dirs)} log director(y/ies):")
        for i, d in enumerate(log_dirs, 1):
            print(f"   {i}. {d}")
        
        if len(log_dirs) == 1:
            logdir = log_dirs[0]
            print(f"\n📁 Using: {logdir}")
        else:
            print(f"\n📁 Using root: {logdir}")
            print("   (Will show all runs)")
    else:
        print("ℹ️  No existing logs found")
        print(f"📁 Will monitor: {logdir}")
        print("   (Logs will appear when training starts)")
    
    print("")
    print("🌐 Starting TensorBoard on:")
    print(f"   http://localhost:{port}")
    print("")
    print("📊 Features:")
    print("   - Real-time training metrics")
    print("   - Loss curves & learning rate")
    print("   - Model graph visualization")
    print("   - Hyperparameter comparison")
    print("")
    print("💡 Tips:")
    print("   - Refresh browser if metrics don't appear")
    print("   - Use smoothing slider to reduce noise")
    print("   - Click on runs to compare")
    print("")
    print("Press Ctrl+C to stop")
    print("="*60)
    print("")
    
    # Check if tensorboard is installed
    try:
        subprocess.run(['tensorboard', '--version'], 
                      capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ TensorBoard tidak terinstall!")
        print("Install dengan: pip install tensorboard")
        sys.exit(1)
    
    # Start TensorBoard
    try:
        subprocess.run([
            'tensorboard',
            '--logdir', logdir,
            '--port', str(port),
            '--host', '0.0.0.0',
            '--reload_interval', '5'
        ])
    except KeyboardInterrupt:
        print("\n\n👋 TensorBoard stopped")
        sys.exit(0)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Quick start TensorBoard')
    parser.add_argument('--logdir', default='./logs', help='Log directory')
    parser.add_argument('--port', type=int, default=6006, help='Port number')
    
    args = parser.parse_args()
    
    start_tensorboard(args.logdir, args.port)
