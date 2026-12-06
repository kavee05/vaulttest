# FYP 1 proof of concept: setup guide

Goal for the 07/12/2026 meeting: show (A) the board programmed from Keil, and (B) the local AI writing a test from a requirement, offline.

## A. Keil board (Windows laptop)
1. Download **Keil MDK** (MDK-Arm) from keil.arm.com and install it. The free MDK-Community / Lite edition is enough for small programs.
2. Open **Pack Installer** in µVision, search **MCBSTM32F400**, install the board support pack (`Keil::MCBSTM32F400_BSP`) and `Keil::STM32F4xx_DFP`.
3. In Pack Installer > Examples tab, copy the **Blinky** example for MCBSTM32F400.
4. Connect: ULINK2 → board JTAG/SWD header, ULINK2 USB → laptop, board power on.
5. Options for Target > Debug: select **ULINK2/ME Cortex Debugger**, Settings → port **SW**, the device should appear.
6. Build (F7), then Flash > Download (F8). LEDs should blink. **Record a short video** — this is result A.
7. Optional: the RS232 port with a USB-RS232 adapter and PuTTY (115200 8N1) to see serial output.

Command-line build/flash (needed later by the executor):
```
UV4.exe -b Blinky.uvprojx -o build_log.txt
UV4.exe -f Blinky.uvprojx -o flash_log.txt
```

## B. Local AI test generation (laptop, offline)
1. Install **Ollama for Windows** from ollama.com and run `ollama pull qwen2.5-coder:3b` (about 2 GB; try `7b` if the laptop handles it).
2. Install Python 3.11+, then in the repo folder:
   ```
   pip install -r requirements.txt
   python src/vaulttest/generate_test.py requirements/REQ-JOY-01.yaml
   ```
3. Turn Wi-Fi **off** and run it again to prove it works offline.
4. Screenshot the terminal and `tests/generated/TC-JOY-01.yaml` — this is result B.

If the laptop is too slow, use `notebooks/colab_generate.ipynb` on Colab (public sample only).
