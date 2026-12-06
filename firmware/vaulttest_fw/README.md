# VaultTest firmware (MCBSTM32F400)

Firmware under test for the FYP 1 proof of concept. Two features run at the same time as two RTOS threads:

| Feature | What it does | What the tester sees |
|---|---|---|
| Blinker | LED LD1 blinks 500 ms on / 500 ms off. USER button stops it, press again to restart. | LD1 blinking, LCD `LED : RUNNING` / `LED : STOPPED` |
| Joystick | Shows the direction being pushed, checked every 20 ms. | LCD `JOY : LEFT`, `JOY : RIGHT`, `JOY : UP`, `JOY : DOWN`, `JOY : SELECT`, `JOY : NONE` |

`SEED_BUG` in `vaulttest_fw.c` plants a known bug on purpose (joystick LEFT and RIGHT swapped). The LCD header shows `BUG BUILD` so the video makes clear which build is on the board.

- `flash_correct.bat`: sets `SEED_BUG 0`, builds and flashes through the ULINK2 (close µVision first).
- `flash_bug.bat`: sets `SEED_BUG 1`, builds and flashes.

Built from the Keil MCBSTM32F400 Demo project template (Keil::STM32F4xx_DFP 2.17.1, Keil::MDK-Middleware 7.17.0 Board Support: LED, Buttons, Joystick, Graphic LCD; CMSIS-RTX5). First build and flash on 07/12/2026: 0 errors, Verify OK (`docs/evidence/2026-12-07_vaulttest_fw_build_log.htm`).
