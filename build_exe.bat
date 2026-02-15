@echo off
REM Build the Deep Filter GUI into an executable using PyInstaller
cd /d %~dp0
if not exist .venv\Scripts\pyinstaller.exe (
    echo Installing pyinstaller...
    .venv\Scripts\python.exe -m pip install pyinstaller
)
.venv\Scripts\pyinstaller.exe --onefile --noconsole --name DeepFilterGUI deep_filter_gui.py
if exist dist\DeepFilterGUI.exe move /Y dist\DeepFilterGUI.exe DeepFilterGUI.exe
