@echo off
chcp 65001 >nul
title Build EXE - Phasmophobia Save Editor
cd /d "%~dp0"

echo == Installing build dependencies ==
python -m pip install --upgrade pyinstaller pycryptodome
if errorlevel 1 goto err

echo.
echo == Building single-file EXE ==
python -m PyInstaller --noconfirm --onefile --windowed ^
  --name "PhasmoSaveEditor" ^
  --hidden-import "Crypto.Cipher.AES" ^
  phasmo_editor.py
if errorlevel 1 goto err

echo.
echo Done!  EXE:  dist\PhasmoSaveEditor.exe
pause
exit /b 0

:err
echo.
echo Build FAILED. Is Python installed?  https://python.org
pause
exit /b 1
