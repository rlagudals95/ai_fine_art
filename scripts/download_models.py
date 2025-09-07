#!/usr/bin/env python3
"""
기본 모델 다운로드 스크립트

SDXL 베이스 모델과 필수 ControlNet 모델을 다운로드합니다.
"""

import os
import sys
from pathlib import Path
from typing import Dict, List
import requests
from tqdm import tqdm
from huggingface_hub import hf_hub_download, snapshot_download
from loguru import logger

# 다운로드할 모델 목록
MODELS_CONFIG = {
    "sdxl_base": {
        "repo_id": "stabilityai/stable-diffusion-xl-base-1.0",
        "filename": "sd_xl_base_1.0.safetensors",
        "local_path": "models/checkpoints/sdxl_base_1.0.safetensors",
        "description": "SDXL 베이스 모델"
    },
    "sdxl_refiner": {
        "repo_id": "stabilityai/stable-diffusion-xl-refiner-1.0", 
        "filename": "sd_xl_refiner_1.0.safetensors",
        "local_path": "models/checkpoints/sdxl_refiner_1.0.safetensors",
        "description": "SDXL 리파이너 모델",
        "optional": True
    },
    "controlnet_canny": {
        "repo_id": "diffusers/controlnet-canny-sdxl-1.0",
        "local_path": "models/controlnet/controlnet-canny-sdxl-1.0",
        "description": "ControlNet Canny (SDXL)"
    },
    "controlnet_depth": {
        "repo_id": "diffusers/controlnet-depth-sdxl-1.0",
        "local_path": "models/controlnet/controlnet-depth-sdxl-1.0", 
        "description": "ControlNet Depth (SDXL)"
    },
    "vae": {
        "repo_id": "madebyollin/sdxl-vae-fp16-fix",
        "filename": "sdxl_vae.safetensors",
        "local_path": "models/vae/sdxl_vae.safetensors",
        "description": "SDXL VAE (FP16 수정 버전)"
    }
}


def download_file_with_progress(url: str, local_path: Path) -> bool:
    """진행률 표시와 함께 파일 다운로드"""
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        local_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(local_path, 'wb') as f, tqdm(
            desc=local_path.name,
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
        
        return True
        
    except Exception as e:
        logger.error(f"다운로드 실패 {url}: {e}")
        return False


def download_huggingface_model(repo_id: str, filename: str = None, local_path: str = None) -> bool:
    """Hugging Face Hub에서 모델 다운로드"""
    try:
        local_path = Path(local_path)
        local_path.parent.mkdir(parents=True, exist_ok=True)
        
        if filename:
            # 단일 파일 다운로드
            logger.info(f"다운로드 중: {repo_id}/{filename}")
            downloaded_path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                cache_dir=str(local_path.parent),
                local_dir=str(local_path.parent),
                local_dir_use_symlinks=False
            )
            
            # 파일을 지정된 위치로 이동
            if Path(downloaded_path) != local_path:
                import shutil
                shutil.move(downloaded_path, local_path)
                
        else:
            # 전체 저장소 다운로드
            logger.info(f"저장소 다운로드 중: {repo_id}")
            snapshot_download(
                repo_id=repo_id,
                local_dir=str(local_path),
                local_dir_use_symlinks=False
            )
        
        logger.success(f"다운로드 완료: {local_path}")
        return True
        
    except Exception as e:
        logger.error(f"Hugging Face 다운로드 실패 {repo_id}: {e}")
        return False


def check_model_exists(local_path: str) -> bool:
    """모델 파일이 이미 존재하는지 확인"""
    path = Path(local_path)
    if path.is_file():
        return True
    elif path.is_dir() and any(path.iterdir()):
        return True
    return False


def get_model_size(local_path: str) -> str:
    """모델 파일 크기 반환"""
    path = Path(local_path)
    if path.is_file():
        size = path.stat().st_size
    elif path.is_dir():
        size = sum(f.stat().st_size for f in path.rglob('*') if f.is_file())
    else:
        return "알 수 없음"
    
    # 바이트를 읽기 쉬운 형태로 변환
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"


def main():
    """메인 함수"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Artist 모델 다운로드")
    parser.add_argument(
        "--models", 
        nargs="+", 
        choices=list(MODELS_CONFIG.keys()) + ["all"],
        default=["all"],
        help="다운로드할 모델 선택"
    )
    parser.add_argument(
        "--force", 
        action="store_true",
        help="기존 파일이 있어도 다시 다운로드"
    )
    parser.add_argument(
        "--skip-optional",
        action="store_true", 
        help="선택적 모델 건너뛰기"
    )
    
    args = parser.parse_args()
    
    # 로깅 설정
    logger.remove()
    logger.add(sys.stderr, level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}")
    
    logger.info("AI Artist 모델 다운로드 시작")
    
    # 다운로드할 모델 결정
    if "all" in args.models:
        models_to_download = list(MODELS_CONFIG.keys())
    else:
        models_to_download = args.models
    
    # 선택적 모델 제외
    if args.skip_optional:
        models_to_download = [
            model for model in models_to_download 
            if not MODELS_CONFIG[model].get("optional", False)
        ]
    
    logger.info(f"다운로드할 모델: {', '.join(models_to_download)}")
    
    success_count = 0
    total_count = len(models_to_download)
    
    for model_name in models_to_download:
        config = MODELS_CONFIG[model_name]
        local_path = config["local_path"]
        
        logger.info(f"\n=== {config['description']} ===")
        
        # 기존 파일 확인
        if not args.force and check_model_exists(local_path):
            size = get_model_size(local_path)
            logger.info(f"이미 존재함: {local_path} ({size})")
            success_count += 1
            continue
        
        # 다운로드 실행
        try:
            success = download_huggingface_model(
                repo_id=config["repo_id"],
                filename=config.get("filename"),
                local_path=local_path
            )
            
            if success:
                size = get_model_size(local_path)
                logger.success(f"다운로드 완료: {local_path} ({size})")
                success_count += 1
            else:
                logger.error(f"다운로드 실패: {model_name}")
                
        except KeyboardInterrupt:
            logger.warning("사용자에 의해 중단됨")
            break
        except Exception as e:
            logger.error(f"예상치 못한 오류 {model_name}: {e}")
    
    # 결과 요약
    logger.info(f"\n=== 다운로드 완료 ===")
    logger.info(f"성공: {success_count}/{total_count}")
    
    if success_count == total_count:
        logger.success("모든 모델 다운로드 완료!")
        logger.info("이제 'ai-artist' 명령으로 애플리케이션을 실행할 수 있습니다.")
    else:
        logger.warning(f"{total_count - success_count}개 모델 다운로드 실패")
        logger.info("실패한 모델은 나중에 다시 시도하거나 수동으로 다운로드하세요.")
    
    return success_count == total_count


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
