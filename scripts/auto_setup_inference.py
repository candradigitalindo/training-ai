#!/usr/bin/env python3
"""
Auto-detect best inference setup untuk hardware Anda
Usage: python scripts/auto_setup_inference.py
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def get_ram_size():
    """Get total RAM in GB"""
    try:
        import psutil
        return psutil.virtual_memory().total / (1024**3)
    except ImportError:
        return None


def get_gpu_info():
    """Get GPU information"""
    try:
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            gpus = []
            for line in lines:
                parts = line.split(', ')
                if len(parts) >= 2:
                    name = parts[0]
                    vram = int(parts[1].split()[0])  # MB
                    gpus.append({'name': name, 'vram_gb': vram / 1024})
            return gpus
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    return None


def get_cpu_info():
    """Get CPU information"""
    try:
        import psutil
        cpu_count = psutil.cpu_count(logical=True)
        cpu_freq = psutil.cpu_freq()
        return {
            'cores': cpu_count,
            'freq_ghz': cpu_freq.max / 1000 if cpu_freq else None
        }
    except ImportError:
        return None


def recommend_setup(gpus, ram_gb, cpu_info):
    """Recommend best setup based on hardware"""
    
    recommendations = []
    
    # Check GPU
    if gpus and len(gpus) > 0:
        gpu = gpus[0]  # Use first GPU
        vram = gpu['vram_gb']
        
        if vram >= 24:
            recommendations.append({
                'name': 'GPU Power User',
                'setup': 'Consumer GPU (No Quantization)',
                'speed': '⚡⚡⚡⚡⚡ 1-2 seconds',
                'command': 'python scripts/coding_assistant_cli.py --interactive',
                'score': 100,
                'vram_usage': f'~22GB / {vram:.0f}GB'
            })
        elif vram >= 12:
            recommendations.append({
                'name': 'GPU Standard',
                'setup': 'Consumer GPU (4-bit Quantization)',
                'speed': '⚡⚡⚡⚡ 2-5 seconds',
                'command': 'python scripts/coding_assistant_cli.py --interactive',
                'score': 90,
                'vram_usage': f'~10GB / {vram:.0f}GB'
            })
        elif vram >= 8:
            recommendations.append({
                'name': 'GPU Budget',
                'setup': 'Consumer GPU (4-bit Quantization, Optimized)',
                'speed': '⚡⚡⚡ 3-7 seconds',
                'command': 'python scripts/coding_assistant_cli.py --interactive --load_in_4bit=true',
                'score': 75,
                'vram_usage': f'~8GB / {vram:.0f}GB'
            })
        else:
            recommendations.append({
                'name': 'GPU Too Small',
                'setup': 'GPU VRAM insufficient, fallback to CPU',
                'speed': '⚡⚡ 10-30 seconds',
                'command': 'python scripts/coding_assistant_cli.py --device=cpu --interactive',
                'score': 40,
                'vram_usage': 'N/A (using CPU)'
            })
    
    # Check CPU + RAM (always add as alternative)
    if ram_gb and ram_gb >= 32:
        recommendations.append({
            'name': 'CPU High RAM',
            'setup': 'CPU-only with sufficient RAM',
            'speed': '⚡⚡ 10-20 seconds',
            'command': 'python scripts/coding_assistant_cli.py --device=cpu --interactive',
            'score': 60,
            'ram_usage': f'~28GB / {ram_gb:.0f}GB'
        })
    elif ram_gb and ram_gb >= 16:
        recommendations.append({
            'name': 'CPU Standard RAM',
            'setup': 'CPU-only (might swap to disk)',
            'speed': '⚡ 15-30 seconds',
            'command': 'python scripts/coding_assistant_cli.py --device=cpu --low_cpu_mem_usage=true --interactive',
            'score': 50,
            'ram_usage': f'~28GB / {ram_gb:.0f}GB (may use swap)'
        })
    else:
        recommendations.append({
            'name': 'Low RAM',
            'setup': 'Insufficient RAM for local inference',
            'speed': '❌ Not recommended',
            'command': 'Consider cloud inference or upgrading RAM',
            'score': 10,
            'ram_usage': f'Need 32GB+ (have {ram_gb:.0f}GB)'
        })
    
    # Sort by score
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    return recommendations


def main():
    """Main function"""
    
    print("="*70)
    print("🔍 Auto-Detecting Hardware for AI Model Inference")
    print("="*70)
    print("")
    
    # Detect hardware
    print("📊 Detecting hardware...")
    print("")
    
    # GPU
    gpus = get_gpu_info()
    if gpus:
        for i, gpu in enumerate(gpus):
            print(f"✅ GPU {i}: {gpu['name']} ({gpu['vram_gb']:.1f}GB VRAM)")
    else:
        print("❌ No NVIDIA GPU detected")
    
    # RAM
    ram_gb = get_ram_size()
    if ram_gb:
        print(f"✅ RAM: {ram_gb:.1f}GB")
    else:
        print("⚠️ Could not detect RAM (install psutil)")
    
    # CPU
    cpu_info = get_cpu_info()
    if cpu_info:
        print(f"✅ CPU: {cpu_info['cores']} cores", end='')
        if cpu_info['freq_ghz']:
            print(f" @ {cpu_info['freq_ghz']:.1f}GHz")
        else:
            print("")
    else:
        print("⚠️ Could not detect CPU info")
    
    # OS
    print(f"✅ OS: {platform.system()} {platform.release()}")
    
    print("")
    print("="*70)
    
    # Get recommendations
    recommendations = recommend_setup(gpus, ram_gb, cpu_info)
    
    if not recommendations:
        print("❌ Could not determine hardware setup")
        return
    
    # Show best recommendation
    best = recommendations[0]
    
    print("🎯 RECOMMENDED SETUP")
    print("="*70)
    print(f"Setup: {best['setup']}")
    print(f"Speed: {best['speed']}")
    if 'vram_usage' in best:
        print(f"VRAM: {best['vram_usage']}")
    if 'ram_usage' in best:
        print(f"RAM: {best['ram_usage']}")
    print("")
    print("🚀 Run this command:")
    print(f"   {best['command']}")
    print("")
    
    # Show alternatives
    if len(recommendations) > 1:
        print("📋 Alternative options:")
        print("-"*70)
        for i, rec in enumerate(recommendations[1:], 1):
            print(f"{i}. {rec['name']}")
            print(f"   Speed: {rec['speed']}")
            print(f"   Command: {rec['command']}")
            print("")
    
    print("="*70)
    
    # Ask to run
    try:
        response = input("\n Would you like to start the coding assistant now? [y/n]: ").strip().lower()
        
        if response == 'y' or response == 'yes':
            print("\n🚀 Starting coding assistant...\n")
            os.system(best['command'])
        else:
            print("\n👋 Run the command above when ready!")
    
    except KeyboardInterrupt:
        print("\n\n👋 Cancelled")


if __name__ == "__main__":
    main()
