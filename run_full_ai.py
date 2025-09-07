#!/usr/bin/env python3
"""
AI Artist 완전 버전 실행 스크립트

실제 AI 모델을 사용하는 완전한 기능의 애플리케이션을 실행합니다.
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

def check_requirements():
    """필수 요구사항 확인"""
    print("🔍 시스템 요구사항 확인 중...")
    
    # Python 버전 확인
    if sys.version_info < (3, 10):
        print(f"❌ Python 3.10+ 필요 (현재: {sys.version_info.major}.{sys.version_info.minor})")
        return False
    
    # 필수 패키지 확인
    required_packages = [
        "torch", "diffusers", "transformers", "controlnet_aux", 
        "loguru", "PIL", "numpy"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ 누락된 패키지: {', '.join(missing_packages)}")
        print("다음 명령으로 설치하세요:")
        print("pip install torch diffusers transformers controlnet-aux loguru pillow numpy")
        return False
    
    # 모델 파일 확인
    models_dir = project_root / "models"
    base_model = models_dir / "checkpoints" / "sdxl_base_1.0.safetensors"
    controlnet_model = models_dir / "controlnet" / "controlnet-canny-sdxl-1.0"
    
    if not base_model.exists():
        print(f"❌ SDXL 베이스 모델이 없습니다: {base_model}")
        print("다음 명령으로 다운로드하세요:")
        print("python scripts/download_models.py --models sdxl_base")
        return False
    
    if not controlnet_model.exists():
        print(f"❌ ControlNet 모델이 없습니다: {controlnet_model}")
        print("다음 명령으로 다운로드하세요:")
        print("python scripts/download_models.py --models controlnet_canny")
        return False
    
    print("✅ 모든 요구사항이 충족되었습니다!")
    return True

def main():
    print("🎨 AI Artist 완전 버전 시작!")
    print("=" * 50)
    
    # 요구사항 확인
    if not check_requirements():
        print("\n❌ 요구사항을 충족하지 않습니다.")
        print("위의 안내에 따라 필요한 패키지와 모델을 설치해주세요.")
        sys.exit(1)
    
    try:
        from ai_artist.main import main as app_main
        
        print("\n🚀 실제 AI 모델로 애플리케이션 시작 중...")
        print("⚠️  첫 실행시 모델 로딩에 시간이 걸릴 수 있습니다.")
        print("💡 메모리 사용량이 높을 수 있으니 다른 앱을 종료하는 것을 권장합니다.")
        
        app_main()
        
    except ImportError as e:
        print(f"❌ 모듈 임포트 실패: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 실행 오류: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
