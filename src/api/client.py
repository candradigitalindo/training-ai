"""
Client untuk berinteraksi dengan AI Coding Assistant API
"""
import requests
from typing import Optional, Dict, Any
from src.utils.logger import log


class CodingAssistantClient:
    """
    Client untuk AI Coding Assistant API
    
    Attributes:
        base_url (str): Base URL untuk API server
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Inisialisasi client
        
        Args:
            base_url: Base URL untuk API server
        """
        self.base_url = base_url.rstrip('/')
        log.info(f"Initialized client untuk {self.base_url}")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check kesehatan server
        
        Returns:
            Health status
        """
        try:
            response = requests.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            log.error(f"Health check failed: {e}")
            return {"status": "error", "message": str(e)}
    
    def generate_code(
        self,
        prompt: str,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.95,
        top_k: int = 50,
        repetition_penalty: float = 1.1
    ) -> Optional[str]:
        """
        Generate code dari prompt
        
        Args:
            prompt: Prompt atau instruksi
            max_new_tokens: Maksimal token yang di-generate
            temperature: Sampling temperature
            top_p: Nucleus sampling
            top_k: Top-k sampling
            repetition_penalty: Repetition penalty
            
        Returns:
            Generated code atau None jika error
        """
        try:
            payload = {
                "prompt": prompt,
                "max_new_tokens": max_new_tokens,
                "temperature": temperature,
                "top_p": top_p,
                "top_k": top_k,
                "repetition_penalty": repetition_penalty
            }
            
            response = requests.post(
                f"{self.base_url}/generate",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            result = response.json()
            return result['generated_text']
            
        except requests.exceptions.RequestException as e:
            log.error(f"Generation failed: {e}")
            return None
    
    def review_code(
        self,
        code: str,
        max_new_tokens: int = 512,
        temperature: float = 0.7
    ) -> Optional[str]:
        """
        Review code dan dapatkan saran
        
        Args:
            code: Code untuk di-review
            max_new_tokens: Maksimal token untuk review
            temperature: Sampling temperature
            
        Returns:
            Code review atau None jika error
        """
        try:
            payload = {
                "prompt": code,
                "max_new_tokens": max_new_tokens,
                "temperature": temperature
            }
            
            response = requests.post(
                f"{self.base_url}/code-review",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            result = response.json()
            return result['generated_text']
            
        except requests.exceptions.RequestException as e:
            log.error(f"Code review failed: {e}")
            return None
    
    def explain_code(
        self,
        code: str,
        max_new_tokens: int = 512,
        temperature: float = 0.7
    ) -> Optional[str]:
        """
        Jelaskan code
        
        Args:
            code: Code untuk dijelaskan
            max_new_tokens: Maksimal token untuk penjelasan
            temperature: Sampling temperature
            
        Returns:
            Penjelasan code atau None jika error
        """
        try:
            payload = {
                "prompt": code,
                "max_new_tokens": max_new_tokens,
                "temperature": temperature
            }
            
            response = requests.post(
                f"{self.base_url}/explain-code",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            result = response.json()
            return result['generated_text']
            
        except requests.exceptions.RequestException as e:
            log.error(f"Code explanation failed: {e}")
            return None


if __name__ == "__main__":
    # Example usage
    client = CodingAssistantClient()
    
    # Health check
    health = client.health_check()
    print(f"Health: {health}")
    
    # Generate code
    prompt = "Buatkan fungsi Python untuk merge sort"
    result = client.generate_code(prompt)
    
    if result:
        print(f"\nPrompt: {prompt}")
        print(f"\nGenerated Code:\n{result}")
