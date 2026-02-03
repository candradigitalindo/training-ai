"""
Utilitas logging untuk aplikasi
"""
import sys
from loguru import logger
from pathlib import Path


def setup_logger(
    log_file: str = "./logs/app.log",
    level: str = "INFO",
    rotation: str = "500 MB",
    retention: str = "10 days"
):
    """
    Setup logger dengan konfigurasi custom
    
    Args:
        log_file: Path ke file log
        level: Level logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        rotation: Rotasi file log
        retention: Lama penyimpanan log
    """
    # Buat direktori logs jika belum ada
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    # Remove default handler
    logger.remove()
    
    # Console handler dengan warna
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True
    )
    
    # File handler
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=level,
        rotation=rotation,
        retention=retention,
        compression="zip"
    )
    
    return logger


# Default logger instance
log = setup_logger()
