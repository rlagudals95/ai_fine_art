# 🎨 AI Artist - 작가 스타일 학습 & 변환 도구

> **실제 작가의 작품들로 AI를 학습시켜 내 사진을 그 작가 풍으로 변환하는 완전한 솔루션**

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)](https://pytorch.org)
[![SDXL](https://img.shields.io/badge/SDXL-1.0-green.svg)](https://stability.ai)
[![LoRA](https://img.shields.io/badge/LoRA-Training-orange.svg)](https://github.com/microsoft/LoRA)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ 주요 기능

### 🎯 **완전한 작가 스타일 학습 워크플로우**
- **📚 작가 작품 학습**: 50-200장의 작가 작품으로 실제 LoRA 모델 생성
- **🖼️ 스타일 변환**: 내 사진을 학습된 작가 풍으로 고품질 변환
- **🌐 웹 GUI**: 직관적인 드래그 앤 드롭 인터페이스
- **⚡ 실시간 진행률**: 학습과 변환 과정을 실시간으로 확인

### 🚀 **최신 AI 기술 스택**
- **PyTorch 2.8**: 딥러닝 프레임워크 (MPS 가속)
- **SDXL 1.0**: 최고 품질의 1024x1024 이미지 생성
- **ControlNet**: 원본 사진의 구조와 포즈 보존
- **LoRA Training**: 효율적인 스타일 학습 (PEFT 기반)
- **Diffusers**: Hugging Face 확산 모델 라이브러리

## 🎬 데모

### 📸 **사용 예시**
```
1️⃣ 반 고흐 작품 100장 업로드 → 30분 학습
2️⃣ 내 사진 업로드 → 반 고흐 스타일 선택
3️⃣ 1분 변환 → 내 사진이 반 고흐 화풍으로! 🎨
```

### 🖼️ **변환 결과 예시**
```
원본 사진 → 반 고흐 스타일 → 피카소 스타일 → 모네 스타일
    📷    →      🌟      →     🎭     →    🌸
```

## 🚀 빠른 시작

### 📋 **시스템 요구사항**
- **Python**: 3.10 이상
- **메모리**: 16GB RAM 권장 (최소 8GB)
- **저장공간**: 10GB 이상 (모델 + 데이터)
- **GPU**: Apple Silicon (M1/M2/M3/M4) 또는 CUDA GPU

### ⚡ **1분 설치**

```bash
# 1. 저장소 클론
git clone https://github.com/your-username/ai_artist.git
cd ai_artist

# 2. Python 가상환경 생성 (Python 3.10+ 필요)
python3 -m venv venv_312
source venv_312/bin/activate  # Windows: venv_312\Scripts\activate

# 3. 의존성 설치
pip install -r requirements.txt

# 4. AI 모델 다운로드 (6.9GB, 5-10분 소요)
python scripts/download_models.py

# 5. 웹 GUI 실행
python run_web_gui.py
```

### 🌐 **웹 인터페이스 접속**
브라우저에서 **http://localhost:8080** 자동 열림

## 📖 사용법

### 🎨 **1단계: 작가 스타일 학습**

1. **학습 페이지** (`/train`) 이동
2. **작가 작품 이미지** 50-200장 드래그 앤 드롭
3. **스타일 이름** 입력 (예: `van_gogh`, `picasso`)
4. **학습 설정** 조정 (스텝 수, 학습률)
5. **"학습 시작"** 클릭 → 15-30분 대기

```
📁 업로드 예시:
van_gogh/
├── starry_night.jpg
├── sunflowers.jpg
├── cafe_terrace.jpg
└── ... (50-200장)
```

### 🖼️ **2단계: 사진 스타일 변환**

1. **메인 페이지** (`/`) 이동
2. **내 사진** 업로드 (JPG, PNG)
3. **학습된 스타일** 선택
4. **프롬프트** 입력 (선택사항)
5. **고급 설정** 조정 (선택사항)
6. **"스타일 변환 시작"** 클릭 → 1-2분 대기

### ⚙️ **고급 설정**
- **추론 스텝**: 10-50 (높을수록 품질 향상, 시간 증가)
- **가이던스 스케일**: 1-20 (프롬프트 준수도)
- **구조 보존 강도**: 0.1-2.0 (원본 구조 유지 정도)

## 🏗️ 프로젝트 구조

```
ai_artist/
├── 📱 run_web_gui.py              # 웹 GUI 실행 스크립트
├── 🖥️ ai_artist_cli.py            # CLI 버전
├── 📋 requirements.txt            # Python 의존성
├── ⚙️ config.yaml                # 설정 파일
├── 📁 src/ai_artist/              # 메인 소스코드
│   ├── 🧠 core/                   # AI 엔진
│   │   ├── pipeline.py           # SDXL + ControlNet 파이프라인
│   │   └── models.py             # 모델 관리
│   ├── 🎓 training/               # LoRA 학습
│   │   └── trainer.py            # 실제 LoRA 트레이너
│   ├── 🌐 gui/                    # 웹 인터페이스
│   │   ├── web_app.py            # Flask 웹 서버
│   │   └── templates/            # HTML 템플릿
│   └── 🛠️ utils/                  # 유틸리티
├── 📁 models/                     # AI 모델 저장소
│   ├── checkpoints/              # 베이스 모델 (6.9GB)
│   ├── controlnet/               # ControlNet 모델
│   └── loras/                    # 학습된 LoRA 모델들
├── 📁 data/                       # 학습 데이터
│   └── styles/                   # 작가별 학습 이미지
├── 📁 scripts/                    # 유틸리티 스크립트
│   └── download_models.py        # 모델 다운로드
└── 📁 output/                     # 생성된 결과 이미지
```

## 🔧 CLI 사용법

웹 GUI 외에도 명령행에서 직접 사용 가능:

```bash
# 스타일 목록 확인
python ai_artist_cli.py --list-styles

# 이미지 변환
python ai_artist_cli.py \
  --input my_photo.jpg \
  --output result.png \
  --style van_gogh \
  --prompt "beautiful artwork"

# 고급 설정
python ai_artist_cli.py \
  --input portrait.jpg \
  --style picasso \
  --steps 30 \
  --guidance-scale 8.0 \
  --controlnet-strength 1.2
```

## 📊 성능 벤치마크

### 💻 **M4 MacBook Pro 기준**
| 작업 | 시간 | 메모리 사용량 | 품질 |
|------|------|---------------|------|
| **LoRA 학습** (100장, 500스텝) | 15-30분 | 12-16GB | ⭐⭐⭐⭐⭐ |
| **스타일 변환** (1024px, 20스텝) | 60-90초 | 8-12GB | ⭐⭐⭐⭐⭐ |
| **모델 로딩** | 10-15초 | 6-8GB | - |

### 🖥️ **다른 환경**
- **M1/M2/M3**: 약간 느림, 동일한 품질
- **CUDA GPU**: RTX 3080 이상 권장
- **CPU Only**: 매우 느림 (10-20배), 권장하지 않음

## 🎯 사용 팁

### 📸 **최적의 학습 데이터**
- **이미지 수**: 50-200장 (100장 권장)
- **해상도**: 512px 이상 (1024px 권장)
- **품질**: 고품질, 일관된 스타일
- **다양성**: 다양한 구도와 주제

### 🎨 **스타일 학습 팁**
- **일관성**: 같은 작가의 작품만 사용
- **품질**: 저화질이나 워터마크 있는 이미지 제외
- **균형**: 인물, 풍경, 정물 등 다양한 주제 포함
- **시간**: 첫 학습은 시간이 오래 걸리니 인내심 필요

### 🖼️ **변환 최적화**
- **구조 보존**: 인물 사진은 1.0-1.5, 풍경은 0.5-1.0
- **프롬프트**: 간단하고 명확하게 ("beautiful artwork", "masterpiece")
- **스텝 수**: 품질 중시면 30-50, 속도 중시면 15-20

## 🛠️ 고급 설정

### ⚙️ **config.yaml 설정**
```yaml
# 모델 설정
models_dir: "models"
data_dir: "data"

# 학습 설정
training:
  learning_rate: 1e-4
  batch_size: 1
  max_steps: 1000
  lora_rank: 16
  lora_alpha: 16

# 생성 설정
generation:
  default_steps: 20
  default_guidance_scale: 7.0
  default_controlnet_strength: 1.0
```

### 🔧 **환경 변수**
```bash
export PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0  # Apple Silicon 메모리 최적화
export PYTORCH_ENABLE_MPS_FALLBACK=1         # MPS 호환성 향상
```

## 🐛 문제 해결

### ❌ **자주 발생하는 문제들**

#### **1. 메모리 부족 오류**
```bash
# 해결책: 다른 앱 종료, 배치 크기 줄이기
RuntimeError: MPS backend out of memory
```

#### **2. 모델 다운로드 실패**
```bash
# 해결책: 네트워크 확인, 재시도
python scripts/download_models.py --retry
```

#### **3. Python 버전 오류**
```bash
# 해결책: Python 3.10+ 설치
pyenv install 3.12.0
pyenv local 3.12.0
```

#### **4. 의존성 충돌**
```bash
# 해결책: 새 가상환경 생성
rm -rf venv_312
python3 -m venv venv_312
source venv_312/bin/activate
pip install -r requirements.txt
```

### 🔍 **디버깅 모드**
```bash
# 상세한 로그 출력
python run_web_gui.py --debug

# 특정 컴포넌트 테스트
python test_ai_pipeline.py
```

## 📚 기술 문서

### 🧠 **AI 아키텍처**
- **딥러닝 프레임워크**: PyTorch 2.8 (MPS 백엔드)
- **베이스 모델**: Stable Diffusion XL 1.0
- **제어 모델**: ControlNet Canny
- **학습 방법**: LoRA (Low-Rank Adaptation via PEFT)
- **모델 라이브러리**: Hugging Face Diffusers

### 🔬 **LoRA 학습 과정**
1. **데이터 전처리**: 이미지 리사이징, 정규화
2. **어댑터 생성**: UNet의 attention layer에 LoRA 적용 (PEFT 사용)
3. **학습 루프**: PyTorch AdamW 옵티마이저로 가중치 업데이트
4. **모델 저장**: safetensors 형식으로 저장

### 🎨 **스타일 변환 파이프라인**
1. **입력 처리**: 이미지 전처리, Canny 엣지 검출 (ControlNet-aux)
2. **모델 로딩**: SDXL + ControlNet + LoRA 결합 (PyTorch)
3. **추론 실행**: Diffusers 파이프라인으로 노이즈 제거 과정 실행
4. **후처리**: MPS 가속으로 고속 이미지 생성

## 🤝 기여하기

### 🔧 **개발 환경 설정**
```bash
# 개발용 의존성 설치
pip install -r requirements-dev.txt

# 코드 품질 검사
black src/
flake8 src/
pytest tests/
```

### 📝 **기여 가이드라인**
1. **이슈 생성**: 버그 리포트나 기능 요청
2. **포크 & 브랜치**: `feature/your-feature-name`
3. **코드 작성**: PEP 8 스타일 준수
4. **테스트**: 새 기능에 대한 테스트 추가
5. **PR 생성**: 상세한 설명과 함께

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 🙏 감사의 말

### 🏆 **사용된 오픈소스 프로젝트**
- [PyTorch](https://pytorch.org) - 딥러닝 프레임워크
- [Stable Diffusion XL](https://stability.ai) - 베이스 이미지 생성 모델
- [ControlNet](https://github.com/lllyasviel/ControlNet) - 이미지 제어
- [Diffusers](https://github.com/huggingface/diffusers) - Hugging Face 확산 모델 라이브러리
- [PEFT](https://github.com/huggingface/peft) - 효율적인 파인튜닝 (LoRA)
- [Flask](https://flask.palletsprojects.com/) - 웹 프레임워크

## 📞 지원

### 💬 **커뮤니티**
- **GitHub Issues**: 버그 리포트 및 기능 요청
- **Discussions**: 사용법 질문 및 아이디어 공유

### 📧 **연락처**
- **이메일**: your-email@example.com
- **Twitter**: [@your_twitter](https://twitter.com/your_twitter)

---

<div align="center">

### 🎨 **AI Artist로 당신만의 예술 작품을 만들어보세요!** ✨

[![GitHub stars](https://img.shields.io/github/stars/your-username/ai_artist.svg?style=social&label=Star)](https://github.com/your-username/ai_artist)
[![GitHub forks](https://img.shields.io/github/forks/your-username/ai_artist.svg?style=social&label=Fork)](https://github.com/your-username/ai_artist/fork)

**[⭐ Star this repo](https://github.com/your-username/ai_artist) | [🍴 Fork](https://github.com/your-username/ai_artist/fork) | [📖 Docs](https://github.com/your-username/ai_artist/wiki) | [🐛 Issues](https://github.com/your-username/ai_artist/issues)**

</div>