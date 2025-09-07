"""스타일 변환 파이프라인"""

import sys
import torch
from pathlib import Path
from PIL import Image
from typing import Optional, Dict, Any
from loguru import logger

try:
    from diffusers import StableDiffusionXLPipeline, ControlNetModel, StableDiffusionXLControlNetPipeline
    from controlnet_aux import CannyDetector
    DIFFUSERS_AVAILABLE = True
except ImportError:
    logger.warning("diffusers 또는 controlnet_aux를 가져올 수 없습니다. 데모 모드로 실행됩니다.")
    DIFFUSERS_AVAILABLE = False

from ..utils.image_utils import ImageProcessor


class StyleTransferPipeline:
    """스타일 변환 파이프라인 (실제 AI 버전)"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.image_processor = ImageProcessor()
        
        # 모델 경로 설정
        self.models_dir = Path(config.get("models_dir", "models"))
        self.base_model_path = self.models_dir / "checkpoints" / "sdxl_base_1.0.safetensors"
        self.controlnet_path = self.models_dir / "controlnet" / "controlnet-canny-sdxl-1.0"
        
        # 모델 인스턴스
        self.pipeline = None
        self.controlnet_pipeline = None
        self.canny_detector = None
        
        # 모델 존재 여부 확인
        self.demo_mode = not (DIFFUSERS_AVAILABLE and self.base_model_path.exists() and self.controlnet_path.exists())
        
        if self.demo_mode:
            logger.warning("필수 모델이 없거나 의존성이 부족합니다. 데모 모드로 실행됩니다.")
        else:
            logger.info("실제 AI 모델로 StyleTransferPipeline 초기화 중...")
            self.load_models()
    
    def load_models(self):
        """모델 로드"""
        if self.demo_mode:
            logger.info("데모 모드: 실제 모델 로드 생략")
            return True
        
        try:
            logger.info("SDXL 베이스 모델 로드 중...")
            
            # ControlNet 모델 로드
            controlnet = ControlNetModel.from_pretrained(
                str(self.controlnet_path),
                torch_dtype=torch.float16,
                use_safetensors=True
            )
            
            # SDXL + ControlNet 파이프라인 생성
            self.controlnet_pipeline = StableDiffusionXLControlNetPipeline.from_single_file(
                str(self.base_model_path),
                controlnet=controlnet,
                torch_dtype=torch.float16,
                use_safetensors=True
            )
            
            # MPS (Metal Performance Shaders) 사용 (Apple Silicon)
            if torch.backends.mps.is_available():
                self.controlnet_pipeline = self.controlnet_pipeline.to("mps")
                logger.info("MPS (Metal) 가속 활성화")
            else:
                logger.warning("MPS를 사용할 수 없습니다. CPU로 실행됩니다.")
            
            # Canny 검출기 초기화
            self.canny_detector = CannyDetector()
            
            logger.success("모든 모델 로드 완료!")
            return True
            
        except Exception as e:
            logger.error(f"모델 로드 실패: {e}")
            self.demo_mode = True
            return False
    
    def generate(self, 
                 input_image: Image.Image,
                 style_name: str = "default",
                 prompt: str = "artistic style",
                 steps: int = 20,
                 guidance_scale: float = 7.0,
                 controlnet_strength: float = 1.0) -> Image.Image:
        """이미지 스타일 변환"""
        
        logger.info(f"스타일 변환 시작: {style_name}")
        
        if self.demo_mode:
            # 데모 모드: 간단한 이미지 처리만 수행
            return self._demo_process(input_image, style_name)
        
        try:
            # 1. 이미지 전처리 (1024x1024로 리사이즈)
            processed_image = self.image_processor.preprocess_for_model(input_image, size=1024)
            logger.info(f"이미지 전처리 완료: {processed_image.size}")
            
            # 2. ControlNet용 Canny 엣지 검출
            control_image = self.canny_detector(processed_image)
            logger.info("Canny 엣지 검출 완료")
            
            # 3. 프롬프트 생성
            if style_name == "oil_painting":
                full_prompt = f"oil painting, {prompt}, masterpiece, high quality, detailed"
            elif style_name == "watercolor":
                full_prompt = f"watercolor painting, {prompt}, soft colors, artistic"
            elif style_name == "sketch":
                full_prompt = f"pencil sketch, {prompt}, black and white, artistic drawing"
            else:
                full_prompt = f"artistic style, {prompt}, high quality, masterpiece"
            
            logger.info(f"프롬프트: {full_prompt}")
            
            # 4. SDXL + ControlNet으로 이미지 생성
            with torch.no_grad():
                result = self.controlnet_pipeline(
                    prompt=full_prompt,
                    image=control_image,
                    num_inference_steps=steps,
                    guidance_scale=guidance_scale,
                    controlnet_conditioning_scale=controlnet_strength,
                    height=1024,
                    width=1024
                )
            
            result_image = result.images[0]
            logger.success("AI 스타일 변환 완료!")
            return result_image
            
        except Exception as e:
            logger.error(f"스타일 변환 실패: {e}")
            logger.info("데모 모드로 폴백합니다.")
            return self._demo_process(input_image, style_name)
    
    def _demo_process(self, image: Image.Image, style_name: str) -> Image.Image:
        """데모용 이미지 처리"""
        logger.info(f"데모 처리 중: {style_name}")
        
        # 간단한 이미지 변환 (예: 엣지 검출)
        if style_name == "edges":
            return self.image_processor.extract_canny_edges(image)
        elif style_name == "resize":
            return self.image_processor.preprocess_for_model(image)
        else:
            # 기본: 원본 이미지 반환
            return image
    
    def list_available_styles(self) -> list:
        """사용 가능한 스타일 목록"""
        if self.demo_mode:
            return ["default", "edges", "resize"]
        
        # 실제 AI 모드에서 사용 가능한 스타일들
        return ["oil_painting", "watercolor", "sketch", "default"]
