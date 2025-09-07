# 🚀 빠른 시작 가이드

AI Artist를 빠르게 설치하고 실행하는 방법을 안내합니다.

## ⚡ 1분 설치 (자동)

```bash
# 1. 저장소 클론
git clone https://github.com/yourusername/ai-artist.git
cd ai-artist

# 2. 자동 설치 및 설정
make setup

# 3. 실행
make run
```

## 📋 수동 설치 (단계별)

### 1단계: 환경 준비

```bash
# Python 3.10+ 확인
python3 --version

# 가상환경 생성
python3 -m venv venv
source venv/bin/activate

# 기본 의존성 설치
pip install --upgrade pip
pip install -r requirements.txt
```

### 2단계: 모델 다운로드

```bash
# 필수 모델 다운로드 (약 10-15GB)
python scripts/download_models.py

# 선택적 모델 제외하고 다운로드
python scripts/download_models.py --skip-optional
```

### 3단계: 실행

```bash
# GUI 모드
python src/ai_artist/main.py

# 또는 설치 후
ai-artist
```

## 🎯 첫 번째 스타일 변환

### 1. 이미지 준비
- 변환할 사진을 준비합니다 (JPG, PNG 지원)
- 권장 해상도: 512x512 ~ 1024x1024

### 2. 기본 스타일 사용
1. GUI에서 "이미지 업로드" 클릭
2. 사진 선택
3. 기본 스타일 중 하나 선택
4. "변환 시작" 클릭
5. 결과 확인 (30-60초 소요)

### 3. 결과 저장
- 생성된 이미지는 자동으로 `output/` 폴더에 저장됩니다
- GUI에서 직접 다운로드도 가능합니다

## 🎨 나만의 스타일 학습

### 1. 데이터 준비
```bash
# 스타일 폴더 생성
mkdir -p data/styles/my_artist

# 작가 작품 이미지 50-200장을 폴더에 저장
# 각 이미지마다 .txt 캡션 파일 생성 (선택사항)
```

### 2. 학습 실행
```bash
# CLI로 학습
ai-artist-train \
  --dataset data/styles/my_artist \
  --output models/loras/my_artist.safetensors \
  --steps 3000

# 또는 GUI에서 "새 스타일 학습" 메뉴 사용
```

### 3. 학습된 스타일 사용
- 학습 완료 후 GUI의 스타일 목록에 자동 추가됩니다
- 바로 이미지 변환에 사용할 수 있습니다

## 🔧 문제 해결

### 메모리 부족 오류
```bash
# 해상도 낮추기
# config.yaml에서 default_resolution: 512로 변경

# 배치 크기 줄이기
# config.yaml에서 max_batch_size: 1로 변경
```

### 모델 다운로드 실패
```bash
# 개별 모델 다운로드
python scripts/download_models.py --models sdxl_base

# 강제 재다운로드
python scripts/download_models.py --force
```

### MLX 설치 오류
```bash
# Apple Silicon 맥북에서만 지원
# Intel 맥에서는 CPU 모드로 실행
pip install torch torchvision
```

## 📊 성능 최적화

### M4 맥북 Pro 권장 설정
```yaml
# config.yaml
performance:
  memory:
    max_model_cache: 3
  mlx:
    memory_pool_limit: "12GB"
    
inference:
  max_batch_size: 2
  default_resolution: 1024
```

### M1/M2 맥북 권장 설정
```yaml
# config.yaml  
performance:
  memory:
    max_model_cache: 2
  mlx:
    memory_pool_limit: "8GB"
    
inference:
  max_batch_size: 1
  default_resolution: 768
```

## 🆘 도움말

### 명령어 도움말
```bash
ai-artist --help           # 메인 애플리케이션
ai-artist-train --help     # 학습 도구
ai-artist-api --help       # API 서버
```

### 로그 확인
```bash
# 실시간 로그 보기
tail -f logs/ai_artist.log

# 오류 로그만 보기
grep ERROR logs/ai_artist.log
```

### 설정 파일
- `config.yaml`: 메인 설정
- `~/.ai_artist/`: 사용자 설정 디렉토리
- 환경변수로 설정 오버라이드 가능

## 🎉 다음 단계

1. **고급 기능 탐색**: [ADVANCED_USAGE.md](docs/ADVANCED_USAGE.md)
2. **API 사용법**: [API_GUIDE.md](docs/API_GUIDE.md)  
3. **개발자 가이드**: [DEVELOPMENT.md](docs/DEVELOPMENT.md)
4. **문제 해결**: [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

## 💡 팁

- **첫 실행은 느릴 수 있습니다**: 모델 로딩과 컴파일 시간이 필요합니다
- **메모리 모니터링**: Activity Monitor로 메모리 사용량을 확인하세요
- **정기적 업데이트**: `git pull && pip install -r requirements.txt`로 최신 버전 유지
- **백업**: 학습된 LoRA 모델은 소중하니 백업하세요

즐거운 AI 아트 창작 되세요! 🎨✨
