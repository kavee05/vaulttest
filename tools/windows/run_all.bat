@echo off
title VaultTest - analyse all runs F0 to F6
call "%~dp0_env.bat"
%PY% -m vaulttest.tl.cli run --build F0 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F0 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F0 --model qwen2.5-coder:7b --tests reference --no-triage
%PY% -m vaulttest.tl.cli run --build F1 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F1 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F1 --model qwen2.5-coder:7b --tests reference --no-triage
%PY% -m vaulttest.tl.cli run --build F2 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F2 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F2 --model qwen2.5-coder:7b --tests reference --no-triage
%PY% -m vaulttest.tl.cli run --build F3 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F3 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F3 --model qwen2.5-coder:7b --tests reference --no-triage
%PY% -m vaulttest.tl.cli run --build F4 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F4 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F4 --model qwen2.5-coder:7b --tests reference --no-triage
%PY% -m vaulttest.tl.cli run --build F5 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F5 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F5 --model qwen2.5-coder:7b --tests reference --no-triage
%PY% -m vaulttest.tl.cli run --build F6 --model qwen2.5-coder:7b --tests generated
%PY% -m vaulttest.tl.cli run --build F6 --model qwen2.5-coder:3b --tests generated
%PY% -m vaulttest.tl.cli run --build F6 --model qwen2.5-coder:7b --tests reference --no-triage
echo ALL RUNS DONE
pause
