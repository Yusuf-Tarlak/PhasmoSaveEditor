@echo off
chcp 65001 >nul
title Phasmophobia Kayit Duzenleyici
cd /d "%~dp0"
echo Program baslatiliyor...
python phasmo_editor.py
if errorlevel 1 (
  echo.
  echo Bir hata olustu. Python kurulu mu?  https://python.org
  pause
)
