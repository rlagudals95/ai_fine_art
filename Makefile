# AI Artist Makefile

.PHONY: help install install-dev setup clean test lint format type-check build run run-api run-train docs

# Default target
help:
	@echo "AI Artist - 사용 가능한 명령어:"
	@echo ""
	@echo "설치 및 설정:"
	@echo "  install      - 프로덕션 의존성 설치"
	@echo "  install-dev  - 개발 의존성 포함 설치"
	@echo "  setup        - 프로젝트 초기 설정"
	@echo "  clean        - 임시 파일 및 캐시 정리"
	@echo ""
	@echo "개발:"
	@echo "  test         - 테스트 실행"
	@echo "  lint         - 코드 린팅"
	@echo "  format       - 코드 포맷팅"
	@echo "  type-check   - 타입 체크"
	@echo ""
	@echo "실행:"
	@echo "  run          - GUI 애플리케이션 실행"
	@echo "  run-api      - API 서버 실행"
	@echo "  run-train    - 학습 CLI 실행"
	@echo ""
	@echo "빌드:"
	@echo "  build        - 애플리케이션 빌드"
	@echo "  docs         - 문서 생성"

# Python and pip
PYTHON := python3
PIP := pip3
VENV := venv
VENV_BIN := $(VENV)/bin

# 가상환경 생성
$(VENV):
	$(PYTHON) -m venv $(VENV)
	$(VENV_BIN)/pip install --upgrade pip

# 프로덕션 의존성 설치
install: $(VENV)
	$(VENV_BIN)/pip install -r requirements.txt
	$(VENV_BIN)/pip install -e .

# 개발 의존성 설치
install-dev: $(VENV)
	$(VENV_BIN)/pip install -r requirements.txt
	$(VENV_BIN)/pip install -e ".[dev,test]"
	$(VENV_BIN)/pre-commit install

# 프로젝트 초기 설정
setup: install-dev
	@echo "프로젝트 디렉토리 생성..."
	mkdir -p models data/styles data/datasets logs temp static
	mkdir -p src/ai_artist/core src/ai_artist/api src/ai_artist/gui src/ai_artist/training src/ai_artist/utils
	mkdir -p tests/unit tests/integration tests/fixtures
	@echo "기본 모델 다운로드..."
	$(VENV_BIN)/python scripts/download_models.py
	@echo "설정 완료!"

# 정리
clean:
	@echo "임시 파일 정리 중..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.log" -delete
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/ .mypy_cache/
	rm -rf temp/* logs/*
	@echo "정리 완료!"

# 테스트
test: $(VENV)
	$(VENV_BIN)/pytest tests/ -v --cov=src/ai_artist --cov-report=html --cov-report=term-missing

test-unit: $(VENV)
	$(VENV_BIN)/pytest tests/unit/ -v -m "not slow"

test-integration: $(VENV)
	$(VENV_BIN)/pytest tests/integration/ -v

test-slow: $(VENV)
	$(VENV_BIN)/pytest tests/ -v -m "slow"

# 코드 품질
lint: $(VENV)
	$(VENV_BIN)/flake8 src/ tests/
	$(VENV_BIN)/black --check src/ tests/
	$(VENV_BIN)/isort --check-only src/ tests/

format: $(VENV)
	$(VENV_BIN)/black src/ tests/
	$(VENV_BIN)/isort src/ tests/

type-check: $(VENV)
	$(VENV_BIN)/mypy src/ai_artist

# 실행
run: $(VENV)
	$(VENV_BIN)/ai-artist

run-api: $(VENV)
	$(VENV_BIN)/ai-artist-api --host 0.0.0.0 --port 8000 --reload

run-train: $(VENV)
	$(VENV_BIN)/ai-artist-train --help

# 개발 서버 (핫 리로드)
dev-api: $(VENV)
	$(VENV_BIN)/uvicorn ai_artist.api.main:app --host 0.0.0.0 --port 8000 --reload

# 빌드
build: $(VENV)
	$(VENV_BIN)/python setup.py sdist bdist_wheel

build-app: $(VENV)
	@echo "macOS 앱 빌드 중..."
	$(VENV_BIN)/pyinstaller --onefile --windowed \
		--add-data "models:models" \
		--add-data "static:static" \
		--icon="assets/icon.icns" \
		--name "AI Artist" \
		src/ai_artist/main.py
	@echo "빌드 완료: dist/AI Artist.app"

# 문서
docs: $(VENV)
	@echo "문서 생성 중..."
	mkdir -p docs/api
	$(VENV_BIN)/python scripts/generate_docs.py
	@echo "문서 생성 완료: docs/"

# 모델 다운로드
download-models: $(VENV)
	$(VENV_BIN)/python scripts/download_models.py

# 벤치마크
benchmark: $(VENV)
	$(VENV_BIN)/python scripts/benchmark.py

# 데이터셋 준비
prepare-dataset: $(VENV)
	$(VENV_BIN)/python scripts/prepare_dataset.py --input $(INPUT) --output $(OUTPUT)

# Docker 관련 (선택사항)
docker-build:
	docker build -t ai-artist:latest .

docker-run:
	docker run -p 8000:8000 ai-artist:latest

# 배포 준비
release: clean test lint type-check build
	@echo "릴리스 준비 완료!"
	@echo "다음 명령어로 배포하세요:"
	@echo "  twine upload dist/*"

# 개발 환경 체크
check-env:
	@echo "Python 버전: $(shell $(PYTHON) --version)"
	@echo "pip 버전: $(shell $(PIP) --version)"
	@echo "가상환경: $(shell which python)"
	@echo "MLX 설치 확인:"
	@$(VENV_BIN)/python -c "import mlx.core as mx; print(f'MLX 버전: {mx.__version__}')" 2>/dev/null || echo "MLX 미설치"

# 전체 CI 파이프라인
ci: install-dev lint type-check test
	@echo "CI 파이프라인 완료!"

# 개발자를 위한 빠른 설정
dev-setup: setup
	@echo "개발 환경 설정 완료!"
	@echo "다음 명령어로 시작하세요:"
	@echo "  make run          # GUI 실행"
	@echo "  make run-api      # API 서버 실행"
	@echo "  make test         # 테스트 실행"
