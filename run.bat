@echo off
rem Windows launcher: sets up a local Python environment on first run, then opens ytgrab.
cd /d "%~dp0"
if not exist .venv (
    echo First run: installing dependencies...
    python -m venv .venv || (echo Python not found. Install it from python.org ^(tick "Add to PATH"^). & pause & exit /b 1)
    .venv\Scripts\python -m pip install -q -r requirements.txt || (pause & exit /b 1)
)
start "" .venv\Scripts\pythonw ytgrab.py
