#!/usr/bin/env python3
"""
AI Artist 데모 실행 스크립트

간단한 방법으로 애플리케이션을 실행합니다.
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

try:
    from ai_artist.main import main
    
    if __name__ == "__main__":
        print("🎨 AI Artist 데모 버전 시작!")
        print("=" * 50)
        main()
        
except ImportError as e:
    print(f"❌ 모듈 임포트 실패: {e}")
    print("\n필요한 패키지를 설치하세요:")
    print("pip3 install loguru pyyaml pillow opencv-python numpy")
    sys.exit(1)
except Exception as e:
    print(f"❌ 실행 오류: {e}")
    sys.exit(1)
