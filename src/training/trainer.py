"""
Training pipeline untuk AI Coding Assistant
"""
import os
import torch
from transformers import (
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling
)
from typing import Optional
from src.models.model import CodingAssistantModel
from src.models.teacher_student import TeacherModel, DistillationLoss, create_distillation_trainer_callback
from src.utils.logger import log
from src.utils.config import get_config
from src.utils.data_utils import DataProcessor


class CodingAssistantTrainer:
    """
    Trainer untuk AI Coding Assistant dengan support untuk:
    - LoRA fine-tuning
    - Knowledge distillation dari teacher model
    - Multi-GPU training
    """
    
    def __init__(
        self,
        output_dir: str = "./checkpoints",
        use_teacher: bool = True
    ):
        """
        Inisialisasi trainer
        
        Args:
            output_dir: Direktori untuk menyimpan checkpoints
            use_teacher: Apakah menggunakan teacher model untuk distillation
        """
        self.config = get_config()
        self.output_dir = output_dir
        self.use_teacher = use_teacher and self.config.get('training.distillation.enabled', False)
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        log.info("Inisialisasi CodingAssistantTrainer")
        
        # Initialize model
        self.model = None
        self.teacher_model = None
        self.tokenizer = None
        
    def setup_model(self):
        """Setup student model dan teacher model (jika enabled)"""
        log.info("Setup model...")
        
        # Initialize student model
        self.model = CodingAssistantModel(
            load_in_4bit=True,
            use_lora=True
        )
        self.tokenizer = self.model.tokenizer
        
        # Initialize teacher model jika enabled
        if self.use_teacher:
            log.info("Mengaktifkan knowledge distillation dengan teacher model")
            self.teacher_model = TeacherModel()
    
    def prepare_training_args(self) -> TrainingArguments:
        """
        Prepare training arguments dari konfigurasi
        
        Returns:
            TrainingArguments instance
        """
        train_config = self.config['training']
        
        training_args = TrainingArguments(
            output_dir=self.output_dir,
            num_train_epochs=train_config['num_epochs'],
            per_device_train_batch_size=train_config['per_device_train_batch_size'],
            per_device_eval_batch_size=train_config['per_device_eval_batch_size'],
            gradient_accumulation_steps=train_config['gradient_accumulation_steps'],
            learning_rate=train_config['learning_rate'],
            warmup_ratio=train_config['warmup_ratio'],
            weight_decay=train_config['weight_decay'],
            max_grad_norm=train_config['max_grad_norm'],
            
            # Optimizer
            optim=train_config['optim'],
            lr_scheduler_type=train_config['lr_scheduler_type'],
            
            # Logging & Checkpointing
            logging_dir=self.config.get('logging.file.path', './logs'),
            logging_steps=train_config['logging_steps'],
            save_steps=train_config['save_steps'],
            eval_steps=train_config['eval_steps'],
            save_total_limit=train_config['save_total_limit'],
            evaluation_strategy="steps",
            save_strategy="steps",
            
            # Training optimizations
            fp16=train_config['fp16'],
            bf16=train_config['bf16'],
            gradient_checkpointing=train_config['gradient_checkpointing'],
            
            # Other
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            push_to_hub=False,
            report_to=["tensorboard", "wandb"] if os.getenv('WANDB_API_KEY') else ["tensorboard"],
        )
        
        return training_args
    
    def train(
        self,
        train_dataset,
        eval_dataset,
        resume_from_checkpoint: Optional[str] = None
    ):
        """
        Mulai training
        
        Args:
            train_dataset: Dataset untuk training
            eval_dataset: Dataset untuk evaluation
            resume_from_checkpoint: Path ke checkpoint untuk melanjutkan training
        """
        log.info("Memulai training...")
        
        # Setup model jika belum
        if self.model is None:
            self.setup_model()
        
        # Prepare training arguments
        training_args = self.prepare_training_args()
        
        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False  # Causal LM, bukan masked LM
        )
        
        # Custom trainer dengan distillation
        if self.use_teacher:
            trainer = self._create_distillation_trainer(
                training_args,
                train_dataset,
                eval_dataset,
                data_collator
            )
        else:
            trainer = Trainer(
                model=self.model.model,
                args=training_args,
                train_dataset=train_dataset,
                eval_dataset=eval_dataset,
                data_collator=data_collator,
            )
        
        # Train
        log.info("Starting training loop...")
        trainer.train(resume_from_checkpoint=resume_from_checkpoint)
        
        # Save final model
        final_model_path = os.path.join(self.output_dir, "final_model")
        self.model.save_model(final_model_path)
        
        log.info(f"Training selesai! Model disimpan di {final_model_path}")
        
        return trainer
    
    def _create_distillation_trainer(
        self,
        training_args,
        train_dataset,
        eval_dataset,
        data_collator
    ):
        """
        Buat trainer dengan knowledge distillation
        
        Args:
            training_args: Training arguments
            train_dataset: Training dataset
            eval_dataset: Evaluation dataset
            data_collator: Data collator
            
        Returns:
            Custom Trainer instance
        """
        distill_config = self.config['training']['distillation']
        
        # Custom trainer class dengan distillation
        class DistillationTrainer(Trainer):
            def __init__(self, teacher_model, distillation_loss, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.teacher_model = teacher_model
                self.distillation_loss = distillation_loss
            
            def compute_loss(self, model, inputs, return_outputs=False):
                """Override compute_loss untuk distillation"""
                labels = inputs.get("labels")
                
                # Forward pass student
                outputs = model(**inputs)
                student_logits = outputs.get("logits")
                
                # Get teacher soft labels
                with torch.no_grad():
                    teacher_soft_labels = self.teacher_model.get_soft_labels(
                        inputs["input_ids"],
                        inputs["attention_mask"],
                        temperature=self.distillation_loss.temperature
                    )
                
                # Calculate distillation loss
                loss_dict = self.distillation_loss(
                    student_logits,
                    labels,
                    teacher_soft_labels
                )
                
                # Log individual losses
                self.log({
                    "ce_loss": loss_dict['ce_loss'].item(),
                    "distillation_loss": loss_dict['distillation_loss'].item()
                })
                
                return (loss_dict['loss'], outputs) if return_outputs else loss_dict['loss']
        
        # Create distillation loss
        distillation_loss = DistillationLoss(
            temperature=distill_config['temperature'],
            alpha=distill_config['alpha']
        )
        
        # Create trainer
        trainer = DistillationTrainer(
            teacher_model=self.teacher_model,
            distillation_loss=distillation_loss,
            model=self.model.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            data_collator=data_collator,
        )
        
        # Add callback
        callback = create_distillation_trainer_callback(
            self.teacher_model,
            temperature=distill_config['temperature']
        )
        trainer.add_callback(callback)
        
        return trainer


def tokenize_dataset(dataset, tokenizer, max_length: int = 2048):
    """
    Tokenize dataset untuk training
    
    Args:
        dataset: HuggingFace Dataset
        tokenizer: Tokenizer instance
        max_length: Maksimal panjang sequence
        
    Returns:
        Tokenized dataset
    """
    log.info("Tokenizing dataset...")
    
    def tokenize_function(examples):
        # Tokenize
        result = tokenizer(
            examples["text"],
            truncation=True,
            max_length=max_length,
            padding=False,  # Dynamic padding di data collator
        )
        
        # Labels sama dengan input_ids untuk causal LM
        result["labels"] = result["input_ids"].copy()
        
        return result
    
    tokenized_dataset = dataset.map(
        tokenize_function,
        batched=True,
        remove_columns=dataset["train"].column_names,
        desc="Tokenizing dataset"
    )
    
    log.info("Dataset tokenization selesai")
    return tokenized_dataset


if __name__ == "__main__":
    # Example usage
    from src.utils.data_utils import DataProcessor
    
    # Prepare data
    processor = DataProcessor()
    processor.create_sample_dataset("./src/data/code_instructions.json")
    
    dataset = processor.prepare_dataset(
        data_sources=[
            {
                "name": "code_instructions",
                "path": "./src/data/code_instructions.json",
                "weight": 1.0
            }
        ]
    )
    
    # Initialize trainer
    trainer = CodingAssistantTrainer(
        output_dir="./checkpoints",
        use_teacher=False  # Set True untuk menggunakan distillation
    )
    
    # Setup model
    trainer.setup_model()
    
    # Tokenize dataset
    tokenized_dataset = tokenize_dataset(
        dataset,
        trainer.tokenizer,
        max_length=2048
    )
    
    # Train
    trainer.train(
        train_dataset=tokenized_dataset["train"],
        eval_dataset=tokenized_dataset["validation"]
    )
