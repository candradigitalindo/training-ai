"""
Utilitas untuk data processing dan dataset preparation
"""
import json
import random
from typing import List, Dict, Any
from pathlib import Path
from datasets import Dataset, DatasetDict
from src.utils.logger import log


class DataProcessor:
    """
    Kelas untuk memproses dan menyiapkan dataset
    """
    
    def __init__(self, max_length: int = 2048, seed: int = 42):
        """
        Inisialisasi DataProcessor
        
        Args:
            max_length: Panjang maksimal sequence
            seed: Random seed untuk reproducibility
        """
        self.max_length = max_length
        self.seed = seed
        random.seed(seed)
    
    def load_json_dataset(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Memuat dataset dari file JSON
        
        Args:
            file_path: Path ke file JSON
            
        Returns:
            List berisi data samples
        """
        log.info(f"Memuat dataset dari {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        log.info(f"Berhasil memuat {len(data)} samples")
        return data
    
    def format_instruction(self, sample: Dict[str, Any]) -> str:
        """
        Format sample menjadi instruction format
        
        Args:
            sample: Dictionary berisi instruction, input (opsional), dan output
            
        Returns:
            String formatted instruction
        """
        instruction = sample.get('instruction', '')
        input_text = sample.get('input', '')
        output = sample.get('output', '')
        
        # Format Alpaca-style instruction
        if input_text:
            prompt = f"""### Instruksi:
{instruction}

### Input:
{input_text}

### Response:
{output}"""
        else:
            prompt = f"""### Instruksi:
{instruction}

### Response:
{output}"""
        
        return prompt
    
    def prepare_dataset(
        self,
        data_sources: List[Dict[str, Any]],
        train_split: float = 0.9,
        shuffle: bool = True
    ) -> DatasetDict:
        """
        Menyiapkan dataset untuk training
        
        Args:
            data_sources: List berisi konfigurasi data sources
            train_split: Rasio data training
            shuffle: Apakah data di-shuffle
            
        Returns:
            DatasetDict berisi train dan validation split
        """
        log.info("Menyiapkan dataset untuk training...")
        
        all_data = []
        
        # Load dan combine semua data sources
        for source in data_sources:
            data = self.load_json_dataset(source['path'])
            weight = source.get('weight', 1.0)
            
            # Apply weight dengan sampling
            if weight != 1.0:
                sample_size = int(len(data) * weight)
                data = random.sample(data, min(sample_size, len(data)))
            
            all_data.extend(data)
        
        # Shuffle data
        if shuffle:
            random.shuffle(all_data)
        
        # Format data
        formatted_data = [
            {"text": self.format_instruction(sample)}
            for sample in all_data
        ]
        
        # Split train/validation
        split_idx = int(len(formatted_data) * train_split)
        train_data = formatted_data[:split_idx]
        val_data = formatted_data[split_idx:]
        
        log.info(f"Dataset siap: {len(train_data)} train samples, {len(val_data)} validation samples")
        
        # Convert ke Hugging Face Dataset
        dataset_dict = DatasetDict({
            'train': Dataset.from_list(train_data),
            'validation': Dataset.from_list(val_data)
        })
        
        return dataset_dict
    
    def create_sample_dataset(self, output_path: str):
        """
        Membuat sample dataset untuk testing
        
        Args:
            output_path: Path untuk menyimpan sample dataset
        """
        log.info("Membuat sample dataset...")
        
        sample_data = [
            {
                "instruction": "Buatkan fungsi Python untuk menghitung faktorial",
                "input": "",
                "output": """def factorial(n):
    \"\"\"
    Menghitung faktorial dari bilangan n
    
    Args:
        n: Bilangan bulat positif
        
    Returns:
        Hasil faktorial dari n
    \"\"\"
    if n < 0:
        raise ValueError("Input harus bilangan positif")
    if n == 0 or n == 1:
        return 1
    
    result = 1
    for i in range(2, n + 1):
        result *= i
    
    return result"""
            },
            {
                "instruction": "Review code berikut dan berikan saran perbaikan",
                "input": """def calculate(a, b):
    return a+b*2""",
                "output": """Berikut review dan saran perbaikan:

1. **Nama Fungsi**: Nama 'calculate' terlalu generic. Gunakan nama yang lebih deskriptif seperti 'calculate_weighted_sum'.

2. **Dokumentasi**: Tambahkan docstring untuk menjelaskan fungsi, parameter, dan return value.

3. **Spacing**: Tambahkan spasi di sekitar operator untuk readability.

4. **Type Hints**: Tambahkan type hints untuk parameter dan return value.

Kode yang diperbaiki:

```python
def calculate_weighted_sum(a: float, b: float) -> float:
    \"\"\"
    Menghitung hasil penjumlahan a dengan b yang dikali 2
    
    Args:
        a: Bilangan pertama
        b: Bilangan kedua yang akan dikali 2
        
    Returns:
        Hasil dari a + (b * 2)
    \"\"\"
    return a + (b * 2)
```"""
            },
            {
                "instruction": "Jelaskan konsep list comprehension di Python dengan contoh",
                "input": "",
                "output": """List comprehension adalah cara ringkas untuk membuat list baru dari iterable yang sudah ada dengan sintaks yang lebih clean.

**Sintaks Dasar:**
```python
[expression for item in iterable if condition]
```

**Contoh 1 - Membuat list kuadrat:**
```python
# Cara tradisional
squares = []
for i in range(10):
    squares.append(i**2)

# Dengan list comprehension
squares = [i**2 for i in range(10)]
# Output: [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]
```

**Contoh 2 - Filter bilangan genap:**
```python
numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
even_numbers = [n for n in numbers if n % 2 == 0]
# Output: [2, 4, 6, 8, 10]
```

**Keuntungan:**
- Lebih ringkas dan mudah dibaca
- Lebih cepat dibanding loop tradisional
- Lebih Pythonic"""
            }
        ]
        
        # Simpan ke file
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)
        
        log.info(f"Sample dataset disimpan di {output_path}")


if __name__ == "__main__":
    # Buat sample dataset
    processor = DataProcessor()
    processor.create_sample_dataset("./src/data/code_instructions.json")
