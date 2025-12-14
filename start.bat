@echo off
setlocal

set VENV_DIR=venv

if not exist %VENV_DIR% (
    echo Creating virtual environment...
    python -m venv %VENV_DIR%
)

echo Activating virtual environment...
call %VENV_DIR%\Scripts\activate.bat

echo Checking dependencies...
pip install -r requirements.txt

echo Starting Screen Recorder...
python main.py

pause
