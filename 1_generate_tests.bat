@echo off
title VaultTest - step 1: local AI writes the tests
cd /d "%~dp0"
set PY=python
if exist "%USERPROFILE%\anaconda3\python.exe" set PY=%USERPROFILE%\anaconda3\python.exe
if exist tests\generated\TC-*.yaml del /q tests\generated\TC-*.yaml
for %%R in (REQ-LED-01 REQ-BTN-01 REQ-JOY-01 REQ-JOY-02) do (
  echo ==================================================
  echo Requirement %%R
  type requirements\%%R.yaml
  echo.
  echo Local model is writing the test case...
  "%PY%" src\vaulttest\generate_test.py requirements\%%R.yaml
)
echo.
echo Done. 4 test cases are in tests\generated. Next: 2_run_tests_correct.bat
pause
