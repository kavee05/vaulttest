@echo off
title VaultTest - step 2: run the tests on the CORRECT firmware
cd /d "%~dp0"
set PY=python
if exist "%USERPROFILE%\anaconda3\python.exe" set PY=%USERPROFILE%\anaconda3\python.exe
echo Make sure the board shows "v1.0  MCBSTM32F400" on the LCD (correct firmware).
echo Start your phone recording now.
pause
"%PY%" src\vaulttest\run_manual.py --build correct
pause
