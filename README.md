# AI Artist - 스타일 변환 도구

Apple Silicon 맥북에 최적화된 AI 기반 예술 스타일 변환 도구입니다.

## 🎨 주요 기능

- **스타일 학습**: 좋아하는 작가의 화풍을 LoRA로 학습
- **실시간 변환**: 사진을 선택한 화풍으로 즉시 변환
- **구조 보존**: ControlNet을 통한 원본 구조 유지
- **네이티브 성능**: MLX 프레임워크로 Apple Silicon 최적화
- **사용자 친화적**: 직관적인 GUI 인터페이스

## 🚀 빠른 시작

### 시스템 요구사항

- **하드웨어**: M1/M2/M3/M4 맥북 (16GB RAM 권장)
- **OS**: macOS 13.0 (Ventura) 이상
- **Python**: 3.10 이상
- **저장공간**: 50GB 이상 여유 공간

### 설치

1. **저장소 클론**
   ```bash
   git clone https://github.com/yourusername/ai-artist.git
   cd ai-artist
   ```

2. **가상환경 생성**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **의존성 설치**
   ```bash
   pip install -r requirements.txt
   ```

4. **기본 모델 다운로드**
   ```bash
   python scripts/download_models.py
   ```

### 사용법

#### GUI 모드 (권장)
```bash
ai-artist
```

#### API 서버 모드
```bash
ai-artist-api --host 0.0.0.0 --port 8000
```

#### CLI 학습 모드
```bash
ai-artist-train --dataset ./my_style_images --output ./models/my_style.safetensors
```

## 📖 사용 가이드

### 1. 스타일 학습

1. 작가의 작품 이미지 50-200장을 준비합니다
2. `data/styles/artist_name/` 폴더에 이미지를 저장합니다
3. GUI에서 "새 스타일 학습" 버튼을 클릭합니다
4. 학습 설정을 조정하고 시작합니다

### 2. 이미지 변환

1. 변환할 사진을 업로드합니다
2. 학습된 스타일을 선택합니다
3. 강도와 기타 설정을 조정합니다
4. "변환 시작" 버튼을 클릭합니다

### 3. 고급 설정

- **ControlNet 타입**: Canny, Depth, Pose 중 선택
- **스타일 강도**: 0.1-1.5 범위에서 조정
- **해상도**: 512x512부터 1024x1024까지
- **샘플링 스텝**: 품질과 속도의 균형 조정

## 🛠️ 개발자 가이드

### 프로젝트 구조

```
ai_artist/
├── src/
│   ├── ai_artist/
│   │   ├── core/           # 핵심 ML 파이프라인
│   │   ├── api/            # FastAPI 서버
│   │   ├── gui/            # GUI 애플리케이션
│   │   ├── training/       # LoRA 학습 모듈
│   │   └── utils/          # 유틸리티 함수
├── tests/                  # 테스트 코드
├── docs/                   # 문서
├── scripts/                # 유틸리티 스크립트
├── models/                 # 학습된 모델
├── data/                   # 데이터셋
└── static/                 # 정적 파일
```

### 개발 환경 설정

```bash
# 개발 의존성 설치
pip install -e ".[dev]"

# 코드 포맷팅
black src/ tests/
isort src/ tests/

# 타입 체크
mypy src/

# 테스트 실행
pytest tests/
```

### API 문서

서버 실행 후 http://localhost:8000/docs 에서 Swagger UI를 확인할 수 있습니다.

## 📊 성능 벤치마크

### M4 맥북 Pro (16GB) 기준

| 작업 | 시간 | 메모리 사용량 |
|------|------|---------------|
| SDXL 추론 (1024px) | 30-45초 | 8-10GB |
| LoRA 학습 (100장) | 45-90분 | 10-12GB |
| 앱 시작 | 3-5초 | 2-3GB |

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## ⚠️ 주의사항

- 이 도구는 개인적, 비상업적 용도로만 사용하세요
- 학습에 사용되는 이미지의 저작권을 확인하세요
- 생성된 이미지의 상업적 사용은 금지됩니다
- 딥페이크나 기타 악의적 목적으로 사용하지 마세요

## 🆘 지원

- **문서**: [docs/](docs/) 폴더의 상세 가이드 참조
- **이슈**: GitHub Issues에서 버그 리포트 및 기능 요청
- **토론**: GitHub Discussions에서 질문 및 아이디어 공유

## 🙏 감사의 말

- [Stability AI](https://stability.ai/) - Stable Diffusion 모델
- [Apple](https://developer.apple.com/machine-learning/) - MLX 프레임워크
- [Hugging Face](https://huggingface.co/) - 모델 호스팅 및 도구
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) - 워크플로우 시스템
# ai_fine_art
