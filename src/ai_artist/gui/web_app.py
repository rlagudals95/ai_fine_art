"""
AI Artist 웹 GUI 애플리케이션

Flask 기반의 완전한 웹 인터페이스
"""

import os
import sys
import uuid
import threading
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
from PIL import Image
import base64
import io

# 프로젝트 루트 추가
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from ai_artist.core.pipeline import StyleTransferPipeline
from ai_artist.training.trainer import LoRATrainer
from ai_artist.utils.config import load_config
from ai_artist.utils.logging import setup_logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai_artist_secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'

# 파일 업로드 제한 설정 (대용량 이미지 업로드 지원)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB 전체 요청 크기
app.config['MAX_FORM_MEMORY_SIZE'] = 100 * 1024 * 1024  # 100MB 메모리 사용량

socketio = SocketIO(app, cors_allowed_origins="*")

# 전역 변수
pipeline = None
trainer = None
current_tasks = {}

def init_app():
    """애플리케이션 초기화"""
    global pipeline, trainer
    
    # 로깅 설정
    setup_logging(level="INFO")
    
    # 설정 로드
    config = load_config()
    config["models_dir"] = "models"
    
    # 필요한 디렉토리 생성
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('output', exist_ok=True)
    os.makedirs('data/styles', exist_ok=True)
    
    # 파이프라인 및 트레이너 초기화
    pipeline = StyleTransferPipeline(config)
    trainer = LoRATrainer(config)
    
    print(f"🎨 AI Artist 웹 GUI 초기화 완료")
    print(f"📊 데모 모드: {pipeline.demo_mode}")
    print(f"🎯 사용 가능한 스타일: {pipeline.list_available_styles()}")

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/train')
def train_page():
    """학습 페이지"""
    return render_template('train.html')

@app.route('/api/styles')
def get_styles():
    """사용 가능한 스타일 목록 반환"""
    styles = pipeline.list_available_styles()
    trained_styles = []
    
    # 학습된 LoRA 모델들 찾기
    lora_dir = Path("models/loras")
    if lora_dir.exists():
        # .safetensors 파일 형태의 모델들
        for lora_file in lora_dir.glob("*.safetensors"):
            style_name = lora_file.stem
            if style_name not in styles:
                styles.append(style_name)
                trained_styles.append(style_name)
        
        # 디렉토리 형태의 모델들 (_lora 접미사 제거)
        for lora_dir_path in lora_dir.iterdir():
            if lora_dir_path.is_dir() and lora_dir_path.name.endswith('_lora'):
                style_name = lora_dir_path.name.replace('_lora', '')
                if style_name not in styles:
                    styles.append(style_name)
                    trained_styles.append(style_name)
    
    return jsonify({
        "styles": styles, 
        "trained_styles": trained_styles,
        "demo_mode": pipeline.demo_mode
    })

@app.route('/api/upload_image', methods=['POST'])
def upload_image():
    """이미지 업로드"""
    if 'image' not in request.files:
        return jsonify({"error": "이미지가 없습니다"}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "파일이 선택되지 않았습니다"}), 400
    
    if file:
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # 이미지 정보 확인
        try:
            with Image.open(filepath) as img:
                width, height = img.size
                
            return jsonify({
                "success": True,
                "filename": unique_filename,
                "size": [width, height]
            })
        except Exception as e:
            return jsonify({"error": f"이미지 처리 실패: {str(e)}"}), 400

@app.route('/api/upload_training_images', methods=['POST'])
def upload_training_images():
    """학습용 이미지들 업로드"""
    try:
        if 'images' not in request.files:
            return jsonify({"error": "이미지가 없습니다"}), 400
        
        files = request.files.getlist('images')
        style_name = request.form.get('style_name', 'custom_style')
        
        if not files:
            return jsonify({"error": "파일이 선택되지 않았습니다"}), 400
        
        print(f"📁 업로드 시작: {len(files)}개 파일, 스타일: {style_name}")
        
        # 스타일 디렉토리 생성
        style_dir = Path(f"data/styles/{style_name}")
        style_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded_files = []
        failed_files = []
        
        for i, file in enumerate(files):
            if file.filename != '':
                try:
                    # 파일 크기 체크 (개별 파일 10MB 제한)
                    file.seek(0, 2)  # 파일 끝으로 이동
                    file_size = file.tell()
                    file.seek(0)  # 파일 시작으로 되돌리기
                    
                    if file_size > 10 * 1024 * 1024:  # 10MB
                        failed_files.append(f"{file.filename} (크기 초과: {file_size//1024//1024}MB)")
                        continue
                    
                    # 이미지 형식 검증
                    if not file.content_type or not file.content_type.startswith('image/'):
                        failed_files.append(f"{file.filename} (이미지가 아님)")
                        continue
                    
                    filename = secure_filename(file.filename)
                    if not filename:
                        filename = f"image_{i:03d}.jpg"
                    
                    unique_filename = f"{len(uploaded_files):03d}_{filename}"
                    filepath = style_dir / unique_filename
                    
                    # 파일 저장
                    file.save(str(filepath))
                    
                    # 이미지 검증 (PIL로 열어보기)
                    try:
                        with Image.open(filepath) as img:
                            img.verify()  # 이미지 유효성 검증
                        uploaded_files.append(str(filepath))
                        print(f"✅ 업로드 완료: {unique_filename} ({file_size//1024}KB)")
                    except Exception as img_error:
                        filepath.unlink()  # 잘못된 파일 삭제
                        failed_files.append(f"{file.filename} (손상된 이미지)")
                        print(f"❌ 이미지 검증 실패: {file.filename} - {img_error}")
                        
                except Exception as file_error:
                    failed_files.append(f"{file.filename} (저장 실패)")
                    print(f"❌ 파일 저장 실패: {file.filename} - {file_error}")
        
        print(f"📊 업로드 결과: 성공 {len(uploaded_files)}개, 실패 {len(failed_files)}개")
        
        if len(uploaded_files) == 0:
            return jsonify({
                "error": "업로드된 파일이 없습니다",
                "failed_files": failed_files
            }), 400
        
        return jsonify({
            "success": True,
            "uploaded_count": len(uploaded_files),
            "failed_count": len(failed_files),
            "style_name": style_name,
            "files": uploaded_files,
            "failed_files": failed_files
        })
    
    except Exception as e:
        print(f"❌ 업로드 처리 중 오류: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"업로드 처리 실패: {str(e)}"}), 500

@socketio.on('start_training')
def handle_training(data):
    """LoRA 학습 시작"""
    style_name = data.get('style_name', 'custom_style')
    steps = data.get('steps', 500)
    learning_rate = data.get('learning_rate', 1e-4)
    
    task_id = str(uuid.uuid4())
    current_tasks[task_id] = {"type": "training", "status": "running"}
    
    def training_progress(progress):
        socketio.emit('training_progress', {
            'task_id': task_id,
            'progress': progress,
            'status': 'training'
        })
    
    def run_training():
        try:
            dataset_path = f"data/styles/{style_name}"
            output_path = f"models/loras/{style_name}.safetensors"
            
            success = trainer.train(
                dataset_path=dataset_path,
                output_path=output_path,
                style_name=style_name,
                steps=steps,
                learning_rate=learning_rate,
                progress_callback=training_progress
            )
            
            if success:
                socketio.emit('training_complete', {
                    'task_id': task_id,
                    'success': True,
                    'style_name': style_name,
                    'output_path': output_path
                })
            else:
                socketio.emit('training_complete', {
                    'task_id': task_id,
                    'success': False,
                    'error': '학습 실패'
                })
                
        except Exception as e:
            socketio.emit('training_complete', {
                'task_id': task_id,
                'success': False,
                'error': str(e)
            })
        finally:
            current_tasks.pop(task_id, None)
    
    # 백그라운드에서 학습 실행
    thread = threading.Thread(target=run_training)
    thread.daemon = True
    thread.start()
    
    emit('training_started', {'task_id': task_id})

@socketio.on('start_generation')
def handle_generation(data):
    """이미지 생성 시작"""
    filename = data.get('filename')
    style = data.get('style', 'oil_painting')
    prompt = data.get('prompt', 'beautiful artwork')
    steps = data.get('steps', 20)
    guidance_scale = data.get('guidance_scale', 7.0)
    controlnet_strength = data.get('controlnet_strength', 1.0)
    
    if not filename:
        emit('generation_error', {'error': '이미지 파일이 없습니다'})
        return
    
    task_id = str(uuid.uuid4())
    current_tasks[task_id] = {"type": "generation", "status": "running"}
    
    def run_generation():
        try:
            # 입력 이미지 로드
            input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if not os.path.exists(input_path):
                socketio.emit('generation_error', {
                    'task_id': task_id,
                    'error': '입력 파일을 찾을 수 없습니다'
                })
                return
            
            input_image = Image.open(input_path)
            
            # 진행률 업데이트
            socketio.emit('generation_progress', {
                'task_id': task_id,
                'progress': 0.1,
                'status': '이미지 전처리 중...'
            })
            
            # 스타일 변환 실행
            result = pipeline.generate(
                input_image=input_image,
                style_name=style,
                prompt=prompt,
                steps=steps,
                guidance_scale=guidance_scale,
                controlnet_strength=controlnet_strength
            )
            
            # 결과 저장
            output_filename = f"result_{task_id}.png"
            output_path = os.path.join('output', output_filename)
            result.save(output_path)
            
            # 결과 이미지를 base64로 인코딩
            buffered = io.BytesIO()
            result.save(buffered, format="PNG")
            img_str = base64.b64encode(buffered.getvalue()).decode()
            
            socketio.emit('generation_complete', {
                'task_id': task_id,
                'success': True,
                'image_data': img_str,
                'output_path': output_filename
            })
            
        except Exception as e:
            socketio.emit('generation_complete', {
                'task_id': task_id,
                'success': False,
                'error': str(e)
            })
        finally:
            current_tasks.pop(task_id, None)
    
    # 백그라운드에서 생성 실행
    thread = threading.Thread(target=run_generation)
    thread.daemon = True
    thread.start()
    
    emit('generation_started', {'task_id': task_id})

@app.route('/api/download/<filename>')
def download_file(filename):
    """파일 다운로드"""
    try:
        return send_file(os.path.join('output', filename), as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 404

if __name__ == '__main__':
    init_app()
    print("🚀 AI Artist 웹 GUI 시작!")
    print("📱 브라우저에서 http://localhost:8080 을 열어주세요")
    socketio.run(app, debug=False, host='0.0.0.0', port=8080)
