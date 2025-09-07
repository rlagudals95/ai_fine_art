"""이미지 처리 유틸리티"""

import cv2
import numpy as np
from PIL import Image
from typing import Tuple, Optional


class ImageProcessor:
    """이미지 전처리 및 후처리 클래스"""
    
    @staticmethod
    def resize_image(image: Image.Image, target_size: int = 512) -> Image.Image:
        """이미지 리사이즈 (비율 유지)"""
        w, h = image.size
        
        # 짧은 변을 target_size로 맞춤
        if w < h:
            new_w = target_size
            new_h = int(h * target_size / w)
        else:
            new_h = target_size
            new_w = int(w * target_size / h)
        
        return image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    @staticmethod
    def center_crop(image: Image.Image, size: Tuple[int, int]) -> Image.Image:
        """중앙 크롭"""
        w, h = image.size
        target_w, target_h = size
        
        left = (w - target_w) // 2
        top = (h - target_h) // 2
        right = left + target_w
        bottom = top + target_h
        
        return image.crop((left, top, right, bottom))
    
    @staticmethod
    def extract_canny_edges(image: Image.Image, 
                          low_threshold: int = 100, 
                          high_threshold: int = 200) -> Image.Image:
        """Canny 엣지 추출"""
        # PIL to OpenCV
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # 그레이스케일 변환
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # Canny 엣지 검출
        edges = cv2.Canny(gray, low_threshold, high_threshold)
        
        # 3채널로 변환
        edges_3ch = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        
        return Image.fromarray(edges_3ch)
    
    @staticmethod
    def preprocess_for_model(image: Image.Image, size: int = 512) -> Image.Image:
        """모델 입력용 전처리"""
        # 리사이즈
        image = ImageProcessor.resize_image(image, size)
        
        # 정사각형으로 크롭
        image = ImageProcessor.center_crop(image, (size, size))
        
        return image
