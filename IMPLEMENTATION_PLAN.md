# 구현 계획 및 실행 가이드

## 🗓️ 전체 타임라인 (10-12주)

```mermaid
gantt
    title AI Artist 개발 일정
    dateFormat  YYYY-MM-DD
    section Phase 1: 기반 구축
    환경 설정           :p1-1, 2024-01-01, 3d
    MLX 통합           :p1-2, after p1-1, 4d
    ComfyUI 설정       :p1-3, after p1-2, 3d
    기본 파이프라인     :p1-4, after p1-3, 7d
    
    section Phase 2: 핵심 기능
    LoRA 학습 모듈     :p2-1, after p1-4, 10d
    추론 엔진          :p2-2, after p2-1, 7d
    ControlNet 통합    :p2-3, after p2-2, 5d
    이미지 처리        :p2-4, after p2-3, 5d
    
    section Phase 3: GUI 개발
    UI 프레임워크      :p3-1, after p2-4, 7d
    메인 인터페이스    :p3-2, after p3-1, 10d
    워크플로우 관리    :p3-3, after p3-2, 7d
    
    section Phase 4: 최적화
    성능 튜닝          :p4-1, after p3-3, 7d
    테스트 및 디버깅   :p4-2, after p4-1, 7d
    문서화             :p4-3, after p4-2, 3d
```

---

## 📋 Phase 1: 기반 구축 (2-3주)

### Week 1: 환경 설정 및 기본 도구

#### Day 1-2: 개발 환경 구축
```bash
# 1. 프로젝트 초기화
mkdir ai_artist && cd ai_artist
git init
python -m venv venv
source venv/bin/activate

# 2. 기본 의존성 설치
pip install --upgrade pip
pip install mlx mlx-stable-diffusion
pip install fastapi uvicorn
pip install opencv-python pillow numpy
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

#### Day 3-4: MLX 통합 및 테스트
```python
# test_mlx.py - MLX 기본 테스트
import mlx.core as mx
import mlx.nn as nn
from mlx_stable_diffusion import StableDiffusion

def test_mlx_installation():
    # MLX 기본 동작 테스트
    x = mx.array([1.0, 2.0, 3.0])
    y = mx.sum(x)
    print(f"MLX test: {y}")
    
    # Stable Diffusion 모델 로드 테스트
    try:
        sd = StableDiffusion()
        print("MLX Stable Diffusion 로드 성공")
    except Exception as e:
        print(f"오류: {e}")

if __name__ == "__main__":
    test_mlx_installation()
```

#### Day 5-7: ComfyUI 설정 및 커스텀 노드
```bash
# ComfyUI 설치
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI
pip install -r requirements.txt

# 필수 모델 다운로드
mkdir -p models/checkpoints
mkdir -p models/controlnet
mkdir -p models/loras

# SDXL 베이스 모델 다운로드 (예시)
wget -O models/checkpoints/sdxl_base_1.0.safetensors \
  "https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors"
```

### Week 2: 기본 파이프라인 구현

#### 핵심 모듈 구조
```
ai_artist/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── pipeline.py      # 메인 추론 파이프라인
│   │   ├── training.py      # LoRA 학습 모듈
│   │   └── models.py        # 모델 관리
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI 메인
│   │   └── endpoints.py     # API 엔드포인트
│   ├── gui/
│   │   ├── __init__.py
│   │   └── app.py           # GUI 애플리케이션
│   └── utils/
│       ├── __init__.py
│       ├── image_utils.py   # 이미지 처리 유틸
│       └── file_utils.py    # 파일 관리 유틸
├── tests/
├── docs/
├── requirements.txt
└── setup.py
```

---

## 🔧 Phase 2: 핵심 기능 개발 (3-4주)

### Week 3-4: LoRA 학습 시스템

#### 학습 파이프라인 구현
```python
# src/core/training.py
import os
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
import mlx.core as mx
from mlx_stable_diffusion import StableDiffusion

@dataclass
class TrainingConfig:
    dataset_path: str
    output_path: str
    learning_rate: float = 1e-4
    batch_size: int = 1
    max_steps: int = 3000
    save_every: int = 500
    network_dim: int = 16
    network_alpha: int = 16

class LoRATrainer:
    def __init__(self, config: TrainingConfig):
        self.config = config
        self.model = None
        
    def prepare_dataset(self) -> List[Dict]:
        """데이터셋 전처리 및 캡션 로드"""
        dataset = []
        for img_file in os.listdir(self.config.dataset_path):
            if img_file.endswith(('.jpg', '.png', '.jpeg')):
                img_path = os.path.join(self.config.dataset_path, img_file)
                caption_path = img_path.replace('.jpg', '.txt').replace('.png', '.txt')
                
                if os.path.exists(caption_path):
                    with open(caption_path, 'r', encoding='utf-8') as f:
                        caption = f.read().strip()
                    
                    dataset.append({
                        'image_path': img_path,
                        'caption': caption
                    })
        return dataset
    
    def train(self, progress_callback=None):
        """LoRA 학습 실행"""
        dataset = self.prepare_dataset()
        
        # MLX 기반 학습 로직 구현
        for step in range(self.config.max_steps):
            # 배치 처리
            # 손실 계산
            # 가중치 업데이트
            
            if step % self.config.save_every == 0:
                self.save_checkpoint(step)
                
            if progress_callback:
                progress_callback(step / self.config.max_steps)
    
    def save_checkpoint(self, step: int):
        """체크포인트 저장"""
        checkpoint_path = os.path.join(
            self.config.output_path, 
            f"lora_step_{step}.safetensors"
        )
        # 모델 저장 로직
```

### Week 5: 추론 엔진 및 ControlNet

#### 메인 추론 파이프라인
```python
# src/core/pipeline.py
import mlx.core as mx
from mlx_stable_diffusion import StableDiffusion
from PIL import Image
import numpy as np

class StyleTransferPipeline:
    def __init__(self, model_path: str):
        self.sd_model = StableDiffusion(model_path)
        self.controlnet = None
        self.lora_models = {}
    
    def load_lora(self, lora_path: str, name: str):
        """LoRA 모델 로드"""
        self.lora_models[name] = self.load_lora_weights(lora_path)
    
    def apply_controlnet(self, image: Image.Image, control_type: str = "canny"):
        """ControlNet 전처리"""
        if control_type == "canny":
            return self.extract_canny_edges(image)
        elif control_type == "depth":
            return self.extract_depth_map(image)
        # 추가 ControlNet 타입들...
    
    def generate(self, 
                 prompt: str,
                 image: Image.Image,
                 lora_name: str,
                 lora_strength: float = 0.8,
                 control_strength: float = 1.0,
                 steps: int = 30,
                 guidance_scale: float = 7.0) -> Image.Image:
        """스타일 변환 실행"""
        
        # ControlNet 전처리
        control_image = self.apply_controlnet(image)
        
        # LoRA 적용
        if lora_name in self.lora_models:
            self.apply_lora(lora_name, lora_strength)
        
        # 추론 실행
        result = self.sd_model.generate(
            prompt=prompt,
            control_image=control_image,
            control_strength=control_strength,
            num_inference_steps=steps,
            guidance_scale=guidance_scale
        )
        
        return result
```

---

## 🖥️ Phase 3: GUI 개발 (2-3주)

### Week 6-7: 사용자 인터페이스

#### SwiftUI 기반 네이티브 앱 (권장)
```swift
// ContentView.swift
import SwiftUI
import UniformTypeIdentifiers

struct ContentView: View {
    @StateObject private var aiService = AIService()
    @State private var selectedImage: NSImage?
    @State private var selectedStyle: String = ""
    @State private var isProcessing = false
    
    var body: some View {
        HSplitView {
            // 왼쪽 패널: 이미지 업로드 및 설정
            VStack(alignment: .leading, spacing: 20) {
                ImageDropZone(selectedImage: $selectedImage)
                StyleSelector(selectedStyle: $selectedStyle)
                ParameterControls()
                ProcessButton()
            }
            .frame(minWidth: 300, maxWidth: 400)
            .padding()
            
            // 오른쪽 패널: 결과 및 미리보기
            VStack {
                if isProcessing {
                    ProgressView("처리 중...", value: aiService.progress, total: 1.0)
                } else {
                    ResultView(result: aiService.lastResult)
                }
            }
            .frame(minWidth: 500)
        }
        .frame(minWidth: 800, minHeight: 600)
    }
}

struct ImageDropZone: View {
    @Binding var selectedImage: NSImage?
    
    var body: some View {
        RoundedRectangle(cornerRadius: 10)
            .fill(Color.gray.opacity(0.2))
            .frame(height: 200)
            .overlay(
                VStack {
                    Image(systemName: "photo.badge.plus")
                        .font(.system(size: 48))
                        .foregroundColor(.gray)
                    Text("이미지를 드래그하거나 클릭하여 선택")
                        .foregroundColor(.gray)
                }
            )
            .onDrop(of: [UTType.image], isTargeted: nil) { providers in
                // 드래그 앤 드롭 처리
                return true
            }
    }
}
```

#### 또는 Electron + React 기반 (크로스 플랫폼)
```typescript
// src/gui/components/MainApp.tsx
import React, { useState, useCallback } from 'react';
import { ImageUploader } from './ImageUploader';
import { StyleSelector } from './StyleSelector';
import { ProcessingPanel } from './ProcessingPanel';
import { ResultGallery } from './ResultGallery';

interface AppState {
  selectedImage: File | null;
  selectedStyle: string;
  isProcessing: boolean;
  progress: number;
  results: string[];
}

export const MainApp: React.FC = () => {
  const [state, setState] = useState<AppState>({
    selectedImage: null,
    selectedStyle: '',
    isProcessing: false,
    progress: 0,
    results: []
  });

  const handleImageUpload = useCallback((file: File) => {
    setState(prev => ({ ...prev, selectedImage: file }));
  }, []);

  const handleStyleSelect = useCallback((style: string) => {
    setState(prev => ({ ...prev, selectedStyle: style }));
  }, []);

  const handleProcess = useCallback(async () => {
    if (!state.selectedImage || !state.selectedStyle) return;

    setState(prev => ({ ...prev, isProcessing: true, progress: 0 }));

    try {
      // Python API 호출
      const formData = new FormData();
      formData.append('image', state.selectedImage);
      formData.append('style', state.selectedStyle);

      const response = await fetch('/api/process', {
        method: 'POST',
        body: formData
      });

      const result = await response.json();
      setState(prev => ({
        ...prev,
        isProcessing: false,
        results: [...prev.results, result.image_url]
      }));
    } catch (error) {
      console.error('처리 중 오류:', error);
      setState(prev => ({ ...prev, isProcessing: false }));
    }
  }, [state.selectedImage, state.selectedStyle]);

  return (
    <div className="app-container">
      <div className="left-panel">
        <ImageUploader onImageUpload={handleImageUpload} />
        <StyleSelector onStyleSelect={handleStyleSelect} />
        <ProcessingPanel
          onProcess={handleProcess}
          isProcessing={state.isProcessing}
          progress={state.progress}
        />
      </div>
      <div className="right-panel">
        <ResultGallery results={state.results} />
      </div>
    </div>
  );
};
```

### Week 8: API 서버 및 통합

#### FastAPI 백엔드
```python
# src/api/main.py
from fastapi import FastAPI, File, UploadFile, Form, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uuid
import os
from PIL import Image
import io

from ..core.pipeline import StyleTransferPipeline
from ..core.training import LoRATrainer, TrainingConfig

app = FastAPI(title="AI Artist API", version="1.0.0")

# 정적 파일 서빙
app.mount("/static", StaticFiles(directory="static"), name="static")

# 전역 파이프라인 인스턴스
pipeline = StyleTransferPipeline("models/sdxl_base.safetensors")

@app.post("/api/process")
async def process_image(
    background_tasks: BackgroundTasks,
    image: UploadFile = File(...),
    style: str = Form(...),
    lora_strength: float = Form(0.8),
    control_strength: float = Form(1.0),
    steps: int = Form(30)
):
    """이미지 스타일 변환 API"""
    
    # 임시 파일 생성
    task_id = str(uuid.uuid4())
    input_path = f"temp/{task_id}_input.jpg"
    output_path = f"temp/{task_id}_output.jpg"
    
    # 입력 이미지 저장
    image_data = await image.read()
    pil_image = Image.open(io.BytesIO(image_data))
    pil_image.save(input_path)
    
    # 백그라운드에서 처리
    background_tasks.add_task(
        process_image_task,
        input_path, output_path, style, 
        lora_strength, control_strength, steps
    )
    
    return {"task_id": task_id, "status": "processing"}

async def process_image_task(input_path: str, output_path: str, 
                           style: str, lora_strength: float,
                           control_strength: float, steps: int):
    """백그라운드 이미지 처리"""
    try:
        input_image = Image.open(input_path)
        
        result = pipeline.generate(
            prompt=f"in the style of {style}",
            image=input_image,
            lora_name=style,
            lora_strength=lora_strength,
            control_strength=control_strength,
            steps=steps
        )
        
        result.save(output_path)
        
        # 임시 파일 정리
        os.remove(input_path)
        
    except Exception as e:
        print(f"처리 중 오류: {e}")

@app.post("/api/train")
async def train_lora(
    background_tasks: BackgroundTasks,
    dataset_path: str = Form(...),
    style_name: str = Form(...),
    learning_rate: float = Form(1e-4),
    max_steps: int = Form(3000)
):
    """LoRA 학습 API"""
    
    config = TrainingConfig(
        dataset_path=dataset_path,
        output_path=f"models/loras/{style_name}",
        learning_rate=learning_rate,
        max_steps=max_steps
    )
    
    trainer = LoRATrainer(config)
    
    # 백그라운드에서 학습 실행
    background_tasks.add_task(trainer.train)
    
    return {"status": "training_started", "style_name": style_name}

@app.get("/api/styles")
async def list_styles():
    """사용 가능한 스타일 목록"""
    lora_dir = "models/loras"
    styles = []
    
    if os.path.exists(lora_dir):
        for item in os.listdir(lora_dir):
            if item.endswith('.safetensors'):
                styles.append(item.replace('.safetensors', ''))
    
    return {"styles": styles}
```

---

## ⚡ Phase 4: 최적화 및 완성 (2주)

### Week 9: 성능 최적화

#### 메모리 최적화
```python
# src/core/optimization.py
import mlx.core as mx
import gc
from contextlib import contextmanager

class MemoryManager:
    def __init__(self):
        self.model_cache = {}
        self.max_cache_size = 3
    
    @contextmanager
    def managed_model(self, model_name: str):
        """모델 자동 로드/언로드"""
        try:
            if model_name not in self.model_cache:
                if len(self.model_cache) >= self.max_cache_size:
                    # 가장 오래된 모델 제거
                    oldest = min(self.model_cache.keys())
                    del self.model_cache[oldest]
                    mx.metal.clear_cache()
                    gc.collect()
                
                self.model_cache[model_name] = self.load_model(model_name)
            
            yield self.model_cache[model_name]
            
        finally:
            # 필요시 정리 작업
            pass
    
    def clear_cache(self):
        """캐시 완전 정리"""
        self.model_cache.clear()
        mx.metal.clear_cache()
        gc.collect()
```

#### 배치 처리 최적화
```python
# src/core/batch_processing.py
from concurrent.futures import ThreadPoolExecutor
from typing import List, Callable
import asyncio

class BatchProcessor:
    def __init__(self, max_workers: int = 2):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    async def process_batch(self, 
                          images: List[Image.Image],
                          style: str,
                          progress_callback: Callable = None) -> List[Image.Image]:
        """배치 이미지 처리"""
        
        tasks = []
        for i, image in enumerate(images):
            task = asyncio.create_task(
                self.process_single_async(image, style, i, len(images))
            )
            tasks.append(task)
        
        results = []
        for i, task in enumerate(asyncio.as_completed(tasks)):
            result = await task
            results.append(result)
            
            if progress_callback:
                progress_callback((i + 1) / len(images))
        
        return results
```

### Week 10: 테스트 및 디버깅

#### 단위 테스트
```python
# tests/test_pipeline.py
import pytest
from PIL import Image
import numpy as np
from src.core.pipeline import StyleTransferPipeline

class TestStyleTransferPipeline:
    @pytest.fixture
    def pipeline(self):
        return StyleTransferPipeline("models/test_model.safetensors")
    
    @pytest.fixture
    def test_image(self):
        # 테스트용 이미지 생성
        return Image.fromarray(np.random.randint(0, 255, (512, 512, 3), dtype=np.uint8))
    
    def test_controlnet_canny(self, pipeline, test_image):
        """Canny ControlNet 테스트"""
        control_image = pipeline.apply_controlnet(test_image, "canny")
        assert control_image is not None
        assert control_image.size == test_image.size
    
    def test_generate_basic(self, pipeline, test_image):
        """기본 생성 테스트"""
        result = pipeline.generate(
            prompt="test prompt",
            image=test_image,
            lora_name="test_style",
            steps=10  # 빠른 테스트를 위해 적은 스텝
        )
        assert result is not None
        assert isinstance(result, Image.Image)

# tests/test_training.py
import pytest
import tempfile
import os
from src.core.training import LoRATrainer, TrainingConfig

class TestLoRATrainer:
    @pytest.fixture
    def temp_dataset(self):
        """임시 데이터셋 생성"""
        temp_dir = tempfile.mkdtemp()
        
        # 테스트 이미지와 캡션 생성
        test_image = Image.fromarray(np.random.randint(0, 255, (512, 512, 3), dtype=np.uint8))
        test_image.save(os.path.join(temp_dir, "test_001.jpg"))
        
        with open(os.path.join(temp_dir, "test_001.txt"), "w") as f:
            f.write("test caption")
        
        return temp_dir
    
    def test_dataset_preparation(self, temp_dataset):
        """데이터셋 준비 테스트"""
        config = TrainingConfig(
            dataset_path=temp_dataset,
            output_path=tempfile.mkdtemp(),
            max_steps=10
        )
        
        trainer = LoRATrainer(config)
        dataset = trainer.prepare_dataset()
        
        assert len(dataset) == 1
        assert "image_path" in dataset[0]
        assert "caption" in dataset[0]
```

#### 통합 테스트
```python
# tests/test_integration.py
import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_process_image_api():
    """이미지 처리 API 통합 테스트"""
    # 테스트 이미지 파일 생성
    test_image = create_test_image()
    
    response = client.post(
        "/api/process",
        files={"image": ("test.jpg", test_image, "image/jpeg")},
        data={"style": "test_style", "steps": "10"}
    )
    
    assert response.status_code == 200
    assert "task_id" in response.json()

def test_list_styles_api():
    """스타일 목록 API 테스트"""
    response = client.get("/api/styles")
    
    assert response.status_code == 200
    assert "styles" in response.json()
```

---

## 📦 배포 및 패키징

### macOS 앱 번들 생성
```bash
# setup.py
from setuptools import setup, find_packages

setup(
    name="ai-artist",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "mlx>=0.0.6",
        "mlx-stable-diffusion",
        "fastapi>=0.68.0",
        "uvicorn[standard]>=0.15.0",
        "pillow>=8.3.0",
        "opencv-python>=4.5.0",
        "numpy>=1.21.0",
    ],
    entry_points={
        'console_scripts': [
            'ai-artist=src.main:main',
        ],
    },
    python_requires=">=3.10",
)
```

### 앱 패키징 스크립트
```bash
#!/bin/bash
# build_app.sh

echo "AI Artist 앱 빌드 시작..."

# 1. 의존성 설치
pip install -r requirements.txt

# 2. 테스트 실행
python -m pytest tests/

# 3. PyInstaller로 실행 파일 생성
pyinstaller --onefile --windowed \
    --add-data "models:models" \
    --add-data "static:static" \
    --icon="assets/icon.icns" \
    src/main.py

# 4. macOS 앱 번들 생성
mkdir -p "dist/AI Artist.app/Contents/MacOS"
mkdir -p "dist/AI Artist.app/Contents/Resources"

cp dist/main "dist/AI Artist.app/Contents/MacOS/AI Artist"
cp assets/Info.plist "dist/AI Artist.app/Contents/"
cp assets/icon.icns "dist/AI Artist.app/Contents/Resources/"

echo "빌드 완료: dist/AI Artist.app"
```

---

## 🎯 성공 기준 및 검증

### 성능 벤치마크
```python
# benchmark.py
import time
from PIL import Image
import numpy as np
from src.core.pipeline import StyleTransferPipeline

def benchmark_inference():
    """추론 성능 벤치마크"""
    pipeline = StyleTransferPipeline("models/sdxl_base.safetensors")
    test_image = Image.fromarray(np.random.randint(0, 255, (1024, 1024, 3), dtype=np.uint8))
    
    # 워밍업
    pipeline.generate("test", test_image, "test_style", steps=10)
    
    # 실제 벤치마크
    times = []
    for i in range(5):
        start_time = time.time()
        result = pipeline.generate("test", test_image, "test_style", steps=30)
        end_time = time.time()
        times.append(end_time - start_time)
    
    avg_time = sum(times) / len(times)
    print(f"평균 추론 시간: {avg_time:.2f}초")
    print(f"목표 달성: {'✅' if avg_time < 45 else '❌'}")

def benchmark_memory():
    """메모리 사용량 벤치마크"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    
    # 초기 메모리
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    # 파이프라인 로드
    pipeline = StyleTransferPipeline("models/sdxl_base.safetensors")
    loaded_memory = process.memory_info().rss / 1024 / 1024
    
    # 추론 실행
    test_image = Image.fromarray(np.random.randint(0, 255, (1024, 1024, 3), dtype=np.uint8))
    result = pipeline.generate("test", test_image, "test_style")
    peak_memory = process.memory_info().rss / 1024 / 1024
    
    print(f"초기 메모리: {initial_memory:.1f}MB")
    print(f"모델 로드 후: {loaded_memory:.1f}MB")
    print(f"추론 중 최대: {peak_memory:.1f}MB")
    print(f"목표 달성: {'✅' if peak_memory < 12000 else '❌'}")

if __name__ == "__main__":
    benchmark_inference()
    benchmark_memory()
```

이 구현 계획을 통해 체계적이고 효율적으로 AI Artist 도구를 개발할 수 있습니다. 각 단계별로 명확한 목표와 검증 기준을 제시하여 프로젝트의 성공을 보장합니다.
