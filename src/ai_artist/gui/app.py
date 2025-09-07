"""GUI 애플리케이션 (간단한 tkinter 버전)"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import threading
from pathlib import Path
from loguru import logger

from ..core.pipeline import StyleTransferPipeline
from ..core.models import ModelManager


class AIArtistApp:
    """AI Artist GUI 애플리케이션"""
    
    def __init__(self, config: dict):
        self.config = config
        self.pipeline = StyleTransferPipeline(config)
        self.model_manager = ModelManager(config.get("models_dir", "models"))
        
        self.root = None
        self.current_image = None
        self.result_image = None
        
        # GUI 컴포넌트
        self.image_label = None
        self.result_label = None
        self.style_var = None
        self.progress_var = None
        
    def create_gui(self):
        """GUI 생성"""
        self.root = tk.Tk()
        self.root.title("AI Artist - 스타일 변환 도구")
        self.root.geometry("800x600")
        
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 상단: 이미지 업로드
        upload_frame = ttk.LabelFrame(main_frame, text="이미지 업로드", padding="10")
        upload_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(upload_frame, text="이미지 선택", command=self.select_image).pack(side=tk.LEFT)
        self.image_label = ttk.Label(upload_frame, text="이미지를 선택해주세요")
        self.image_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # 중간: 스타일 선택
        style_frame = ttk.LabelFrame(main_frame, text="스타일 선택", padding="10")
        style_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.style_var = tk.StringVar(value="default")
        styles = self.pipeline.list_available_styles()
        
        for i, style in enumerate(styles):
            ttk.Radiobutton(
                style_frame, 
                text=style.title(), 
                variable=self.style_var, 
                value=style
            ).grid(row=0, column=i, padx=5)
        
        # 하단: 변환 버튼 및 진행률
        control_frame = ttk.LabelFrame(main_frame, text="변환 실행", padding="10")
        control_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(control_frame, text="변환 시작", command=self.start_conversion).pack(side=tk.LEFT)
        
        self.progress_var = tk.StringVar(value="대기 중...")
        ttk.Label(control_frame, textvariable=self.progress_var).pack(side=tk.LEFT, padx=(20, 0))
        
        # 결과 영역
        result_frame = ttk.LabelFrame(main_frame, text="결과", padding="10")
        result_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        self.result_label = ttk.Label(result_frame, text="변환 결과가 여기에 표시됩니다")
        self.result_label.pack(expand=True)
        
        ttk.Button(result_frame, text="결과 저장", command=self.save_result).pack(pady=(10, 0))
        
        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # 모델 상태 확인
        self.check_models()
    
    def check_models(self):
        """모델 상태 확인"""
        model_info = self.model_manager.get_model_info()
        required_models = model_info["required_models"]
        
        missing_models = [name for name, exists in required_models.items() if not exists]
        
        if missing_models:
            message = f"필수 모델이 없습니다: {', '.join(missing_models)}\n\n"
            message += "데모 모드로 실행됩니다.\n"
            message += "실제 AI 모델을 사용하려면 'python scripts/download_models.py' 명령을 실행하세요."
            
            messagebox.showwarning("모델 없음", message)
            logger.warning(f"필수 모델 없음: {missing_models}")
        else:
            logger.info("모든 필수 모델 확인됨")
    
    def select_image(self):
        """이미지 파일 선택"""
        file_path = filedialog.askopenfilename(
            title="이미지 선택",
            filetypes=[
                ("이미지 파일", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("모든 파일", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.current_image = Image.open(file_path)
                self.image_label.config(text=f"선택됨: {Path(file_path).name}")
                logger.info(f"이미지 로드: {file_path}")
            except Exception as e:
                messagebox.showerror("오류", f"이미지 로드 실패: {e}")
                logger.error(f"이미지 로드 실패: {e}")
    
    def start_conversion(self):
        """스타일 변환 시작"""
        if not self.current_image:
            messagebox.showwarning("경고", "먼저 이미지를 선택해주세요.")
            return
        
        # 백그라운드에서 변환 실행
        self.progress_var.set("변환 중...")
        threading.Thread(target=self.convert_image, daemon=True).start()
    
    def convert_image(self):
        """이미지 변환 (백그라운드)"""
        try:
            style = self.style_var.get()
            logger.info(f"스타일 변환 시작: {style}")
            
            # 파이프라인으로 변환
            self.result_image = self.pipeline.generate(
                input_image=self.current_image,
                style_name=style
            )
            
            # UI 업데이트 (메인 스레드에서)
            self.root.after(0, self.update_result)
            
        except Exception as e:
            logger.error(f"변환 실패: {e}")
            self.root.after(0, lambda: self.progress_var.set(f"오류: {e}"))
    
    def update_result(self):
        """결과 UI 업데이트"""
        if self.result_image:
            # 이미지를 GUI에 맞게 리사이즈
            display_image = self.result_image.copy()
            display_image.thumbnail((400, 300), Image.Resampling.LANCZOS)
            
            # tkinter용 이미지로 변환
            photo = ImageTk.PhotoImage(display_image)
            self.result_label.config(image=photo, text="")
            self.result_label.image = photo  # 참조 유지
            
            self.progress_var.set("변환 완료!")
            logger.success("변환 완료")
    
    def save_result(self):
        """결과 이미지 저장"""
        if not self.result_image:
            messagebox.showwarning("경고", "저장할 결과가 없습니다.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="결과 저장",
            defaultextension=".png",
            filetypes=[
                ("PNG 파일", "*.png"),
                ("JPEG 파일", "*.jpg"),
                ("모든 파일", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.result_image.save(file_path)
                messagebox.showinfo("성공", f"저장 완료: {Path(file_path).name}")
                logger.info(f"결과 저장: {file_path}")
            except Exception as e:
                messagebox.showerror("오류", f"저장 실패: {e}")
                logger.error(f"저장 실패: {e}")
    
    def run(self):
        """애플리케이션 실행"""
        logger.info("GUI 애플리케이션 시작")
        self.create_gui()
        self.root.mainloop()
        logger.info("GUI 애플리케이션 종료")
