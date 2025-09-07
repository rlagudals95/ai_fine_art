#!/usr/bin/env python3
"""
AI Artist 메인 실행 파일

GUI 모드로 애플리케이션을 시작합니다.
"""

import sys
import argparse
from pathlib import Path
from loguru import logger

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from .gui.app import AIArtistApp
from .utils.config import load_config
from .utils.logging import setup_logging


def parse_arguments():
    """명령행 인수 파싱"""
    parser = argparse.ArgumentParser(
        description="AI Artist - 스타일 변환 도구",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  ai-artist                    # GUI 모드로 실행
  ai-artist --config custom.yaml  # 커스텀 설정으로 실행
  ai-artist --debug            # 디버그 모드로 실행
        """
    )
    
    parser.add_argument(
        "--config", 
        type=str, 
        default="config.yaml",
        help="설정 파일 경로 (기본값: config.yaml)"
    )
    
    parser.add_argument(
        "--debug", 
        action="store_true",
        help="디버그 모드 활성화"
    )
    
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="로그 레벨 설정"
    )
    
    parser.add_argument(
        "--models-dir",
        type=str,
        default="models",
        help="모델 디렉토리 경로"
    )
    
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data",
        help="데이터 디렉토리 경로"
    )
    
    return parser.parse_args()


def check_system_requirements():
    """시스템 요구사항 확인"""
    import platform
    import subprocess
    
    # macOS 확인
    if platform.system() != "Darwin":
        logger.warning("이 도구는 macOS에 최적화되어 있습니다.")
    
    # Apple Silicon 확인
    try:
        result = subprocess.run(
            ["uname", "-m"], 
            capture_output=True, 
            text=True, 
            check=True
        )
        if "arm64" not in result.stdout:
            logger.warning("Apple Silicon (M1/M2/M3/M4)에서 최적 성능을 발휘합니다.")
    except subprocess.CalledProcessError:
        logger.warning("시스템 아키텍처를 확인할 수 없습니다.")
    
    # MLX 설치 확인
    try:
        import mlx.core as mx
        logger.info(f"MLX 버전: {mx.__version__}")
    except ImportError:
        logger.error("MLX가 설치되지 않았습니다. 'pip install mlx' 명령으로 설치하세요.")
        return False
    
    return True


def main():
    """메인 함수"""
    args = parse_arguments()
    
    # 로깅 설정
    setup_logging(
        level=args.log_level,
        debug=args.debug
    )
    
    logger.info("AI Artist 시작 중...")
    logger.info(f"Python 버전: {sys.version}")
    logger.info(f"작업 디렉토리: {Path.cwd()}")
    
    # 시스템 요구사항 확인
    if not check_system_requirements():
        logger.error("시스템 요구사항을 만족하지 않습니다.")
        sys.exit(1)
    
    # 설정 로드
    try:
        config = load_config(args.config)
        logger.info(f"설정 파일 로드: {args.config}")
    except Exception as e:
        logger.warning(f"설정 파일 로드 실패: {e}")
        logger.info("기본 설정을 사용합니다.")
        config = {}
    
    # 디렉토리 설정
    config.update({
        "models_dir": Path(args.models_dir),
        "data_dir": Path(args.data_dir),
        "debug": args.debug,
    })
    
    # 필요한 디렉토리 생성
    for dir_path in [config["models_dir"], config["data_dir"]]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    try:
        # GUI 애플리케이션 시작
        logger.info("GUI 애플리케이션 시작...")
        app = AIArtistApp(config)
        app.run()
        
    except KeyboardInterrupt:
        logger.info("사용자에 의해 중단되었습니다.")
    except Exception as e:
        logger.error(f"애플리케이션 실행 중 오류 발생: {e}")
        if args.debug:
            raise
        sys.exit(1)
    finally:
        logger.info("AI Artist 종료")


if __name__ == "__main__":
    main()
