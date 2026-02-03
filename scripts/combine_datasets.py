#!/usr/bin/env python3
"""
Combine multiple dataset files into single training file
Usage: python scripts/combine_datasets.py --inputs data/train1.json data/train2.json --output data/train_combined.json
"""
import json
import fire
from pathlib import Path
from typing import List


def combine_datasets(
    inputs: List[str],
    output: str,
    shuffle: bool = True,
    remove_duplicates: bool = True
):
    """
    Combine multiple dataset JSON files
    
    Args:
        inputs: List of input JSON files
        output: Output JSON file
        shuffle: Whether to shuffle combined data
        remove_duplicates: Remove duplicate instructions
    
    Example:
        python scripts/combine_datasets.py \
            --inputs data/train_gemini.json data/train_groq.json \
            --output data/train_final.json
    """
    
    combined = []
    seen_instructions = set()
    
    print("="*70)
    print("📦 Combining Datasets")
    print("="*70)
    
    for input_file in inputs:
        if not Path(input_file).exists():
            print(f"⚠️  Skipping {input_file} (not found)")
            continue
        
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        before = len(combined)
        
        for item in data:
            instruction = item.get('instruction', '')
            
            # Skip duplicates
            if remove_duplicates and instruction in seen_instructions:
                continue
            
            combined.append(item)
            seen_instructions.add(instruction)
        
        added = len(combined) - before
        print(f"  ✅ {input_file}: {added} samples (total: {len(combined)})")
    
    # Shuffle
    if shuffle:
        import random
        random.shuffle(combined)
        print(f"  🔀 Shuffled dataset")
    
    # Save
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, 'w', encoding='utf-8') as f:
        json.dump(combined, f, indent=2, ensure_ascii=False)
    
    print("")
    print("="*70)
    print("✅ Datasets Combined!")
    print("="*70)
    print(f"Total samples: {len(combined)}")
    print(f"Output: {output}")
    print("="*70)
    print("")
    print("Next step:")
    print(f"  python scripts/train.py --data_path={output}")
    print("")


if __name__ == "__main__":
    fire.Fire(combine_datasets)
