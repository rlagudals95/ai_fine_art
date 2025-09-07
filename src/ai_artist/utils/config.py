"""설정 관리 모듈"""

import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = "config.yaml") -> Dict[str, Any]:
    """설정 파일 로드"""
    config_file = Path(config_path)
    
    if not config_file.exists():
        # 기본 설정 반환
        return {
            "app": {"name": "AI Artist", "version": "1.0.0"},
            "paths": {
                "models_dir": "models",
                "data_dir": "data", 
                "output_dir": "output"
            },
            "inference": {
                "default_steps": 20,
                "default_guidance_scale": 7.0,
                "default_resolution": 512
            }
        }
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"설정 파일 로드 실패: {e}")
        return {}
