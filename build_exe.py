import os
import subprocess
import sys

def install_pyinstaller():
    """PyInstaller 설치"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller가 성공적으로 설치되었습니다.")
        return True
    except subprocess.CalledProcessError:
        print("PyInstaller 설치에 실패했습니다.")
        return False

def build_exe():
    """EXE 파일 빌드"""
    try:
        print("EXE 파일 빌드를 시작합니다...")
        
        # PyInstaller 명령어
        cmd = [
            "pyinstaller",
            "--onefile",  # 단일 파일로 생성
            "--windowed",  # 콘솔 창 숨김
            "--name=네이버블로그자동화",  # 실행 파일 이름
            "--icon=icon.ico",  # 아이콘 (있는 경우)
            "--add-data=chromedriver.exe;.",  # ChromeDriver 포함
            "--hidden-import=tkinter",
            "--hidden-import=tkinter.ttk",
            "--hidden-import=tkinter.messagebox",
            "--hidden-import=tkinter.scrolledtext",
            "--hidden-import=selenium",
            "--hidden-import=pyperclip",
            "auto_blog_gui.py"
        ]
        
        # 아이콘이 없으면 제거
        if not os.path.exists("icon.ico"):
            cmd.remove("--icon=icon.ico")
        
        # ChromeDriver가 없으면 제거
        if not os.path.exists("chromedriver.exe"):
            cmd.remove("--add-data=chromedriver.exe;.")
        
        # 빌드 실행
        subprocess.check_call(cmd)
        
        print("EXE 파일 빌드가 완료되었습니다!")
        print("dist 폴더에 '네이버블로그자동화.exe' 파일이 생성되었습니다.")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"EXE 파일 빌드에 실패했습니다: {e}")
        return False
    except Exception as e:
        print(f"오류 발생: {e}")
        return False

def main():
    print("네이버 블로그 자동화 EXE 빌더")
    print("=" * 40)
    
    # PyInstaller 설치 확인
    try:
        import PyInstaller
        print("PyInstaller가 이미 설치되어 있습니다.")
    except ImportError:
        print("PyInstaller를 설치합니다...")
        if not install_pyinstaller():
            return
    
    # EXE 파일 빌드
    if build_exe():
        print("\n빌드가 성공적으로 완료되었습니다!")
        print("dist 폴더에서 '네이버블로그자동화.exe' 파일을 찾을 수 있습니다.")
    else:
        print("\n빌드에 실패했습니다.")

if __name__ == "__main__":
    main() 