"""
Teacher-Student Learning untuk distillation
"""
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Optional, Dict, Any
from src.utils.logger import log
from src.utils.config import get_config


class TeacherModel:
    """
    Model teacher untuk knowledge distillation
    
    Attributes:
        model_name (str): Nama model teacher
        model: Model teacher yang sudah di-load
        tokenizer: Tokenizer untuk model
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Inisialisasi teacher model
        
        Args:
            model_name: Nama model teacher dari Hugging Face
        """
        self.config = get_config()
        self.model_name = model_name or self.config.get('model.teacher_model')
        
        log.info(f"Memuat teacher model: {self.model_name}")
        
        # Load tokenizer dan model
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            device_map="auto",
            torch_dtype=torch.bfloat16,
            trust_remote_code=True
        )
        
        self.model.eval()
        log.info("Teacher model siap")
    
    @torch.no_grad()
    def get_soft_labels(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
        temperature: float = 2.0
    ) -> torch.Tensor:
        """
        Dapatkan soft labels dari teacher model
        
        Args:
            input_ids: Input token IDs
            attention_mask: Attention mask
            temperature: Temperature untuk softmax
            
        Returns:
            Soft labels (probabilities)
        """
        outputs = self.model(
            input_ids=input_ids,
            attention_mask=attention_mask
        )
        
        # Apply temperature scaling
        logits = outputs.logits / temperature
        soft_labels = F.softmax(logits, dim=-1)
        
        return soft_labels


class DistillationLoss:
    """
    Custom loss untuk knowledge distillation
    
    Kombinasi dari:
    1. Cross-Entropy Loss (student vs ground truth)
    2. KL Divergence Loss (student vs teacher)
    """
    
    def __init__(self, temperature: float = 2.0, alpha: float = 0.5):
        """
        Inisialisasi distillation loss
        
        Args:
            temperature: Temperature untuk softmax
            alpha: Balance factor (0-1) antara CE dan KL loss
                  alpha=0: hanya CE loss
                  alpha=1: hanya distillation loss
        """
        self.temperature = temperature
        self.alpha = alpha
    
    def __call__(
        self,
        student_logits: torch.Tensor,
        labels: torch.Tensor,
        teacher_soft_labels: Optional[torch.Tensor] = None
    ) -> Dict[str, torch.Tensor]:
        """
        Hitung distillation loss
        
        Args:
            student_logits: Logits dari student model
            labels: Ground truth labels
            teacher_soft_labels: Soft labels dari teacher model
            
        Returns:
            Dictionary berisi loss components
        """
        # Cross-Entropy Loss
        ce_loss = F.cross_entropy(
            student_logits.view(-1, student_logits.size(-1)),
            labels.view(-1),
            ignore_index=-100
        )
        
        if teacher_soft_labels is None:
            # Tidak ada distillation, hanya CE loss
            return {
                'loss': ce_loss,
                'ce_loss': ce_loss,
                'distillation_loss': torch.tensor(0.0)
            }
        
        # Distillation Loss (KL Divergence)
        student_soft = F.log_softmax(student_logits / self.temperature, dim=-1)
        
        # KL divergence
        kl_loss = F.kl_div(
            student_soft,
            teacher_soft_labels,
            reduction='batchmean'
        ) * (self.temperature ** 2)
        
        # Combined loss
        total_loss = (1 - self.alpha) * ce_loss + self.alpha * kl_loss
        
        return {
            'loss': total_loss,
            'ce_loss': ce_loss,
            'distillation_loss': kl_loss
        }


def create_distillation_trainer_callback(teacher_model: TeacherModel, temperature: float = 2.0):
    """
    Buat callback untuk Trainer yang menggunakan teacher model
    
    Args:
        teacher_model: Instance TeacherModel
        temperature: Temperature untuk distillation
        
    Returns:
        Callback function
    """
    from transformers import TrainerCallback
    
    class DistillationCallback(TrainerCallback):
        """Callback untuk distillation training"""
        
        def on_step_begin(self, args, state, control, **kwargs):
            """Called at the beginning of a training step"""
            pass
        
        def on_log(self, args, state, control, logs=None, **kwargs):
            """Called after logging"""
            if logs is not None and 'distillation_loss' in logs:
                log.info(
                    f"Step {state.global_step}: "
                    f"Loss={logs['loss']:.4f}, "
                    f"CE={logs.get('ce_loss', 0):.4f}, "
                    f"Distill={logs.get('distillation_loss', 0):.4f}"
                )
    
    return DistillationCallback()
