"""로깅 설정 모듈"""

import sys
from loguru import logger


def setup_logging(level: str = "INFO", debug: bool = False):
    """로깅 설정"""
    # 기존 핸들러 제거
    logger.remove()
    
    # 콘솔 로깅
    log_format = (
        "<green>{time:HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )
    
    logger.add(
        sys.stderr,
        format=log_format,
        level=level,
        colorize=True
    )
    
    # 파일 로깅 (선택사항)
    if debug:
        logger.add(
            "logs/debug.log",
            format=log_format,
            level="DEBUG",
            rotation="10 MB",
            retention="7 days"
        )
