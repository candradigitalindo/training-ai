"""
Model wrapper untuk AI Coding Assistant
Mendukung loading model dengan LoRA dan quantization
"""
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from typing import Optional
from src.utils.logger import log
from src.utils.config import get_config


class CodingAssistantModel:
    """
    Kelas wrapper untuk model AI Coding Assistant
    
    Attributes:
        model_name (str): Nama model dari Hugging Face
        model: Model yang sudah di-load
        tokenizer: Tokenizer untuk model
        config: Konfigurasi aplikasi
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        model_path: Optional[str] = None,
        load_in_4bit: bool = True,
        use_lora: bool = True
    ):
        """
        Inisialisasi model
        
        Args:
            model_name: Nama model dari Hugging Face Hub
            model_path: Path to trained model checkpoint (for inference)
            load_in_4bit: Apakah menggunakan 4-bit quantization
            use_lora: Apakah menggunakan LoRA untuk efficient training
        """
        self.config = get_config()
        
        # If model_path provided, load from checkpoint
        if model_path:
            self.model_name = model_path
            self.is_checkpoint = True
        else:
            self.model_name = model_name or self.config.get('model.base_model')
            self.is_checkpoint = False
        
        self.load_in_4bit = load_in_4bit
        self.use_lora = use_lora
        
        log.info(f"Inisialisasi model: {self.model_name}")
        
        # Load tokenizer
        self.tokenizer = self._load_tokenizer()
        
        # Load model
        self.model = self._load_model()
        
        # Apply LoRA jika enabled dan bukan checkpoint
        if use_lora and not self.is_checkpoint:
            self.model = self._apply_lora()
        
        log.info("Model berhasil dimuat")
    
    def _load_tokenizer(self):
        """
        Load tokenizer dari Hugging Face
        
        Returns:
            Tokenizer instance
        """
        log.info("Memuat tokenizer...")
        
        tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )
        
        # Set padding token jika belum ada
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            tokenizer.pad_token_id = tokenizer.eos_token_id
        
        return tokenizer
    
    def _load_model(self):
        """
        Load model dengan konfigurasi quantization
        
        Returns:
            Model instance
        """
        log.info("Memuat model...")
        
        # Konfigurasi quantization
        if self.load_in_4bit:
            quant_config = self.config['model']['quantization']
            
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=quant_config['load_in_4bit'],
                bnb_4bit_compute_dtype=getattr(torch, quant_config['bnb_4bit_compute_dtype']),
                bnb_4bit_use_double_quant=quant_config['bnb_4bit_use_double_quant'],
                bnb_4bit_quant_type=quant_config['bnb_4bit_quant_type']
            )
            
            model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                quantization_config=bnb_config,
                device_map="auto",
                trust_remote_code=True,
                torch_dtype=torch.bfloat16
            )
        else:
            model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                device_map="auto",
                trust_remote_code=True,
                torch_dtype=torch.bfloat16
            )
        
        return model
    
    def _apply_lora(self):
        """
        Apply LoRA configuration ke model
        
        Returns:
            Model dengan LoRA
        """
        log.info("Menerapkan LoRA configuration...")
        
        # Prepare model untuk k-bit training
        if self.load_in_4bit:
            self.model = prepare_model_for_kbit_training(self.model)
        
        # Konfigurasi LoRA
        lora_config_dict = self.config['model']['lora']
        
        lora_config = LoraConfig(
            r=lora_config_dict['r'],
            lora_alpha=lora_config_dict['lora_alpha'],
            lora_dropout=lora_config_dict['lora_dropout'],
            target_modules=lora_config_dict['target_modules'],
            bias=lora_config_dict['bias'],
            task_type=lora_config_dict['task_type']
        )
        
        # Apply LoRA
        model = get_peft_model(self.model, lora_config)
        
        # Print trainable parameters
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        all_params = sum(p.numel() for p in model.parameters())
        trainable_percent = 100 * trainable_params / all_params
        
        log.info(f"Trainable parameters: {trainable_params:,} / {all_params:,} ({trainable_percent:.2f}%)")
        
        return model
    
    def generate_code(
        self,
        prompt: str,
        max_length: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.95,
        top_k: int = 50,
        repetition_penalty: float = 1.1
    ) -> str:
        """
        Generate code from prompt (alias for generate, for RAG compatibility)
        
        Args:
            prompt: Input prompt
            max_length: Maximum total length (input + output)
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            top_k: Top-k sampling parameter
            repetition_penalty: Penalty for repeated tokens
            
        Returns:
            Generated code
        """
        # Calculate max_new_tokens based on input length
        inputs = self.tokenizer(prompt, return_tensors="pt")
        input_length = inputs['input_ids'].shape[1]
        max_new_tokens = max(1, max_length - input_length)
        
        return self.generate(
            prompt=prompt,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            repetition_penalty=repetition_penalty
        )
    
    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 512,
        temperature: float = 0.7,
        top_p: float = 0.95,
        top_k: int = 50,
        repetition_penalty: float = 1.1
    ) -> str:
        """
        Generate response dari prompt
        
        Args:
            prompt: Input prompt
            max_new_tokens: Maksimal token yang di-generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            top_k: Top-k sampling parameter
            repetition_penalty: Penalti untuk token yang berulang
            
        Returns:
            Generated text
        """
        # Tokenize input
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=self.config.get('data.max_length', 2048)
        ).to(self.model.device)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
                repetition_penalty=repetition_penalty,
                do_sample=True,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode output
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove prompt dari output
        if generated_text.startswith(prompt):
            generated_text = generated_text[len(prompt):].strip()
        
        return generated_text
    
    def save_model(self, output_dir: str):
        """
        Simpan model dan tokenizer
        
        Args:
            output_dir: Direktori output
        """
        log.info(f"Menyimpan model ke {output_dir}")
        
        self.model.save_pretrained(output_dir)
        self.tokenizer.save_pretrained(output_dir)
        
        log.info("Model berhasil disimpan")
    
    @classmethod
    def from_pretrained(cls, model_path: str):
        """
        Load model yang sudah di-train
        
        Args:
            model_path: Path ke model yang sudah disimpan
            
        Returns:
            Instance CodingAssistantModel
        """
        log.info(f"Memuat model dari {model_path}")
        
        instance = cls.__new__(cls)
        instance.config = get_config()
        instance.model_name = model_path
        
        # Load tokenizer dan model
        instance.tokenizer = AutoTokenizer.from_pretrained(model_path)
        instance.model = AutoModelForCausalLM.from_pretrained(
            model_path,
            device_map="auto",
            torch_dtype=torch.bfloat16
        )
        
        return instance
