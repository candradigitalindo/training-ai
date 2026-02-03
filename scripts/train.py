#!/usr/bin/env python3
"""
Script untuk training AI Coding Assistant
Usage: python scripts/train.py [OPTIONS]
"""
import fire
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.training.trainer import CodingAssistantTrainer, tokenize_dataset
from src.utils.data_utils import DataProcessor
from src.utils.logger import log
from src.utils.config import get_config


def train(
    output_dir: str = "./checkpoints",
    use_teacher: bool = False,
    create_sample_data: bool = False,
    resume_from_checkpoint: str = None
):
    """
    Train AI Coding Assistant model
    
    Args:
        output_dir: Direktori untuk menyimpan checkpoints
        use_teacher: Apakah menggunakan teacher model untuk distillation
        create_sample_data: Apakah membuat sample dataset
        resume_from_checkpoint: Path ke checkpoint untuk resume training
    """
    log.info("=" * 50)
    log.info("AI Coding Assistant Training")
    log.info("=" * 50)
    
    config = get_config()
    
    # Create sample data jika diminta
    if create_sample_data:
        log.info("Membuat sample dataset...")
        processor = DataProcessor()
        processor.create_sample_dataset("./data/train.json")
        log.info("Sample dataset dibuat di ./data/train.json")
    
    # Prepare dataset
    log.info("Menyiapkan dataset...")
    processor = DataProcessor(
        max_length=config.get('data.max_length', 2048),
        seed=config.get('data.seed', 42)
    )
    
    # Check apakah ada dataset
    data_sources = config.get('data.datasets', [])
    if not data_sources:
        # Fallback ke data/train.json jika tidak ada config
        import os
        if os.path.exists('./data/train.json'):
            log.info("Menggunakan ./data/train.json sebagai dataset")
            data_sources = [{'path': './data/train.json', 'weight': 1.0}]
        else:
            raise FileNotFoundError(
                "Tidak ada dataset! Jalankan dengan --create_sample_data=True "
                "atau siapkan dataset di ./data/train.json"
            )
    
    dataset = processor.prepare_dataset(
        data_sources=data_sources,
        train_split=config.get('data.train_split', 0.9),
        shuffle=config.get('data.shuffle', True)
    )
    
    # Initialize trainer
    log.info("Inisialisasi trainer...")
    trainer = CodingAssistantTrainer(
        output_dir=output_dir,
        use_teacher=use_teacher
    )
    
    # Setup model
    trainer.setup_model()
    
    # Tokenize dataset
    log.info("Tokenizing dataset...")
    tokenized_dataset = tokenize_dataset(
        dataset,
        trainer.tokenizer,
        max_length=config.get('data.max_length', 2048)
    )
    
    # Train
    log.info("Memulai training...")
    trainer.train(
        train_dataset=tokenized_dataset["train"],
        eval_dataset=tokenized_dataset["validation"],
        resume_from_checkpoint=resume_from_checkpoint
    )
    
    log.info("Training selesai!")


if __name__ == "__main__":
    fire.Fire(train)
