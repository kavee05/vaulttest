@echo off
title VaultTest - analyse run F3 (video runs\F3.mp4)
call "%~dp0_env.bat"
%PY% -m vaulttest.tl.cli run --build F3 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F3 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F3 --model qwen2.5-coder:7b --tests reference --no-triage
pause
