#!/usr/bin/env python3
"""
AI Artist CLI 버전

GUI 없이 명령행에서 사용할 수 있는 AI Artist입니다.
"""

import sys
import argparse
from pathlib import Path
from PIL import Image

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

def main():
    parser = argparse.ArgumentParser(
        description="AI Artist CLI - 실제 AI 스타일 변환 도구",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  python ai_artist_cli.py --input photo.jpg --style oil_painting --output result.png
  python ai_artist_cli.py --input photo.jpg --style watercolor --steps 20 --output art.png
  python ai_artist_cli.py --list-styles  # 사용 가능한 스타일 목록 보기
        """
    )
    
    parser.add_argument("--input", "-i", type=str, help="입력 이미지 파일 경로")
    parser.add_argument("--output", "-o", type=str, help="출력 이미지 파일 경로")
    parser.add_argument("--style", "-s", type=str, default="oil_painting", 
                       help="스타일 (oil_painting, watercolor, sketch, default)")
    parser.add_argument("--prompt", "-p", type=str, default="beautiful artwork",
                       help="추가 프롬프트")
    parser.add_argument("--steps", type=int, default=20, 
                       help="추론 스텝 수 (기본값: 20)")
    parser.add_argument("--guidance", type=float, default=7.0,
                       help="가이던스 스케일 (기본값: 7.0)")
    parser.add_argument("--controlnet-strength", type=float, default=1.0,
                       help="ControlNet 강도 (기본값: 1.0)")
    parser.add_argument("--list-styles", action="store_true",
                       help="사용 가능한 스타일 목록 출력")
    
    args = parser.parse_args()
    
    try:
        from ai_artist.utils.config import load_config
        from ai_artist.utils.logging import setup_logging
        from ai_artist.core.pipeline import StyleTransferPipeline
        
        # 로깅 설정
        setup_logging(level="INFO")
        
        # 설정 로드
        config = load_config()
        config["models_dir"] = "models"
        
        # 파이프라인 초기화
        print("🔧 AI Artist 파이프라인 초기화 중...")
        pipeline = StyleTransferPipeline(config)
        
        # 스타일 목록 출력
        if args.list_styles:
            styles = pipeline.list_available_styles()
            print(f"\n🎨 사용 가능한 스타일:")
            for style in styles:
                print(f"  - {style}")
            print(f"\n📊 모드: {'데모' if pipeline.demo_mode else '실제 AI'}")
            return
        
        # 입력 검증
        if not args.input:
            print("❌ 입력 이미지를 지정해주세요. --input 옵션을 사용하세요.")
            return
        
        if not args.output:
            print("❌ 출력 경로를 지정해주세요. --output 옵션을 사용하세요.")
            return
        
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"❌ 입력 파일이 존재하지 않습니다: {input_path}")
            return
        
        # 이미지 로드
        print(f"📂 이미지 로드 중: {input_path}")
        try:
            input_image = Image.open(input_path)
            print(f"✅ 이미지 로드 완료: {input_image.size}")
        except Exception as e:
            print(f"❌ 이미지 로드 실패: {e}")
            return
        
        # 스타일 변환
        print(f"\n🎨 스타일 변환 시작...")
        print(f"  스타일: {args.style}")
        print(f"  프롬프트: {args.prompt}")
        print(f"  스텝: {args.steps}")
        print(f"  가이던스: {args.guidance}")
        print(f"  ControlNet 강도: {args.controlnet_strength}")
        
        if not pipeline.demo_mode:
            print("⚠️  실제 AI 처리 중... 시간이 걸릴 수 있습니다.")
        
        result = pipeline.generate(
            input_image=input_image,
            style_name=args.style,
            prompt=args.prompt,
            steps=args.steps,
            guidance_scale=args.guidance,
            controlnet_strength=args.controlnet_strength
        )
        
        # 결과 저장
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        result.save(output_path)
        print(f"\n✅ 변환 완료!")
        print(f"💾 결과 저장: {output_path}")
        print(f"📏 결과 크기: {result.size}")
        
        # 파일 크기 정보
        file_size = output_path.stat().st_size / (1024 * 1024)  # MB
        print(f"📦 파일 크기: {file_size:.1f} MB")
        
    except ImportError as e:
        print(f"❌ 모듈 임포트 실패: {e}")
        print("필요한 패키지를 설치해주세요:")
        print("pip install torch diffusers transformers controlnet-aux loguru pillow numpy")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 실행 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
