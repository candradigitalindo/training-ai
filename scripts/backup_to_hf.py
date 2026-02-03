#!/usr/bin/env python3
"""
Script untuk auto-backup model checkpoint ke HuggingFace Hub
Usage: python scripts/backup_to_hf.py --checkpoint_dir=./checkpoints/run1 --repo_name=my-model
"""
import fire
import os
from pathlib import Path
from huggingface_hub import HfApi, create_repo, upload_folder
from src.utils.logger import log


def backup_checkpoint(
    checkpoint_dir: str,
    repo_name: str,
    private: bool = True,
    commit_message: str = None
):
    """
    Backup checkpoint ke HuggingFace Hub
    
    Args:
        checkpoint_dir: Path ke checkpoint directory
        repo_name: Nama repository di HuggingFace (format: username/model-name)
        private: Apakah repo private (default True)
        commit_message: Commit message (optional)
    """
    log.info(f"Backing up {checkpoint_dir} to HuggingFace Hub...")
    
    # Validate checkpoint exists
    if not os.path.exists(checkpoint_dir):
        raise FileNotFoundError(f"Checkpoint tidak ditemukan: {checkpoint_dir}")
    
    # Check required files
    required_files = ['config.json', 'adapter_config.json']  # Untuk LoRA
    for file in required_files:
        file_path = os.path.join(checkpoint_dir, file)
        if not os.path.exists(file_path):
            log.warning(f"File {file} tidak ditemukan, pastikan checkpoint valid")
    
    # Initialize HF API
    api = HfApi()
    
    # Get username from token
    try:
        user_info = api.whoami()
        username = user_info['name']
        log.info(f"Logged in sebagai: {username}")
    except Exception as e:
        log.error("Gagal mendapatkan user info. Pastikan sudah login dengan: huggingface-cli login")
        raise e
    
    # Create repo if not exists
    try:
        full_repo_name = repo_name if '/' in repo_name else f"{username}/{repo_name}"
        
        log.info(f"Membuat/mengecek repository: {full_repo_name}")
        create_repo(
            repo_id=full_repo_name,
            private=private,
            exist_ok=True,
            repo_type="model"
        )
        log.info(f"Repository ready: https://huggingface.co/{full_repo_name}")
    except Exception as e:
        log.error(f"Gagal membuat repository: {e}")
        raise e
    
    # Upload checkpoint
    try:
        if commit_message is None:
            # Auto-generate commit message
            checkpoint_name = os.path.basename(checkpoint_dir)
            commit_message = f"Upload checkpoint: {checkpoint_name}"
        
        log.info(f"Uploading checkpoint...")
        log.info("Ini mungkin memakan waktu beberapa menit tergantung ukuran model...")
        
        upload_folder(
            repo_id=full_repo_name,
            folder_path=checkpoint_dir,
            commit_message=commit_message,
            repo_type="model"
        )
        
        log.info("✅ Backup berhasil!")
        log.info(f"Model tersedia di: https://huggingface.co/{full_repo_name}")
        
        # Instructions untuk download
        log.info("\nCara download model:")
        log.info(f"  huggingface-cli download {full_repo_name} --local-dir ./models/{repo_name.split('/')[-1]}")
        
    except Exception as e:
        log.error(f"Gagal upload checkpoint: {e}")
        raise e


def backup_all_checkpoints(
    checkpoints_dir: str = "./checkpoints",
    repo_prefix: str = None,
    private: bool = True
):
    """
    Backup semua checkpoints di directory
    
    Args:
        checkpoints_dir: Directory berisi checkpoints
        repo_prefix: Prefix untuk nama repo (e.g., "username/model")
        private: Apakah repo private
    """
    log.info(f"Scanning checkpoints di {checkpoints_dir}...")
    
    if not os.path.exists(checkpoints_dir):
        log.error(f"Directory tidak ditemukan: {checkpoints_dir}")
        return
    
    # Find all checkpoint directories
    checkpoints = []
    for item in os.listdir(checkpoints_dir):
        item_path = os.path.join(checkpoints_dir, item)
        if os.path.isdir(item_path):
            # Check if it's a valid checkpoint
            if os.path.exists(os.path.join(item_path, 'adapter_config.json')) or \
               os.path.exists(os.path.join(item_path, 'config.json')):
                checkpoints.append(item)
    
    log.info(f"Ditemukan {len(checkpoints)} checkpoint(s)")
    
    if not checkpoints:
        log.warning("Tidak ada checkpoint yang ditemukan")
        return
    
    # Backup each checkpoint
    for checkpoint in checkpoints:
        checkpoint_path = os.path.join(checkpoints_dir, checkpoint)
        
        if repo_prefix:
            repo_name = f"{repo_prefix}-{checkpoint}"
        else:
            repo_name = checkpoint
        
        log.info(f"\n{'='*60}")
        log.info(f"Backing up: {checkpoint}")
        log.info(f"{'='*60}")
        
        try:
            backup_checkpoint(
                checkpoint_dir=checkpoint_path,
                repo_name=repo_name,
                private=private
            )
        except Exception as e:
            log.error(f"Gagal backup {checkpoint}: {e}")
            continue


if __name__ == "__main__":
    fire.Fire({
        'backup': backup_checkpoint,
        'backup_all': backup_all_checkpoints
    })
