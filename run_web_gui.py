#!/usr/bin/env python3
"""
AI Artist 웹 GUI 실행 스크립트

완전한 웹 기반 GUI로 작가 스타일 학습과 이미지 변환을 제공합니다.
"""

import sys
import os
import webbrowser
import threading
import time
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
        "flask", "flask_socketio", "torch", "diffusers", 
        "transformers", "controlnet_aux", "loguru", "PIL", "peft"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == "PIL":
                __import__("PIL")
            elif package == "flask_socketio":
                __import__("flask_socketio")
            elif package == "controlnet_aux":
                __import__("controlnet_aux")
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ 누락된 패키지: {', '.join(missing_packages)}")
        print("다음 명령으로 설치하세요:")
        print("pip install flask flask-socketio torch diffusers transformers controlnet-aux loguru pillow peft")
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

def open_browser():
    """브라우저 자동 열기"""
    time.sleep(2)  # 서버 시작 대기
    webbrowser.open('http://localhost:8080')

def main():
    print("🎨 AI Artist 웹 GUI 시작!")
    print("=" * 50)
    
    # 요구사항 확인
    if not check_requirements():
        print("\n❌ 요구사항을 충족하지 않습니다.")
        print("위의 안내에 따라 필요한 패키지와 모델을 설치해주세요.")
        sys.exit(1)
    
    try:
        # 작업 디렉토리를 프로젝트 루트로 변경
        os.chdir(project_root)
        
        from src.ai_artist.gui.web_app import app, socketio, init_app
        
        print("\n🔧 AI Artist 초기화 중...")
        init_app()
        
        print("\n🚀 웹 서버 시작 중...")
        print("📱 브라우저에서 http://localhost:8080 을 열어주세요")
        print("⚠️  첫 실행시 모델 로딩에 시간이 걸릴 수 있습니다.")
        print("💡 메모리 사용량이 높을 수 있으니 다른 앱을 종료하는 것을 권장합니다.")
        print("\n🔥 주요 기능:")
        print("   • 실제 작가 스타일 학습 (LoRA)")
        print("   • AI 스타일 변환 (SDXL + ControlNet)")
        print("   • 실시간 진행률 표시")
        print("   • 웹 기반 직관적 인터페이스")
        print("\n⏹️  종료하려면 Ctrl+C를 누르세요")
        
        # 브라우저 자동 열기
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Flask 앱 실행
        socketio.run(app, debug=False, host='0.0.0.0', port=8080)
        
    except ImportError as e:
        print(f"❌ 모듈 임포트 실패: {e}")
        print("필요한 패키지를 설치해주세요:")
        print("pip install flask flask-socketio torch diffusers transformers controlnet-aux loguru pillow peft")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n👋 AI Artist 웹 GUI를 종료합니다.")
        print("이용해 주셔서 감사합니다!")
    except Exception as e:
        print(f"❌ 실행 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
