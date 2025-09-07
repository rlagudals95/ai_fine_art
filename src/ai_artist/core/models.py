"""모델 관리 모듈"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from loguru import logger


class ModelManager:
    """모델 파일 관리 클래스"""
    
    def __init__(self, models_dir: str = "models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        # 서브 디렉토리 생성
        (self.models_dir / "checkpoints").mkdir(exist_ok=True)
        (self.models_dir / "loras").mkdir(exist_ok=True)
        (self.models_dir / "controlnet").mkdir(exist_ok=True)
        (self.models_dir / "vae").mkdir(exist_ok=True)
    
    def list_base_models(self) -> List[str]:
        """베이스 모델 목록 반환"""
        checkpoint_dir = self.models_dir / "checkpoints"
        models = []
        
        for file in checkpoint_dir.glob("*.safetensors"):
            models.append(file.stem)
        
        for file in checkpoint_dir.glob("*.ckpt"):
            models.append(file.stem)
            
        return models
    
    def list_lora_models(self) -> List[str]:
        """LoRA 모델 목록 반환"""
        lora_dir = self.models_dir / "loras"
        models = []
        
        for file in lora_dir.glob("*.safetensors"):
            models.append(file.stem)
            
        return models
    
    def get_model_path(self, model_type: str, model_name: str) -> Optional[Path]:
        """모델 파일 경로 반환"""
        type_dirs = {
            "checkpoint": "checkpoints",
            "lora": "loras", 
            "controlnet": "controlnet",
            "vae": "vae"
        }
        
        if model_type not in type_dirs:
            logger.error(f"알 수 없는 모델 타입: {model_type}")
            return None
        
        model_dir = self.models_dir / type_dirs[model_type]
        
        # .safetensors 우선 검색
        safetensors_path = model_dir / f"{model_name}.safetensors"
        if safetensors_path.exists():
            return safetensors_path
        
        # .ckpt 검색
        ckpt_path = model_dir / f"{model_name}.ckpt"
        if ckpt_path.exists():
            return ckpt_path
        
        # 디렉토리 검색 (ControlNet 등)
        dir_path = model_dir / model_name
        if dir_path.is_dir():
            return dir_path
        
        logger.warning(f"모델을 찾을 수 없음: {model_type}/{model_name}")
        return None
    
    def check_required_models(self) -> Dict[str, bool]:
        """필수 모델 존재 여부 확인"""
        required_models = {
            "sdxl_base": self.get_model_path("checkpoint", "sdxl_base_1.0") is not None,
            "controlnet_canny": self.get_model_path("controlnet", "controlnet-canny-sdxl-1.0") is not None,
        }
        
        return required_models
    
    def get_model_info(self) -> Dict:
        """모델 정보 요약"""
        return {
            "base_models": self.list_base_models(),
            "lora_models": self.list_lora_models(),
            "required_models": self.check_required_models(),
            "models_dir": str(self.models_dir)
        }
