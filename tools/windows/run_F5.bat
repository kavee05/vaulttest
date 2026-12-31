@echo off
title VaultTest - analyse run F5 (video runs\F5.mp4)
call "%~dp0_env.bat"
%PY% -m vaulttest.tl.cli run --build F5 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F5 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F5 --model qwen2.5-coder:7b --tests reference --no-triage
pause
