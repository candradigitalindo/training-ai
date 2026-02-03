"""
Models package untuk AI Coding Assistant
"""
from .model import CodingAssistantModel
from .teacher_student import TeacherModel, DistillationLoss, create_distillation_trainer_callback

__all__ = [
    'CodingAssistantModel',
    'TeacherModel',
    'DistillationLoss',
    'create_distillation_trainer_callback'
]
