#!/usr/bin/env python3
"""
Script untuk menjalankan API server
Usage: python scripts/run_server.py
"""
import fire
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.server import start_server


def run(
    host: str = "0.0.0.0",
    port: int = 8000,
    reload: bool = False
):
    """
    Jalankan API server
    
    Args:
        host: Host address
        port: Port number
        reload: Auto-reload on code changes (untuk development)
    """
    start_server(host=host, port=port, reload=reload)


if __name__ == "__main__":
    fire.Fire(run)
