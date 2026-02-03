#!/usr/bin/env python3
"""
Coding Assistant CLI dengan RAG (Retrieval Augmented Generation) Support
Combines trained model dengan codebase knowledge

Usage:
    # Without RAG (normal mode)
    python scripts/coding_assistant_rag.py "Buat Laravel Repository Pattern"
    
    # With RAG (retrieve context dari codebase)
    python scripts/coding_assistant_rag.py "Buat Repository Pattern" --rag=True
    
    # Interactive mode dengan RAG
    python scripts/coding_assistant_rag.py --interactive --rag=True
"""
import os
import sys
import fire
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from src.models.model import CodingAssistantModel
    from scripts.rag_system import RAGSystem
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Make sure you've installed all dependencies: pip install -r requirements.txt")
    sys.exit(1)


class CodingAssistantRAG:
    """Coding Assistant dengan RAG support"""
    
    def __init__(
        self,
        model_path: str = "./checkpoints/final",
        rag_enabled: bool = False,
        rag_db_path: str = "./rag_database",
        rag_results: int = 3
    ):
        """
        Initialize assistant
        
        Args:
            model_path: Path to trained model
            rag_enabled: Enable RAG retrieval
            rag_db_path: Path to RAG database
            rag_results: Number of RAG results to retrieve
        """
        print("🚀 Loading AI Coding Assistant...")
        
        # Load model
        try:
            self.model = CodingAssistantModel(model_path=model_path)
            print(f"✅ Model loaded from: {model_path}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            print(f"💡 Have you trained the model? Run: python scripts/train.py")
            sys.exit(1)
        
        # Setup RAG if enabled
        self.rag_enabled = rag_enabled
        if rag_enabled:
            try:
                self.rag = RAGSystem(db_path=rag_db_path)
                stats = self.rag.get_stats()
                print(f"✅ RAG enabled: {stats['total_documents']} code files indexed")
                self.rag_results = rag_results
            except Exception as e:
                print(f"⚠️  RAG database not found: {e}")
                print(f"💡 Index your codebase first:")
                print(f"   python scripts/rag_system.py index --path=/path/to/projects")
                self.rag_enabled = False
        else:
            print("ℹ️  RAG disabled (using model only)")
        
        print("")
    
    def generate(self, prompt: str, max_length: int = 2048) -> str:
        """
        Generate code dengan atau tanpa RAG context
        
        Args:
            prompt: User prompt
            max_length: Maximum token length
        
        Returns:
            Generated code
        """
        # Retrieve context dari RAG jika enabled
        if self.rag_enabled:
            print(f"🔍 Retrieving relevant code from your codebase...")
            
            try:
                results = self.rag.query(prompt, n_results=self.rag_results)
                
                if results:
                    print(f"✅ Found {len(results)} relevant examples")
                    
                    # Build context
                    context = "# Relevant examples from your codebase:\n\n"
                    for i, result in enumerate(results, 1):
                        meta = result['metadata']
                        context += f"## Example {i}: {meta['filename']} ({meta['language']})\n"
                        context += f"```\n{result['content'][:800]}\n```\n\n"
                    
                    # Combine context dengan prompt
                    enhanced_prompt = f"""{context}

# User Request:
{prompt}

# Generate code following the patterns from examples above:
"""
                    print(f"📝 Enhanced prompt dengan context from your codebase")
                else:
                    print(f"ℹ️  No relevant examples found, using model only")
                    enhanced_prompt = prompt
            
            except Exception as e:
                print(f"⚠️  RAG retrieval failed: {e}")
                enhanced_prompt = prompt
        else:
            enhanced_prompt = prompt
        
        # Generate dengan model
        print(f"🤖 Generating code...")
        print("")
        
        response = self.model.generate_code(
            prompt=enhanced_prompt,
            max_length=max_length
        )
        
        return response
    
    def interactive(self):
        """Interactive REPL mode dengan RAG"""
        print("="*70)
        print("💬 Interactive Mode")
        print("="*70)
        if self.rag_enabled:
            print("✅ RAG: Enabled (using your codebase)")
        else:
            print("ℹ️  RAG: Disabled (model only)")
        print("")
        print("Commands:")
        print("  /help     - Show help")
        print("  /rag on   - Enable RAG")
        print("  /rag off  - Disable RAG")
        print("  /stats    - Show RAG stats")
        print("  /clear    - Clear screen")
        print("  /exit     - Exit")
        print("="*70)
        print("")
        
        while True:
            try:
                prompt = input("\n💻 You: ").strip()
                
                if not prompt:
                    continue
                
                # Handle commands
                if prompt.startswith('/'):
                    if prompt == '/exit':
                        print("👋 Goodbye!")
                        break
                    
                    elif prompt == '/help':
                        print("""
Commands:
  /help     - Show this help
  /rag on   - Enable RAG (retrieve context dari codebase)
  /rag off  - Disable RAG (model only)
  /stats    - Show RAG database statistics
  /clear    - Clear screen
  /exit     - Exit program

Examples:
  Buat Laravel Repository Pattern untuk User
  Create React component untuk shopping cart
  Implementasi BLoC pattern di Flutter
  Setup Nginx reverse proxy untuk Node.js app
  Configure MikroTik firewall rules
""")
                    
                    elif prompt == '/rag on':
                        if hasattr(self, 'rag'):
                            self.rag_enabled = True
                            print("✅ RAG enabled")
                        else:
                            print("❌ RAG database not available")
                    
                    elif prompt == '/rag off':
                        self.rag_enabled = False
                        print("ℹ️  RAG disabled")
                    
                    elif prompt == '/stats':
                        if hasattr(self, 'rag'):
                            stats = self.rag.get_stats()
                            print(f"\n📊 RAG Statistics:")
                            print(f"  Total files: {stats['total_documents']}")
                            print(f"  Languages: {', '.join(stats['languages'].keys())}")
                        else:
                            print("❌ RAG not available")
                    
                    elif prompt == '/clear':
                        os.system('clear' if os.name != 'nt' else 'cls')
                    
                    else:
                        print(f"❌ Unknown command: {prompt}")
                    
                    continue
                
                # Generate code
                print("")
                response = self.generate(prompt)
                
                print("="*70)
                print("🤖 Assistant:")
                print("="*70)
                print(response)
                print("="*70)
            
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")


def main(
    prompt: str = None,
    model_path: str = "./checkpoints/final",
    interactive: bool = False,
    rag: bool = False,
    rag_db: str = "./rag_database",
    rag_results: int = 3,
    max_length: int = 2048
):
    """
    AI Coding Assistant dengan RAG support
    
    Args:
        prompt: Prompt untuk generate code (if not interactive)
        model_path: Path to trained model checkpoint
        interactive: Interactive REPL mode
        rag: Enable RAG (retrieve context dari codebase)
        rag_db: Path to RAG database
        rag_results: Number of RAG results to use as context
        max_length: Maximum generation length
    
    Examples:
        # Single prompt tanpa RAG
        python scripts/coding_assistant_rag.py "Buat Laravel Repository Pattern"
        
        # Single prompt dengan RAG
        python scripts/coding_assistant_rag.py "Buat Repository Pattern" --rag=True
        
        # Interactive mode dengan RAG
        python scripts/coding_assistant_rag.py --interactive --rag=True
        
        # Custom RAG database path
        python scripts/coding_assistant_rag.py --interactive --rag=True --rag_db=./my_codebase
    """
    
    assistant = CodingAssistantRAG(
        model_path=model_path,
        rag_enabled=rag,
        rag_db_path=rag_db,
        rag_results=rag_results
    )
    
    if interactive:
        assistant.interactive()
    elif prompt:
        response = assistant.generate(prompt, max_length=max_length)
        print(response)
    else:
        print("❌ Provide --prompt or use --interactive mode")
        print("Example: python scripts/coding_assistant_rag.py --interactive --rag=True")


if __name__ == "__main__":
    fire.Fire(main)
