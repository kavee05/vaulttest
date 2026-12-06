# How the Raspberry Pi rig "presses" the board (FYP 2)

No motors. The joystick and the USER button are just small switches. When you push one, it connects a signal line to ground (0 V) and the microcontroller reads that line as "pressed".

The Pi does the same thing electrically:

1. A wire is soldered or clipped onto the signal line of each switch (joystick LEFT, RIGHT, UP, DOWN, SELECT, USER) and onto the RESET line. The exact test points come from `Documentation/mcbstm32f400-schematics_V1.2.pdf` in the Keil pack.
2. Each wire goes through an optocoupler or a small transistor to one Pi GPIO pin. This keeps the Pi and the board electrically separate, so a wiring mistake cannot damage either one.
3. When the test step says `press joystick_left`, the Pi switches that GPIO on. The transistor pulls the LEFT line to ground, which is exactly what your finger does. `release` switches it off again.

Reading the result:

- A **Pi Camera** points at the board. It reads the LCD text with OCR (`JOY : LEFT`) and watches whether LD1 is blinking.
- The board's **RS232 serial port** goes to the Pi through a USB-serial adapter for log messages (`uart_log`, added later).
- An ADS1115 ADC can read voltages such as the potentiometer (`pot_voltage`).

Why not a motor or servo pushing the joystick? It would work, but it is slower, wears the joystick, and is harder to time to 200 ms. The electrical method is how industry test rigs do it.

## FYP 1 vs FYP 2

| | FYP 1 (now) | FYP 2 |
|---|---|---|
| Who presses | The tester, following the AI-generated steps on screen | Pi GPIO through optocouplers |
| Who reads LCD / LED | The tester, answering y/n | Pi Camera + OCR |
| Proof | Report from `run_manual.py` + phone video | Report + camera snapshots, saved automatically |
| Test files | Same YAML test cases | Same YAML test cases |

The test cases do not change between the two. Only the executor changes, which is the point of the design.
