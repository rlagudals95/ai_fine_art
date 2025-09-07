"""GUI 모듈"""

# tkinter 기반 GUI는 선택적으로 임포트
try:
    from .app import AIArtistApp
    __all__ = ["AIArtistApp"]
except ImportError:
    # tkinter가 없는 경우 웹 GUI만 사용
    __all__ = []
