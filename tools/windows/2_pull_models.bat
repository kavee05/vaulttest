@echo off
title VaultTest - download the local models
call "%~dp0_env.bat"
ollama pull qwen2.5-coder:3b
ollama pull qwen2.5-coder:7b
ollama list
pause
