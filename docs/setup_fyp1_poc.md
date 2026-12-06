# Setup Guide: FYP 1 Proof of Concept

This guide describes how to set up the development laptop to build the firmware, run the local model and execute the proof-of-concept tests.

## 1. Firmware toolchain (Windows)

1. Install Keil MDK 5.43a (µVision). The MDK Community licence for non-commercial use has no code-size limit and is sufficient.
2. In Pack Installer, install:
   - `Keil::STM32F4xx_DFP` version **2.17.1**. Version 3.x no longer contains the MCB evaluation boards.
   - `Keil::MDK-Middleware` version **7.17.0**. Version 8.x removed the Board Support API used by the firmware.
3. Connect the ULINK2 to the board's JTAG/SWD header and to the laptop over USB, and power the board.
4. Open `firmware/vaulttest_fw/VaultTest_FW.uvprojx`. The pack versions are fixed in the project (Project > Manage > Select Software Packs).
5. Build (F7) and download (F8), or use `flash_correct.bat` / `flash_bug.bat`, which call `UV4.exe -b` and `UV4.exe -f` from the command line.

## 2. Local model

1. Install Ollama for Windows and pull the model:
   ```
   ollama pull qwen2.5-coder:3b
   ```
2. Install Python 3 and the dependencies from the repository root:
   ```
   pip install -r requirements.txt
   ```
3. Generate a test case for one requirement:
   ```
   python src/vaulttest/generate_test.py requirements/REQ-JOY-01.yaml
   ```
   The generator refuses any model host other than `localhost`, so requirements and board details never leave the machine. Disable the network to confirm offline operation.

## 3. Running the tests

See *Reproducing the Proof of Concept* in the [README](../README.md). The executor (`src/vaulttest/run_manual.py`) guides the tester through each step, records observations, computes verdicts and writes Markdown, HTML and JSON reports to `reports/`.

## Known issues encountered during setup

| Issue | Resolution |
|---|---|
| MCBSTM32F400 not listed in the board selector | Install STM32F4xx_DFP 2.17.1 from *Previous versions*; 3.x dropped the MCB boards. |
| Board Support components missing | Fix MDK-Middleware to 7.17.0 in Select Software Packs and untick "use latest". |
| Pack descriptions failed to load (fatal error on `Geehy.APM32F00x_DFP.pdsc`) | Move the corrupt file out of `%LOCALAPPDATA%\Arm\Packs\.Web`. |
| Pack Installer started by the MDK installer runs with administrator rights | Close it and reopen Pack Installer from µVision. |
| `API not available` error when opening a project copied from an older pack example | Correct the API version in the project file, then use *Resolve* in Manage Run-Time Environment. |
