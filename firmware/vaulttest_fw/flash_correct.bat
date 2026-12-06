@echo off
title VaultTest - build and flash the CORRECT firmware
cd /d "%~dp0"
set UV4=%LOCALAPPDATA%\Keil_v5\UV4\UV4.exe
if not exist "%UV4%" set UV4=C:\Keil_v5\UV4\UV4.exe
echo Close uVision first if it is open, then press a key.
pause
powershell -NoProfile -Command "(Get-Content vaulttest_fw.c) -replace '#define SEED_BUG   [01]', '#define SEED_BUG   0' | Set-Content vaulttest_fw.c"
echo Building...
"%UV4%" -b VaultTest_FW.uvprojx -t "Debug" -j0 -o build_log.txt
type build_log.txt | findstr /C:"Error(s)"
echo Flashing through the ULINK2...
"%UV4%" -f VaultTest_FW.uvprojx -t "Debug" -j0 -o flash_log.txt
type flash_log.txt | findstr /C:"Verify" /C:"Error"
echo.
echo Done. Press RESET on the board if the LCD did not change.
pause
