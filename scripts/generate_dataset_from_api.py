#!/usr/bin/env python3
"""
Generate coding dataset menggunakan free API (Gemini, Groq, Claude, dll)
dengan auto-fallback jika API fail/rate limit
Usage: python scripts/generate_dataset_from_api.py --provider=auto --num_samples=100
"""
import os
import json
import time
import fire
from typing import List, Dict, Optional
from pathlib import Path


class DatasetGenerator:
    """Dataset generator dengan auto-fallback"""
    
    # Fallback chain: free APIs → paid APIs
    PROVIDER_CHAIN = [
        'gemini',      # FREE & UNLIMITED ⭐⭐⭐⭐⭐
        'groq',        # FREE & FAST ⭐⭐⭐⭐⭐
        'qwen',        # Qwen3 Coder (if available)
        'gpt',         # $5 credit
        'claude',      # $5 credit
    ]
    
    def __init__(self, provider="auto"):
        """
        Initialize dataset generator
        
        Args:
            provider: 'auto' will try all providers in fallback chain
        """
        self.provider = provider
        self.client = None
        self.model = None
        self.current_provider = None
        self.failed_providers = set()
        self.provider_stats = {}  # Track success/fail per provider
        
        if provider == "auto":
            self.auto_mode = True
            self._setup_next_provider()
        else:
            self.auto_mode = False
            self.current_provider = provider
            self.setup_client(provider)
    
    def _setup_next_provider(self):
        """Setup next available provider in chain"""
        for provider in self.PROVIDER_CHAIN:
            if provider not in self.failed_providers:
                try:
                    self.current_provider = provider
                    self.setup_client(provider)
                    print(f"✅ Switched to: {provider}")
                    return True
                except Exception as e:
                    print(f"⚠️  {provider} not available: {e}")
                    self.failed_providers.add(provider)
                    continue
        
        raise Exception("❌ All API providers failed! No API keys available.")
    
    def setup_client(self, provider=None):
        """Setup API client based on provider"""
        if provider is None:
            provider = self.current_provider
        
        if provider == "gemini":
            try:
                import google.generativeai as genai
                api_key = os.getenv("GOOGLE_API_KEY")
                if not api_key:
                    raise ValueError("GOOGLE_API_KEY not set. Get free key at: https://ai.google.dev")
                
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                self.rate_limit = 60  # requests per minute
                print("✅ Using Gemini Pro (FREE & UNLIMITED)")
                
            except ImportError:
                print("❌ Install: pip install google-generativeai")
                raise
        
        elif provider == "groq":
            try:
                from groq import Groq
                api_key = os.getenv("GROQ_API_KEY")
                if not api_key:
                    raise ValueError("GROQ_API_KEY not set. Get free key at: https://console.groq.com")
                
                self.client = Groq(api_key=api_key)
                self.rate_limit = 30
                print("✅ Using Groq Llama 3 70B (FREE & FAST)")
                
            except ImportError:
                print("❌ Install: pip install groq")
                raise
        
        elif provider == "qwen":
            try:
                from openai import OpenAI
                api_key = os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY")
                base_url = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
                
                if not api_key:
                    raise ValueError("QWEN_API_KEY or DASHSCOPE_API_KEY not set")
                
                self.client = OpenAI(
                    api_key=api_key,
                    base_url=base_url
                )
                self.rate_limit = 10
                print("✅ Using Qwen3 Coder Plus")
                
            except ImportError:
                print("❌ Install: pip install openai")
                raise
        
        elif provider == "claude":
            try:
                from anthropic import Anthropic
                api_key = os.getenv("ANTHROPIC_API_KEY")
                if not api_key:
                    raise ValueError("ANTHROPIC_API_KEY not set")
                
                self.client = Anthropic(api_key=api_key)
                self.rate_limit = 5
                print("✅ Using Claude 3 Haiku ($5 free credit)")
                
            except ImportError:
                print("❌ Install: pip install anthropic")
                raise
        
        elif provider == "gpt":
            try:
                from openai import OpenAI
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key:
                    raise ValueError("OPENAI_API_KEY not set")
                
                self.client = OpenAI(api_key=api_key)
                self.rate_limit = 3
                print("✅ Using GPT-3.5 Turbo ($5 free credit)")
                
            except ImportError:
                print("❌ Install: pip install openai")
                raise
        
        # Initialize stats for this provider
        if provider not in self.provider_stats:
            self.provider_stats[provider] = {'success': 0, 'fail': 0}
    
    def generate_response(self, prompt: str, retry_count: int = 0) -> Optional[str]:
        """Generate response with retry and fallback logic"""
        max_retries = 3
        
        try:
            if self.current_provider == "gemini":
                response = self.model.generate_content(prompt)
                result = response.text
                
            elif self.current_provider == "groq":
                response = self.client.chat.completions.create(
                    model="llama3-70b-8192",
                    messages=[{"role": "user", "content": prompt}]
                )
                result = response.choices[0].message.content
                
            elif self.current_provider == "qwen":
                response = self.client.chat.completions.create(
                    model="qwen-coder-plus",
                    messages=[{"role": "user", "content": prompt}]
                )
                result = response.choices[0].message.content
                
            elif self.current_provider == "claude":
                response = self.client.messages.create(
                    model="claude-3-haiku-20240307",
                    max_tokens=2048,
                    messages=[{"role": "user", "content": prompt}]
                )
                result = response.content[0].text
                
            elif self.current_provider == "gpt":
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}]
                )
                result = response.choices[0].message.content
            
            # Success!
            self.provider_stats[self.current_provider]['success'] += 1
            return result
        
        except Exception as e:
            error_str = str(e).lower()
            
            # Detect rate limit or auth errors
            is_rate_limit = any(x in error_str for x in ['rate limit', 'quota', '429'])
            is_auth_error = any(x in error_str for x in ['unauthorized', 'invalid api key', '401', '403'])
            
            print(f"  ⚠️  Error from {self.current_provider}: {e}")
            
            # Mark failure
            self.provider_stats[self.current_provider]['fail'] += 1
            
            # If auto mode, try fallback
            if self.auto_mode:
                if is_rate_limit or is_auth_error:
                    print(f"  🔄 Trying next provider...")
                    self.failed_providers.add(self.current_provider)
                    
                    if self._setup_next_provider():
                        return self.generate_response(prompt, retry_count=0)
                    else:
                        raise Exception("All providers exhausted")
                
                # Retry same provider with backoff
                elif retry_count < max_retries:
                    wait = 2 ** retry_count
                    print(f"  ⏳ Retrying in {wait}s... (attempt {retry_count + 1}/{max_retries})")
                    time.sleep(wait)
                    return self.generate_response(prompt, retry_count + 1)
                else:
                    # After max retries, try next provider
                    self.failed_providers.add(self.current_provider)
                    if self._setup_next_provider():
                        return self.generate_response(prompt, retry_count=0)
                    else:
                        raise Exception("All providers exhausted")
            else:
                # Not auto mode, just retry
                if retry_count < max_retries:
                    wait = 2 ** retry_count
                    print(f"  ⏳ Retrying in {wait}s...")
                    time.sleep(wait)
                    return self.generate_response(prompt, retry_count + 1)
                else:
                    return None
    
    def generate_coding_sample(self, task_description: str) -> Optional[Dict]:
        """Generate single coding sample"""
        
        prompt = f"""Generate a complete, high-quality code example for the following task:

Task: {task_description}

Requirements:
1. Provide complete, working code
2. Include comments explaining the logic
3. Follow best practices and conventions
4. Add docstrings/documentation
5. Include example usage if applicable

Respond with clean code only, without markdown fences or explanations outside the code."""

        try:
            code = self.generate_response(prompt)
            
            if not code:
                return None
            
            # Clean up response
            code = code.strip()
            if code.startswith("```"):
                # Remove markdown code fences
                lines = code.split('\n')
                code = '\n'.join(lines[1:-1]) if len(lines) > 2 else code
            
            return {
                "instruction": task_description,
                "input": "",
                "output": code,
                "provider": self.current_provider
            }
        except Exception as e:
            print(f"  ❌ Failed to generate sample: {e}")
            return None
    
    def generate_dataset(
        self,
        num_samples: int = 100,
        output_file: str = "data/generated_dataset.json",
        task_file: str = None,
        delay: float = 1.0
    ):
        """Generate complete dataset"""
        
        # Load tasks
        if task_file and os.path.exists(task_file):
            with open(task_file, 'r') as f:
                tasks = [line.strip() for line in f if line.strip()]
        else:
            tasks = self._get_default_tasks()
        
        # Limit to num_samples
        tasks = tasks[:num_samples]
        
        dataset = []
        total = len(tasks)
        
        print("")
        print("="*70)
        print(f"🎓 Generating Dataset")
        print("="*70)
        if self.auto_mode:
            print(f"Mode: AUTO (with fallback chain)")
            print(f"Providers: {' → '.join(self.PROVIDER_CHAIN)}")
            print(f"Current: {self.current_provider}")
        else:
            print(f"Provider: {self.current_provider}")
        print(f"Samples: {total}")
        print(f"Output: {output_file}")
        print(f"Estimated time: {(total * delay) / 60:.1f} minutes")
        print("="*70)
        print("")
        
        start_time = time.time()
        
        for i, task in enumerate(tasks, 1):
            try:
                print(f"[{i}/{total}] [{self.current_provider}] {task[:60]}...")
                
                sample = self.generate_coding_sample(task)
                
                if sample:
                    dataset.append(sample)
                else:
                    print(f"  ⚠️  Skipped (failed to generate)")
                
                # Save every 10 samples
                if i % 10 == 0:
                    self._save_dataset(dataset, output_file)
                    elapsed = time.time() - start_time
                    remaining = (total - i) * delay
                    
                    # Show provider stats
                    stats_str = " | ".join([
                        f"{p}: ✅{s['success']} ❌{s['fail']}" 
                        for p, s in self.provider_stats.items()
                    ])
                    
                    print(f"  💾 Saved {len(dataset)} samples | {stats_str}")
                    print(f"  ⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {remaining/60:.1f}m")
                
                # Rate limiting
                time.sleep(delay)
                
            except Exception as e:
                print(f"  ❌ Critical error: {e}")
                if not self.auto_mode:
                    print(f"  ⏸️  Pausing 10 seconds...")
                    time.sleep(10)
                continue
        
        # Final save
        self._save_dataset(dataset, output_file)
        
        elapsed = time.time() - start_time
        
        print("")
        print("="*70)
        print("✅ Dataset Generation Complete!")
        print("="*70)
        print(f"Samples: {len(dataset)}/{total} ({len(dataset)/total*100:.1f}%)")
        print(f"Output: {output_file}")
        print(f"Time: {elapsed/60:.1f} minutes")
        if len(dataset) > 0:
            print(f"Avg: {elapsed/len(dataset):.1f}s per sample")
        print("")
        print("Provider Statistics:")
        for provider, stats in self.provider_stats.items():
            total_attempts = stats['success'] + stats['fail']
            success_rate = stats['success'] / total_attempts * 100 if total_attempts > 0 else 0
            print(f"  {provider}: {stats['success']} success, {stats['fail']} fail ({success_rate:.1f}% success rate)")
        print("="*70)
        print("")
        print("Next steps:")
        print(f"  python scripts/train.py --data_path={output_file}")
        print("")
        
        return dataset
    
    def _save_dataset(self, dataset: List[Dict], output_file: str):
        """Save dataset to JSON"""
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    def _get_default_tasks(self) -> List[str]:
        """Get default coding tasks"""
        return [
            # Python Basics
            "Buatkan fungsi Python untuk binary search",
            "Implementasi quicksort algorithm",
            "Class untuk LinkedList dengan insert, delete, search",
            "Decorator untuk measure function execution time",
            "Context manager untuk file handling dengan auto-close",
            
            # Python Advanced
            "Generator untuk fibonacci sequence",
            "Metaclass untuk singleton pattern",
            "Custom exception handling dengan logging",
            "Async/await untuk concurrent API calls",
            "Property descriptor untuk data validation",
            
            # JavaScript/React
            "React component untuk login form dengan validation",
            "Custom hook untuk data fetching dengan caching",
            "Redux reducer untuk user authentication",
            "Debounce function untuk search input",
            "Infinite scroll component dengan intersection observer",
            
            # Backend
            "FastAPI endpoint untuk CRUD operations",
            "Middleware untuk authentication dan logging",
            "Database connection pool dengan retry logic",
            "Celery task untuk background job processing",
            "GraphQL resolver dengan DataLoader",
            
            # Testing
            "Unit test dengan pytest untuk calculator class",
            "Mock external API calls dengan unittest.mock",
            "Integration test untuk REST API",
            "Property-based testing dengan hypothesis",
            "Load testing script dengan locust",
            
            # DevOps
            "Dockerfile untuk Python Flask application",
            "CI/CD pipeline dengan GitHub Actions",
            "Kubernetes deployment YAML",
            "Terraform script untuk AWS infrastructure",
            "Monitoring setup dengan Prometheus",
            
            # Security
            "Input validation function untuk prevent SQL injection",
            "Password hashing dan salting dengan bcrypt",
            "CORS middleware untuk API security",
            "Rate limiting untuk prevent DDoS",
            "JWT token generation dan verification",
            
            # Utilities
            "Logger configuration dengan rotation",
            "Config parser untuk multiple environments",
            "Retry decorator dengan exponential backoff",
            "Cache wrapper dengan TTL",
            "Email sender dengan template support"
        ]


def main(
    provider: str = "auto",
    num_samples: int = 100,
    output_file: str = "data/generated_dataset.json",
    task_file: str = None,
    delay: float = 1.0
):
    """
    Generate coding dataset from free API with auto-fallback
    
    Args:
        provider: API provider ('auto', 'gemini', 'groq', 'claude', 'gpt', 'qwen')
                 'auto' = try all providers with automatic fallback (RECOMMENDED)
        num_samples: Number of samples to generate
        output_file: Output JSON file path
        task_file: Optional file with custom tasks
        delay: Delay between requests (seconds)
    
    Examples:
        # AUTO mode with fallback (RECOMMENDED)
        python scripts/generate_dataset_from_api.py --provider=auto --num_samples=1000
        
        # Specific provider
        python scripts/generate_dataset_from_api.py --provider=gemini --num_samples=1000
        
        # Custom tasks with auto-fallback
        python scripts/generate_dataset_from_api.py \\
          --provider=auto \\
          --task_file=tasks/expert_professional_stack.txt \\
          --num_samples=3000
    """
    
    generator = DatasetGenerator(provider=provider)
    generator.generate_dataset(
        num_samples=num_samples,
        output_file=output_file,
        task_file=task_file,
        delay=delay
    )


if __name__ == "__main__":
    fire.Fire(main)
