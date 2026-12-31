@echo off
title VaultTest - generate black box tests with both local models
call "%~dp0_env.bat"
%PY% -m vaulttest.tl.cli gen --model qwen2.5-coder:3b
%PY% -m vaulttest.tl.cli gen --model qwen2.5-coder:7b
pause
