"""
Utilitas untuk memuat konfigurasi dari file YAML
"""
import os
import yaml
from typing import Any, Dict
from pathlib import Path
from dotenv import load_dotenv


class Config:
    """
    Kelas untuk mengelola konfigurasi aplikasi
    
    Attributes:
        config_path (str): Path ke file konfigurasi YAML
        config (Dict): Dictionary berisi semua konfigurasi
    """
    
    def __init__(self, config_path: str = None):
        """
        Inisialisasi konfigurasi
        
        Args:
            config_path: Path ke file config.yaml (opsional)
        """
        # Load environment variables
        load_dotenv()
        
        # Tentukan path config
        if config_path is None:
            config_path = os.path.join(
                Path(__file__).parent.parent.parent,
                "configs",
                "config.yaml"
            )
        
        self.config_path = config_path
        self.config = self._load_config()
        self._override_with_env()
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Memuat konfigurasi dari file YAML
        
        Returns:
            Dictionary berisi konfigurasi
        """
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _override_with_env(self):
        """
        Override konfigurasi dengan environment variables
        """
        # Model configuration
        if os.getenv('BASE_MODEL'):
            self.config['model']['base_model'] = os.getenv('BASE_MODEL')
        if os.getenv('TEACHER_MODEL'):
            self.config['model']['teacher_model'] = os.getenv('TEACHER_MODEL')
        
        # API configuration
        if os.getenv('API_HOST'):
            self.config['api']['host'] = os.getenv('API_HOST')
        if os.getenv('API_PORT'):
            self.config['api']['port'] = int(os.getenv('API_PORT'))
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Mendapatkan nilai konfigurasi dengan key notation (e.g., 'model.base_model')
        
        Args:
            key: Key dengan dot notation
            default: Nilai default jika key tidak ditemukan
            
        Returns:
            Nilai konfigurasi
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def __getitem__(self, key: str) -> Any:
        """
        Akses konfigurasi seperti dictionary
        
        Args:
            key: Key konfigurasi
            
        Returns:
            Nilai konfigurasi
        """
        return self.config[key]


# Singleton instance
_config_instance = None


def get_config(config_path: str = None) -> Config:
    """
    Mendapatkan instance Config singleton
    
    Args:
        config_path: Path ke file config.yaml (opsional)
        
    Returns:
        Instance Config
    """
    global _config_instance
    
    if _config_instance is None:
        _config_instance = Config(config_path)
    
    return _config_instance
