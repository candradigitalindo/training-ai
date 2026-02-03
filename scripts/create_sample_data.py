#!/usr/bin/env python3
"""
Script untuk membuat sample dataset
Usage: python scripts/create_sample_data.py
"""
import fire
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.data_utils import DataProcessor
from src.utils.logger import log


def create_sample(
    output_path: str = "./src/data/code_instructions.json",
    num_samples: int = 100
):
    """
    Buat sample dataset untuk testing
    
    Args:
        output_path: Path untuk menyimpan dataset
        num_samples: Jumlah sample (placeholder, untuk future expansion)
    """
    log.info(f"Membuat sample dataset di {output_path}")
    
    processor = DataProcessor()
    processor.create_sample_dataset(output_path)
    
    log.info("Sample dataset berhasil dibuat!")


if __name__ == "__main__":
    fire.Fire(create_sample)
