@echo off
title VaultTest - build and flash firmware F6
call "%~dp0_env.bat"
echo Close uVision first if it is open.
%PY% -m vaulttest.tl.cli flash --build F6
pause
