@echo off
chcp 65001 > nul
echo === 네이버 블로그 자동화 프로그램 ===
echo.

REM 가상환경 활성화 (있는 경우)
if exist ".venv\Scripts\activate.bat" (
    echo 가상환경 활성화 중...
    call .venv\Scripts\activate.bat
)

REM 의존성 테스트
echo 의존성 테스트 중...
python test_imports.py

REM 의존성 설치
echo.
echo 의존성 설치 중...
python -m pip install -r requirements.txt

REM 프로그램 실행
echo.
echo 프로그램 실행 중...
python auto_blog.py

pause
