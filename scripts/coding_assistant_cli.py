#!/usr/bin/env python3
"""
Interactive coding assistant CLI
Usage: python scripts/coding_assistant_cli.py --model_path=./checkpoints/run1
"""
import fire
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.model import CodingAssistantModel
from src.utils.logger import log


def interactive_mode(model):
    """Run interactive REPL mode"""
    
    print("="*70)
    print("🤖 DeepSeek Coding Assistant - Interactive Mode")
    print("="*70)
    print("")
    print("Commands:")
    print("  /help    - Show help")
    print("  /clear   - Clear screen")
    print("  /temp X  - Set temperature (0.0 - 1.0)")
    print("  /exit    - Exit")
    print("")
    print("Just type your prompt and press Enter!")
    print("="*70)
    print("")
    
    temperature = 0.7
    
    while True:
        try:
            # Get input
            prompt = input("\n💬 You: ").strip()
            
            if not prompt:
                continue
            
            # Commands
            if prompt.startswith('/'):
                cmd = prompt.lower()
                
                if cmd == '/exit' or cmd == '/quit':
                    print("\n👋 Goodbye!")
                    break
                
                elif cmd == '/help':
                    print("\n📖 Available commands:")
                    print("  /help    - Show this help")
                    print("  /clear   - Clear screen")
                    print("  /temp X  - Set temperature (e.g., /temp 0.8)")
                    print("  /exit    - Exit program")
                    continue
                
                elif cmd == '/clear':
                    print("\033[2J\033[H")  # Clear screen
                    continue
                
                elif cmd.startswith('/temp'):
                    try:
                        parts = cmd.split()
                        if len(parts) == 2:
                            new_temp = float(parts[1])
                            if 0.0 <= new_temp <= 1.0:
                                temperature = new_temp
                                print(f"✅ Temperature set to {temperature}")
                            else:
                                print("❌ Temperature harus antara 0.0 - 1.0")
                        else:
                            print("Usage: /temp 0.7")
                    except ValueError:
                        print("❌ Invalid temperature value")
                    continue
                
                else:
                    print(f"❌ Unknown command: {cmd}")
                    print("Type /help for available commands")
                    continue
            
            # Generate response
            print("\n🤖 Assistant: ", end='', flush=True)
            
            response = model.generate(
                prompt=prompt,
                max_length=1024,
                temperature=temperature,
                top_p=0.95
            )
            
            print(response)
            print("")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue


def main(
    model_path: str = "./checkpoints/run1",
    prompt: str = None,
    interactive: bool = False,
    max_length: int = 512,
    temperature: float = 0.7,
    top_p: float = 0.95
):
    """
    Coding Assistant CLI
    
    Args:
        model_path: Path to trained model checkpoint
        prompt: Prompt for code generation
        interactive: Start interactive mode
        max_length: Maximum generation length
        temperature: Sampling temperature
        top_p: Top-p sampling parameter
    """
    
    # Load model
    log.info(f"Loading model from {model_path}...")
    
    try:
        model = CodingAssistantModel.from_pretrained(model_path)
        log.info("✅ Model loaded successfully!")
    except Exception as e:
        log.error(f"❌ Failed to load model: {e}")
        return
    
    # Interactive mode
    if interactive or prompt is None:
        interactive_mode(model)
        return
    
    # Single prompt mode
    print("\n💬 Prompt:")
    print(prompt)
    print("\n🤖 Generated Code:")
    print("-" * 70)
    
    result = model.generate(
        prompt=prompt,
        max_length=max_length,
        temperature=temperature,
        top_p=top_p
    )
    
    print(result)
    print("-" * 70)
    print("")


if __name__ == "__main__":
    fire.Fire(main)
