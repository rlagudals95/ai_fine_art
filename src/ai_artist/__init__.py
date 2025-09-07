"""
AI Artist - 스타일 변환 도구

Apple Silicon 맥북에 최적화된 AI 기반 예술 스타일 변환 도구입니다.
"""

__version__ = "1.0.0"
__author__ = "AI Artist Team"
__email__ = "contact@ai-artist.com"

from .core.pipeline import StyleTransferPipeline
from .core.models import ModelManager
from .training.trainer import LoRATrainer

__all__ = [
    "StyleTransferPipeline",
    "ModelManager", 
    "LoRATrainer",
]
