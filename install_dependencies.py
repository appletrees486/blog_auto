#!/usr/bin/env python3
"""
네이버 블로그 자동화 프로그램 의존성 설치 스크립트
"""

import subprocess
import sys
import os

def install_requirements():
    """requirements.txt에서 의존성을 설치합니다."""
    print("🔧 네이버 블로그 자동화 프로그램 의존성 설치 중...")
    
    # requirements.txt 파일 경로
    requirements_file = os.path.join(os.path.dirname(__file__), "requirements.txt")
    
    if not os.path.exists(requirements_file):
        print("❌ requirements.txt 파일을 찾을 수 없습니다.")
        return False
    
    try:
        # pip install -r requirements.txt 실행
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", requirements_file
        ], 
        capture_output=True, 
        text=True, 
        check=True
        )
        
        print("✅ 모든 의존성 설치 완료!")
        print("이제 'python auto_blog.py' 명령어로 프로그램을 실행할 수 있습니다.")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 의존성 설치 실패: {e}")
        print(f"에러 출력: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 설치 중 예상치 못한 오류: {e}")
        return False

def check_python_version():
    """Python 버전을 체크합니다."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7 이상이 필요합니다.")
        print(f"현재 버전: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python 버전 확인: {version.major}.{version.minor}.{version.micro}")
    return True

def main():
    print("=== 네이버 블로그 자동화 프로그램 의존성 설치 ===")
    print()
    
    # Python 버전 체크
    if not check_python_version():
        return
    
    # 의존성 설치
    if install_requirements():
        print("\n🎉 설치가 완료되었습니다!")
        print("프로그램을 실행하려면: python auto_blog.py")
    else:
        print("\n❌ 설치에 실패했습니다.")
        print("수동으로 설치하려면: pip install -r requirements.txt")

if __name__ == "__main__":
    main()
