"""LoRA 학습 모듈 (실제 구현)"""

import os
import torch
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from loguru import logger

try:
    from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel
    from diffusers.training_utils import EMAModel
    from diffusers.optimization import get_scheduler
    from transformers import CLIPTextModel, CLIPTextModelWithProjection
    from peft import LoraConfig, get_peft_model
    TRAINING_AVAILABLE = True
except ImportError:
    logger.warning("LoRA 학습에 필요한 패키지가 없습니다. 데모 모드로 실행됩니다.")
    TRAINING_AVAILABLE = False


class LoRATrainer:
    """LoRA 학습 클래스 (실제 구현)"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.demo_mode = not TRAINING_AVAILABLE
        
        # 학습 설정 (config.yaml에서 가져오기)
        training_config = config.get("training", {})
        lora_config = training_config.get("lora", {})
        
        self.learning_rate = lora_config.get("learning_rate", 1e-4)
        self.batch_size = training_config.get("batch_size", 1)
        self.max_steps = training_config.get("max_steps", 5000)
        self.rank = lora_config.get("rank", 32)
        self.alpha = lora_config.get("alpha", 32)
        
        if self.demo_mode:
            logger.info("LoRATrainer 초기화 완료 (데모 모드)")
        else:
            logger.info("LoRATrainer 초기화 완료 (실제 학습 모드)")
    
    def prepare_dataset(self, dataset_path: str) -> Dict[str, Any]:
        """데이터셋 준비"""
        dataset_dir = Path(dataset_path)
        
        if not dataset_dir.exists():
            logger.error(f"데이터셋 경로가 존재하지 않음: {dataset_path}")
            return {"images": [], "captions": []}
        
        images = []
        captions = []
        
        # 이미지 파일 검색
        for ext in ["*.jpg", "*.jpeg", "*.png"]:
            for img_file in dataset_dir.glob(ext):
                images.append(str(img_file))
                
                # 캡션 파일 검색
                caption_file = img_file.with_suffix(".txt")
                if caption_file.exists():
                    with open(caption_file, 'r', encoding='utf-8') as f:
                        captions.append(f.read().strip())
                else:
                    captions.append("artistic style")
        
        logger.info(f"데이터셋 준비 완료: {len(images)}개 이미지")
        return {"images": images, "captions": captions}
    
    def train(self, 
              dataset_path: str,
              output_path: str,
              style_name: str,
              steps: int = 1000,
              learning_rate: float = 1e-4,
              progress_callback: Optional[Callable] = None,
              preview_image_path: Optional[str] = None,
              save_preview_every: int = 500) -> bool:
        """LoRA 학습 실행"""
        
        if self.demo_mode:
            logger.info("데모 모드: 실제 학습 생략")
            return self._demo_train(dataset_path, output_path, steps, progress_callback)
        
        try:
            dataset = self.prepare_dataset(dataset_path)
            
            if not dataset["images"]:
                logger.error("학습할 이미지가 없습니다")
                return False
            
            logger.info(f"LoRA 학습 시작: {len(dataset['images'])}장의 이미지")
            
            # 이미지 경로 리스트 가져오기
            image_paths = dataset["images"]
            
            # 베이스 모델 로드
            base_model_path = "models/checkpoints/sdxl_base_1.0.safetensors"
            if not Path(base_model_path).exists():
                logger.error(f"베이스 모델을 찾을 수 없습니다: {base_model_path}")
                return False
            
            # SDXL 파이프라인 로드
            pipeline = StableDiffusionXLPipeline.from_single_file(
                base_model_path,
                torch_dtype=torch.float16,
                use_safetensors=True
            )
            
            # UNet에 LoRA 적용
            unet = pipeline.unet
            lora_config = LoraConfig(
                r=self.rank,
                lora_alpha=self.alpha,
                target_modules=["to_k", "to_q", "to_v", "to_out.0"],
                lora_dropout=0.1,
                # Diffusion 모델에서는 task_type을 지정하지 않음
            )
            
            unet = get_peft_model(unet, lora_config)
            
            # 옵티마이저 설정
            optimizer = torch.optim.AdamW(
                unet.parameters(),
                lr=learning_rate,
                weight_decay=0.01
            )
            
            # 실제 학습 루프
            unet.train()
            
            # 데이터셋에서 이미지 로드
            import random
            import time
            from PIL import Image
            import torchvision.transforms as transforms
            
            # 이미지 전처리
            transform = transforms.Compose([
                transforms.Resize((1024, 1024)),
                transforms.ToTensor(),
                transforms.Normalize([0.5], [0.5])
            ])
            
            # 프롬프트 준비 (스타일별로 최적화)
            if "seongryul" in style_name.lower():
                base_prompt = "watercolor illustration, painted artwork, soft pastel colors, artistic style"
            else:
                base_prompt = "artistic illustration, painted style, masterpiece"
            
            prompts = [f"{base_prompt}, in the style of {style_name}" for _ in range(len(image_paths))]
            
            logger.info(f"🚀 실제 LoRA 학습 시작!")
            logger.info(f"   📸 이미지 개수: {len(image_paths)}장")
            logger.info(f"   🔢 총 스텝: {steps}스텝") 
            logger.info(f"   📖 학습률: {learning_rate}")
            logger.info(f"   🎯 LoRA 랭크: {self.rank}")
            logger.info(f"   💾 저장 경로: {output_path}")
            logger.info(f"   🖼️  미리보기: 매 {save_preview_every}스텝마다 저장")
            logger.info(f"   ⏱️  예상 소요시간: ~{steps * 2 / 60:.1f}분 (M4 맥북 기준)")
            logger.info(f"{'='*60}")
            
            # Loss 기록용
            loss_history = []
            
            # 미리보기용 디렉토리 생성
            preview_dir = Path(output_path).parent / f"{style_name}_previews"
            preview_dir.mkdir(parents=True, exist_ok=True)
            
            # 미리보기용 테스트 이미지 준비
            if preview_image_path and Path(preview_image_path).exists():
                test_image = Image.open(preview_image_path).convert('RGB')
                logger.info(f"✅ 미리보기 테스트 이미지 로드: {preview_image_path}")
            else:
                # 기본 테스트 이미지 (학습 데이터 중 첫 번째 사용)
                test_image = Image.open(image_paths[0]).convert('RGB')
                logger.info(f"✅ 기본 테스트 이미지 사용: {image_paths[0]}")
            
            for step in range(steps):
                step_start_time = time.time()
                
                # 배치에서 랜덤 이미지 선택
                idx = random.randint(0, len(image_paths) - 1)
                img = Image.open(image_paths[idx]).convert('RGB')
                
                # 이미지를 latent space로 변환
                img_tensor = transform(img).unsqueeze(0).to(pipeline.device, dtype=torch.float16)
                
                with torch.no_grad():
                    latents = pipeline.vae.encode(img_tensor).latent_dist.sample()
                    latents = latents * pipeline.vae.config.scaling_factor
                
                # 텍스트 임베딩
                prompt = prompts[idx]
                text_inputs = pipeline.tokenizer(
                    prompt,
                    padding="max_length",
                    max_length=pipeline.tokenizer.model_max_length,
                    truncation=True,
                    return_tensors="pt",
                ).to(pipeline.device)
                
                with torch.no_grad():
                    text_embeddings = pipeline.text_encoder(text_inputs.input_ids)[0]
                
                # 노이즈와 타임스텝 생성
                noise = torch.randn_like(latents)
                timesteps = torch.randint(0, pipeline.scheduler.config.num_train_timesteps, (1,), device=pipeline.device)
                
                # 노이즈가 추가된 latents
                noisy_latents = pipeline.scheduler.add_noise(latents, noise, timesteps)
                
                # Forward pass
                optimizer.zero_grad()
                
                # UNet으로 노이즈 예측
                noise_pred = unet(
                    noisy_latents,
                    timesteps,
                    encoder_hidden_states=text_embeddings,
                    return_dict=False
                )[0]
                
                # 손실 계산 (MSE Loss)
                loss = torch.nn.functional.mse_loss(noise_pred.float(), noise.float(), reduction="mean")
                
                # Loss 기록
                loss_history.append(loss.item())
                
                # Backward pass
                loss.backward()
                
                # 그래디언트 클리핑 (안정성 향상)
                torch.nn.utils.clip_grad_norm_(unet.parameters(), 1.0)
                
                optimizer.step()
                
                # 진행률 업데이트
                if progress_callback:
                    progress_callback(step / steps)
                
                # 상세한 로그 출력 (매 10스텝마다)
                if step % 10 == 0 or step < 5:
                    step_time = time.time() - step_start_time
                    progress_percent = (step / steps) * 100
                    remaining_steps = steps - step
                    estimated_remaining_time = remaining_steps * step_time if step > 0 else 0
                    
                    # 최근 100스텝 평균 Loss
                    avg_loss = sum(loss_history[-100:]) / len(loss_history[-100:])
                    
                    logger.info(f"📊 스텝 {step:3d}/{steps} ({progress_percent:5.1f}%) | Loss: {loss.item():.6f} | 평균Loss: {avg_loss:.6f} | 스텝시간: {step_time:.2f}초 | 남은시간: ~{estimated_remaining_time/60:.1f}분")
                    
                    # 메모리 사용량도 표시 (매 50스텝마다)
                    if step % 50 == 0:
                        if torch.backends.mps.is_available():
                            logger.info(f"🧠 MPS 메모리 정리 중...")
                            torch.mps.empty_cache()
                        elif torch.cuda.is_available():
                            memory_used = torch.cuda.memory_allocated() / 1024**3
                            logger.info(f"🧠 GPU 메모리: {memory_used:.2f}GB")
                
                # 🎨 미리보기 이미지 생성 (주기적으로)
                if step > 0 and step % save_preview_every == 0:
                    logger.info(f"🖼️  스텝 {step} 미리보기 이미지 생성 중...")
                    try:
                        preview_path = preview_dir / f"step_{step:05d}.jpg"
                        self._generate_preview(
                            unet=unet,
                            pipeline=pipeline,
                            test_image=test_image,
                            style_name=style_name,
                            output_path=preview_path,
                            step=step
                        )
                        logger.success(f"✅ 미리보기 저장: {preview_path}")
                    except Exception as e:
                        logger.warning(f"⚠️  미리보기 생성 실패: {e}")
                
                # 메모리 정리
                del img_tensor, latents, text_embeddings, noise, noisy_latents, noise_pred, loss
                if hasattr(torch, 'mps') and torch.backends.mps.is_available():
                    torch.mps.empty_cache()
                elif torch.cuda.is_available():
                    torch.cuda.empty_cache()
                
                # CPU 사용량 조절을 위한 짧은 대기
                time.sleep(0.01)
            
            # LoRA 가중치 저장
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # PEFT 모델을 safetensors 파일로 저장
            unet.save_pretrained(str(output_file.parent / f"{style_name}_lora"))
            
            # 추가로 단일 safetensors 파일로도 저장 (호환성을 위해)
            try:
                import safetensors.torch
                state_dict = {}
                for name, param in unet.named_parameters():
                    if 'lora' in name:
                        state_dict[name] = param.detach().cpu()
                safetensors.torch.save_file(state_dict, output_path)
            except Exception as e:
                logger.warning(f"Safetensors 파일 저장 실패: {e}")
                # 기본 PyTorch 형식으로 저장
                torch.save(unet.state_dict(), output_path)
            
            # Loss 그래프 저장
            self._save_loss_graph(loss_history, preview_dir / "loss_graph.png")
            
            # 최종 미리보기 생성
            logger.info("🖼️  최종 미리보기 이미지 생성 중...")
            try:
                final_preview_path = preview_dir / f"final_result.jpg"
                self._generate_preview(
                    unet=unet,
                    pipeline=pipeline,
                    test_image=test_image,
                    style_name=style_name,
                    output_path=final_preview_path,
                    step=steps
                )
                logger.success(f"✅ 최종 미리보기 저장: {final_preview_path}")
            except Exception as e:
                logger.warning(f"⚠️  최종 미리보기 생성 실패: {e}")
            
            logger.success(f"LoRA 학습 완료: {output_path}")
            logger.info(f"📁 미리보기 이미지: {preview_dir}")
            logger.info(f"📊 Loss 그래프: {preview_dir / 'loss_graph.png'}")
            return True
            
        except Exception as e:
            logger.error(f"학습 실패: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _generate_preview(self, unet, pipeline, test_image, style_name: str, output_path: Path, step: int):
        """학습 중 미리보기 이미지 생성"""
        try:
            # UNet을 evaluation 모드로
            unet.eval()
            
            # 테스트 이미지 전처리
            import torchvision.transforms as transforms
            transform = transforms.Compose([
                transforms.Resize((1024, 1024)),
                transforms.ToTensor(),
                transforms.Normalize([0.5], [0.5])
            ])
            
            # 프롬프트
            if "seongryul" in style_name.lower():
                prompt = f"watercolor illustration, soft pastel colors, artistic style, in the style of {style_name}"
            else:
                prompt = f"artistic illustration, painted style, in the style of {style_name}"
            
            # 텍스트 임베딩
            text_inputs = pipeline.tokenizer(
                prompt,
                padding="max_length",
                max_length=pipeline.tokenizer.model_max_length,
                truncation=True,
                return_tensors="pt",
            ).to(pipeline.device)
            
            with torch.no_grad():
                text_embeddings = pipeline.text_encoder(text_inputs.input_ids)[0]
                
                # 테스트 이미지를 latent로 변환
                img_tensor = transform(test_image).unsqueeze(0).to(pipeline.device, dtype=torch.float16)
                latents = pipeline.vae.encode(img_tensor).latent_dist.sample()
                latents = latents * pipeline.vae.config.scaling_factor
                
                # 노이즈 추가 (약간만)
                noise = torch.randn_like(latents) * 0.5
                timestep = torch.tensor([500], device=pipeline.device)  # 중간 타임스텝
                noisy_latents = pipeline.scheduler.add_noise(latents, noise, timestep)
                
                # UNet으로 디노이징
                for t in range(20):  # 빠른 생성 (20 스텝만)
                    noise_pred = unet(
                        noisy_latents,
                        timestep,
                        encoder_hidden_states=text_embeddings,
                        return_dict=False
                    )[0]
                    noisy_latents = noisy_latents - noise_pred * 0.05
                
                # Latent를 이미지로 디코딩
                result_latent = noisy_latents / pipeline.vae.config.scaling_factor
                result_image_tensor = pipeline.vae.decode(result_latent).sample
                
                # 텐서를 PIL 이미지로 변환
                result_image_tensor = (result_image_tensor / 2 + 0.5).clamp(0, 1)
                result_image_tensor = result_image_tensor.cpu().permute(0, 2, 3, 1).float().numpy()[0]
                result_image = Image.fromarray((result_image_tensor * 255).astype('uint8'))
            
            # 원본과 결과를 나란히 저장
            combined = Image.new('RGB', (2048, 1024))
            combined.paste(test_image.resize((1024, 1024)), (0, 0))
            combined.paste(result_image, (1024, 0))
            
            # 텍스트 추가 (스텝 정보)
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(combined)
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
            except:
                font = ImageDraw.getfont()
            
            draw.text((10, 10), f"Original", fill='white', font=font)
            draw.text((1034, 10), f"Step {step}", fill='white', font=font)
            
            combined.save(output_path, quality=90)
            
            # 다시 training 모드로
            unet.train()
            
            # 메모리 정리
            del img_tensor, latents, text_embeddings, noisy_latents, noise_pred, result_latent, result_image_tensor
            if torch.backends.mps.is_available():
                torch.mps.empty_cache()
            elif torch.cuda.is_available():
                torch.cuda.empty_cache()
                
        except Exception as e:
            logger.error(f"미리보기 생성 실패: {e}")
            import traceback
            traceback.print_exc()
    
    def _save_loss_graph(self, loss_history: list, output_path: Path):
        """Loss 그래프 저장"""
        try:
            import matplotlib
            matplotlib.use('Agg')  # GUI 없이 실행
            import matplotlib.pyplot as plt
            
            plt.figure(figsize=(12, 6))
            
            # Loss 그래프
            plt.subplot(1, 2, 1)
            plt.plot(loss_history, alpha=0.3, label='Loss')
            # 이동 평균 (100 스텝)
            if len(loss_history) > 100:
                moving_avg = []
                for i in range(len(loss_history)):
                    start = max(0, i - 50)
                    end = min(len(loss_history), i + 50)
                    moving_avg.append(sum(loss_history[start:end]) / (end - start))
                plt.plot(moving_avg, linewidth=2, label='Moving Average (100 steps)', color='red')
            
            plt.xlabel('Step')
            plt.ylabel('Loss')
            plt.title('Training Loss')
            plt.legend()
            plt.grid(True, alpha=0.3)
            
            # Loss 히스토그램
            plt.subplot(1, 2, 2)
            plt.hist(loss_history, bins=50, alpha=0.7, color='blue', edgecolor='black')
            plt.xlabel('Loss Value')
            plt.ylabel('Frequency')
            plt.title('Loss Distribution')
            plt.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig(output_path, dpi=100, bbox_inches='tight')
            plt.close()
            
            logger.info(f"📊 Loss 그래프 저장: {output_path}")
            
        except Exception as e:
            logger.warning(f"Loss 그래프 저장 실패: {e}")
    
    def _demo_train(self, dataset_path: str, output_path: str, 
                   steps: int, progress_callback: Optional[Callable]) -> bool:
        """데모용 학습 시뮬레이션"""
        import time
        
        dataset = self.prepare_dataset(dataset_path)
        
        if not dataset["images"]:
            logger.warning("데이터셋이 비어있습니다")
            return False
        
        logger.info(f"데모 학습 시작: {steps} 스텝")
        
        # 학습 시뮬레이션
        for step in range(steps):
            time.sleep(0.01)  # 학습 시뮬레이션
            
            if progress_callback:
                progress_callback(step / steps)
            
            if step % 100 == 0:
                logger.info(f"학습 진행: {step}/{steps}")
        
        # 더미 모델 파일 생성
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            f.write(f"# 데모 LoRA 모델\n")
            f.write(f"# 데이터셋: {dataset_path}\n")
            f.write(f"# 이미지 수: {len(dataset['images'])}\n")
            f.write(f"# 학습 스텝: {steps}\n")
            
        # 실제 사용을 위한 더미 safetensors 파일도 생성
        dummy_lora_path = output_file.with_suffix('.safetensors')
        with open(dummy_lora_path, 'wb') as f:
            # 최소한의 더미 데이터
            f.write(b'dummy_lora_data')
        
        logger.success(f"데모 학습 완료: {output_path}")
        return True
