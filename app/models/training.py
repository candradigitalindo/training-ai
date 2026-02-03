from datetime import datetime
from typing import List

from pydantic import BaseModel  # type: ignore


class TrainingConfig(BaseModel):
    project_name: str
    base_model: str
    dataset: str
    batch_size: int
    gradient_accumulation_steps: int
    learning_rate: float
    lora_r: int
    lora_alpha: int
    lora_dropout: float
    precision: str
    max_steps: int
    warmup_steps: int
    tools: List[str]


class TrainingMetrics(BaseModel):
    step: int
    loss: float
    lr: float
    throughput: float
    tokens_per_sec: float
    eval_loss: float
    eval_perplexity: float


class TrainingStatus(BaseModel):
    status: str
    progress: float
    started_at: datetime
    updated_at: datetime
    eta_minutes: int
    current_step: int
    max_steps: int
    metrics: List[TrainingMetrics]
