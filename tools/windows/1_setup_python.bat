@echo off
title VaultTest - install Python packages
call "%~dp0_env.bat"
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements-tl.txt
echo.
echo Done.
pause
