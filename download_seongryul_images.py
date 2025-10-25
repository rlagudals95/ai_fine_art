#!/usr/bin/env python3
"""
성률 작가 작품 이미지 다운로드 스크립트

Instagram URL들을 이미지 파일로 다운로드합니다.
"""

import os
import json
import requests
from pathlib import Path
from urllib.parse import urlparse
import time

def download_image(url, filename, max_retries=3):
    """이미지 다운로드 함수"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    for attempt in range(max_retries):
        try:
            print(f"다운로드 중: {filename} (시도 {attempt + 1}/{max_retries})")
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            print(f"✅ 완료: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ 실패 (시도 {attempt + 1}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2)  # 재시도 전 대기
            
    return False

def main():
    print("🎨 성률 작가 작품 이미지 다운로드 시작!")
    print("=" * 50)
    
    # URL 목록 로드
    urls_file = "성률_작품들"
    if not os.path.exists(urls_file):
        print(f"❌ {urls_file} 파일을 찾을 수 없습니다.")
        return
    
    with open(urls_file, 'r', encoding='utf-8') as f:
        urls = json.load(f)
    
    print(f"📋 총 {len(urls)}개의 이미지를 다운로드합니다.")
    
    # 다운로드 디렉토리 생성
    download_dir = Path("data/styles/seongryul")
    download_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 저장 경로: {download_dir}")
    print()
    
    # 다운로드 실행
    success_count = 0
    failed_urls = []
    
    for i, url in enumerate(urls, 1):
        # 파일명 생성 (001.jpg, 002.jpg, ...)
        filename = download_dir / f"{i:03d}.jpg"
        
        # 이미 존재하면 스킵
        if filename.exists():
            print(f"⏭️  건너뛰기: {filename} (이미 존재)")
            success_count += 1
            continue
        
        # 다운로드 시도
        if download_image(url, filename):
            success_count += 1
        else:
            failed_urls.append((i, url))
        
        # 서버 부하 방지를 위한 짧은 대기
        time.sleep(0.5)
        
        # 진행률 표시
        if i % 10 == 0:
            print(f"📊 진행률: {i}/{len(urls)} ({i/len(urls)*100:.1f}%)")
            print()
    
    # 결과 요약
    print("=" * 50)
    print("📊 다운로드 완료!")
    print(f"✅ 성공: {success_count}/{len(urls)} 개")
    print(f"❌ 실패: {len(failed_urls)} 개")
    
    if failed_urls:
        print("\n❌ 실패한 URL들:")
        for i, url in failed_urls:
            print(f"  {i:03d}: {url[:80]}...")
        
        # 실패한 URL들을 파일로 저장
        failed_file = "failed_downloads.json"
        with open(failed_file, 'w', encoding='utf-8') as f:
            json.dump(failed_urls, f, indent=2, ensure_ascii=False)
        print(f"\n💾 실패한 URL들을 {failed_file}에 저장했습니다.")
    
    print(f"\n🎯 다운로드된 이미지들: {download_dir}")
    print("이제 AI Artist에서 '성률' 스타일로 학습할 수 있습니다!")
    
    # AI Artist 사용 안내
    print("\n" + "=" * 50)
    print("🎨 AI Artist에서 사용하는 방법:")
    print("1. python3 run_web_gui.py 실행")
    print("2. /train 페이지로 이동") 
    print("3. 스타일 이름: 'seongryul' 입력")
    print("4. 다운로드된 이미지들 업로드")
    print("5. 학습 시작!")

if __name__ == "__main__":
    main()
