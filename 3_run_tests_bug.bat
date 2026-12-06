@echo off
title VaultTest - step 3: run the same tests on the BUG firmware
cd /d "%~dp0"
set PY=python
if exist "%USERPROFILE%\anaconda3\python.exe" set PY=%USERPROFILE%\anaconda3\python.exe
echo First flash the bug build: run flash_bug.bat in the VaultTest_FW folder.
echo The LCD must show "v1.0  BUG BUILD". Start your phone recording now.
pause
"%PY%" src\vaulttest\run_manual.py --build bug
pause
