#!/usr/bin/env python3
"""
AI Artist 파이프라인 테스트 스크립트

GUI 없이 AI 파이프라인만 테스트합니다.
"""

import sys
import os
from pathlib import Path
import numpy as np
from PIL import Image

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

def create_test_image():
    """테스트용 이미지 생성"""
    # 512x512 랜덤 이미지 생성
    array = np.random.randint(0, 255, (512, 512, 3), dtype=np.uint8)
    return Image.fromarray(array)

def test_pipeline():
    """파이프라인 테스트"""
    print("🧪 AI Artist 파이프라인 테스트 시작")
    print("=" * 50)
    
    try:
        # 설정 로드
        from ai_artist.utils.config import load_config
        from ai_artist.utils.logging import setup_logging
        from ai_artist.core.pipeline import StyleTransferPipeline
        
        # 로깅 설정
        setup_logging(level="INFO")
        
        # 설정 로드
        config = load_config()
        config["models_dir"] = "models"
        
        print("✅ 모듈 임포트 성공")
        
        # 파이프라인 초기화
        print("\n🔧 파이프라인 초기화 중...")
        pipeline = StyleTransferPipeline(config)
        
        print(f"📊 데모 모드: {pipeline.demo_mode}")
        print(f"🎨 사용 가능한 스타일: {pipeline.list_available_styles()}")
        
        # 테스트 이미지 생성
        print("\n🖼️  테스트 이미지 생성 중...")
        test_image = create_test_image()
        print(f"이미지 크기: {test_image.size}")
        
        # 스타일 변환 테스트
        if not pipeline.demo_mode:
            print("\n🎨 실제 AI 스타일 변환 테스트 중...")
            print("⚠️  이 과정은 시간이 걸릴 수 있습니다...")
            
            result = pipeline.generate(
                input_image=test_image,
                style_name="oil_painting",
                prompt="beautiful landscape",
                steps=10  # 빠른 테스트를 위해 적은 스텝
            )
            
            print(f"✅ AI 변환 완료! 결과 크기: {result.size}")
            
            # 결과 저장
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)
            result_path = output_dir / "ai_test_result.png"
            result.save(result_path)
            print(f"💾 결과 저장: {result_path}")
            
        else:
            print("\n🎨 데모 모드 테스트 중...")
            for style in pipeline.list_available_styles():
                result = pipeline.generate(
                    input_image=test_image,
                    style_name=style
                )
                print(f"✅ {style} 스타일 처리 완료")
        
        print("\n🎉 모든 테스트 완료!")
        return True
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """메인 함수"""
    success = test_pipeline()
    
    if success:
        print("\n✅ AI Artist 파이프라인이 정상적으로 작동합니다!")
        if Path("models/checkpoints/sdxl_base_1.0.safetensors").exists():
            print("🚀 실제 AI 모델이 준비되어 있습니다.")
        else:
            print("📝 데모 모드로 작동 중입니다.")
    else:
        print("\n❌ 파이프라인 테스트에 실패했습니다.")
        sys.exit(1)

if __name__ == "__main__":
    main()
