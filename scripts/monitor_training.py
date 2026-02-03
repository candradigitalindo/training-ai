#!/usr/bin/env python3
"""
Real-time training monitor dengan dashboard terminal
Usage: python scripts/monitor_training.py --checkpoint_dir=./checkpoints/run1
"""
import fire
import os
import time
import json
from pathlib import Path
from datetime import datetime, timedelta


def get_latest_metrics(checkpoint_dir):
    """Get latest training metrics from checkpoint"""
    trainer_state_file = os.path.join(checkpoint_dir, "trainer_state.json")
    
    if not os.path.exists(trainer_state_file):
        return None
    
    with open(trainer_state_file, 'r') as f:
        state = json.load(f)
    
    return state


def get_gpu_stats():
    """Get GPU statistics"""
    try:
        import subprocess
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw',
             '--format=csv,noheader,nounits'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            gpus = []
            for line in lines:
                parts = line.split(', ')
                if len(parts) >= 7:
                    gpus.append({
                        'index': parts[0],
                        'name': parts[1],
                        'utilization': parts[2],
                        'memory_used': parts[3],
                        'memory_total': parts[4],
                        'temperature': parts[5],
                        'power': parts[6]
                    })
            return gpus
    except Exception as e:
        return None
    
    return None


def format_time(seconds):
    """Format seconds to human readable"""
    return str(timedelta(seconds=int(seconds)))


def print_dashboard(checkpoint_dir, refresh_interval=5):
    """Print monitoring dashboard"""
    
    print("\033[2J\033[H")  # Clear screen
    print("="*80)
    print("🔥 AI TRAINING MONITOR")
    print("="*80)
    print(f"Checkpoint: {checkpoint_dir}")
    print(f"Refresh: {refresh_interval}s (Ctrl+C to exit)")
    print("="*80)
    
    start_time = time.time()
    
    try:
        while True:
            # Clear screen and move to top
            print("\033[2J\033[H")
            
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            elapsed = time.time() - start_time
            
            print("="*80)
            print(f"🔥 AI TRAINING MONITOR - {current_time}")
            print("="*80)
            print(f"Monitoring: {checkpoint_dir}")
            print(f"Elapsed: {format_time(elapsed)}")
            print("")
            
            # Training metrics
            metrics = get_latest_metrics(checkpoint_dir)
            
            if metrics:
                print("📊 TRAINING PROGRESS")
                print("-"*80)
                
                log_history = metrics.get('log_history', [])
                if log_history:
                    latest = log_history[-1]
                    
                    epoch = latest.get('epoch', 0)
                    step = latest.get('step', 0)
                    total_steps = metrics.get('max_steps', 0)
                    
                    # Progress bar
                    if total_steps > 0:
                        progress = step / total_steps
                        bar_length = 50
                        filled = int(bar_length * progress)
                        bar = '█' * filled + '░' * (bar_length - filled)
                        print(f"Progress: [{bar}] {progress*100:.1f}%")
                        print(f"Step: {step:,}/{total_steps:,}")
                    
                    print(f"Epoch: {epoch:.2f}")
                    
                    if 'loss' in latest:
                        print(f"Loss: {latest['loss']:.4f}")
                    
                    if 'learning_rate' in latest:
                        print(f"Learning Rate: {latest['learning_rate']:.2e}")
                    
                    if 'eval_loss' in latest:
                        print(f"Eval Loss: {latest['eval_loss']:.4f}")
                    
                    # Estimate time remaining
                    if total_steps > 0 and step > 0:
                        steps_per_sec = step / elapsed
                        remaining_steps = total_steps - step
                        eta_seconds = remaining_steps / steps_per_sec if steps_per_sec > 0 else 0
                        print(f"Speed: {steps_per_sec:.2f} steps/sec")
                        print(f"ETA: {format_time(eta_seconds)}")
                
                print("")
            else:
                print("📊 TRAINING PROGRESS")
                print("-"*80)
                print("⚠️  No training state found yet. Waiting for training to start...")
                print("")
            
            # GPU stats
            gpus = get_gpu_stats()
            if gpus:
                print("🎮 GPU STATUS")
                print("-"*80)
                for gpu in gpus:
                    print(f"GPU {gpu['index']}: {gpu['name']}")
                    print(f"  Utilization: {gpu['utilization']}%")
                    print(f"  Memory: {gpu['memory_used']} / {gpu['memory_total']} MB " + 
                          f"({float(gpu['memory_used'])/float(gpu['memory_total'])*100:.1f}%)")
                    print(f"  Temperature: {gpu['temperature']}°C")
                    print(f"  Power: {gpu['power']} W")
                print("")
            
            # Checkpoints
            if os.path.exists(checkpoint_dir):
                checkpoints = []
                for item in os.listdir(checkpoint_dir):
                    if item.startswith('checkpoint-'):
                        checkpoints.append(item)
                
                if checkpoints:
                    print("💾 CHECKPOINTS")
                    print("-"*80)
                    checkpoints.sort()
                    print(f"Total: {len(checkpoints)}")
                    print(f"Latest: {checkpoints[-1]}")
                    print("")
            
            print("="*80)
            print(f"Last updated: {current_time} | Press Ctrl+C to exit")
            
            time.sleep(refresh_interval)
            
    except KeyboardInterrupt:
        print("\n\n👋 Monitoring stopped")


def monitor(
    checkpoint_dir: str = "./checkpoints/run1",
    refresh_interval: int = 5
):
    """
    Monitor training progress
    
    Args:
        checkpoint_dir: Path to checkpoint directory
        refresh_interval: Refresh interval in seconds
    """
    print_dashboard(checkpoint_dir, refresh_interval)


if __name__ == "__main__":
    fire.Fire(monitor)
