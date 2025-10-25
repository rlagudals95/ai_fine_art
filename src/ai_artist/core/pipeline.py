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
                 steps: int = 30,
                 guidance_scale: float = 12.0,
                 controlnet_strength: float = 0.6,
                 lora_scale: float = 1.2) -> Image.Image:
        """이미지 스타일 변환"""
        
        logger.info(f"스타일 변환 시작: {style_name}")
        
        if self.demo_mode:
            # 데모 모드: 간단한 이미지 처리만 수행
            return self._demo_process(input_image, style_name)
        
        try:
            # 1. LoRA 모델 로드 (중요!)
            lora_loaded = self._load_lora_for_style(style_name, lora_scale)
            if lora_loaded:
                logger.success(f"✅ LoRA 모델 로드 완료: {style_name} (강도: {lora_scale})")
            else:
                logger.warning(f"⚠️  LoRA 모델을 찾을 수 없음: {style_name}, 베이스 모델만 사용")
            
            # 2. 이미지 전처리 (1024x1024로 리사이즈)
            processed_image = self.image_processor.preprocess_for_model(input_image, size=1024)
            logger.info(f"이미지 전처리 완료: {processed_image.size}")
            
            # 3. ControlNet용 Canny 엣지 검출 (원본 구조 파악용)
            control_image = self.canny_detector(processed_image)
            logger.info("Canny 엣지 검출 완료")
            
            # 4. 스타일별 최적화된 프롬프트 생성
            full_prompt = self._create_style_prompt(style_name, prompt)
            negative_prompt = "photorealistic, photograph, realistic, photo, camera, lens, bokeh, 3d render"
            
            logger.info(f"프롬프트: {full_prompt}")
            logger.info(f"네거티브: {negative_prompt}")
            
            # 5. SDXL + ControlNet + LoRA로 이미지 생성
            with torch.no_grad():
                result = self.controlnet_pipeline(
                    prompt=full_prompt,
                    negative_prompt=negative_prompt,
                    image=control_image,
                    num_inference_steps=steps,
                    guidance_scale=guidance_scale,
                    controlnet_conditioning_scale=controlnet_strength,
                    height=1024,
                    width=1024,
                    cross_attention_kwargs={"scale": lora_scale} if lora_loaded else None
                )
            
            result_image = result.images[0]
            
            # LoRA 언로드 (메모리 절약)
            if lora_loaded:
                self._unload_lora()
            
            logger.success("🎨 AI 스타일 변환 완료!")
            return result_image
            
        except Exception as e:
            logger.error(f"스타일 변환 실패: {e}")
            import traceback
            traceback.print_exc()
            logger.info("데모 모드로 폴백합니다.")
            return self._demo_process(input_image, style_name)
    
    def _load_lora_for_style(self, style_name: str, lora_scale: float = 1.0) -> bool:
        """스타일에 맞는 LoRA 모델 로드"""
        lora_dir = self.models_dir / "loras"
        
        # LoRA 모델 경로 후보들
        lora_candidates = [
            lora_dir / f"{style_name}.safetensors",
            lora_dir / f"{style_name}_lora" / "adapter_model.safetensors",
            lora_dir / f"{style_name}_lora",
        ]
        
        for lora_path in lora_candidates:
            if lora_path.exists():
                try:
                    logger.info(f"LoRA 모델 로드 중: {lora_path}")
                    self.controlnet_pipeline.load_lora_weights(str(lora_path.parent if lora_path.is_file() else lora_path))
                    return True
                except Exception as e:
                    logger.warning(f"LoRA 로드 실패: {e}")
                    continue
        
        return False
    
    def _unload_lora(self):
        """LoRA 모델 언로드"""
        try:
            self.controlnet_pipeline.unload_lora_weights()
            logger.info("LoRA 모델 언로드 완료")
        except Exception as e:
            logger.warning(f"LoRA 언로드 실패: {e}")
    
    def _create_style_prompt(self, style_name: str, user_prompt: str) -> str:
        """스타일별 최적화된 프롬프트 생성"""
        
        # seongryul 스타일 (수채화 일러스트레이션)
        if "seongryul" in style_name.lower():
            return (f"beautiful watercolor illustration, painted artwork, "
                   f"soft pastel colors, fresh and vibrant palette, "
                   f"artistic brush strokes, gentle color gradients, "
                   f"dreamy atmosphere, illustration style, "
                   f"{user_prompt}, masterpiece, high quality")
        
        # 일반 스타일 프롬프트
        style_prompts = {
            "oil_painting": f"oil painting, thick brush strokes, {user_prompt}, masterpiece, artistic",
            "watercolor": f"watercolor painting, soft colors, gentle strokes, {user_prompt}, artistic",
            "sketch": f"pencil sketch, hand drawn, artistic drawing, {user_prompt}",
            "anime": f"anime style, manga art, colorful, {user_prompt}, high quality",
            "cartoon": f"cartoon style, illustration, vibrant colors, {user_prompt}",
        }
        
        return style_prompts.get(style_name, f"artistic illustration, {user_prompt}, masterpiece, high quality")
    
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
