@echo off
title VaultTest dashboard (localhost)
call "%~dp0_env.bat"
start "" http://localhost:8501
%PY% -m vaulttest.tl.cli serve --port 8501
