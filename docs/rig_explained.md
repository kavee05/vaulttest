# Test Rig Design: How the Raspberry Pi Drives the Board (FYP 2)

The rig uses no motors or mechanical actuators. The joystick and the USER button are switches: pressing one connects a signal line to ground (0 V), which the microcontroller reads as "pressed".

The Pi does the same thing electrically:

1. A wire is soldered or clipped onto the signal line of each switch (joystick LEFT, RIGHT, UP, DOWN, SELECT, USER) and onto the RESET line. The exact test points come from `Documentation/mcbstm32f400-schematics_V1.2.pdf` in the Keil pack.
2. Each wire goes through an optocoupler or a small transistor to one Pi GPIO pin. This keeps the Pi and the board electrically separate, so a wiring mistake cannot damage either one.
3. When the test step says `press joystick_left`, the Pi switches that GPIO on. The transistor pulls the LEFT line to ground, exactly as a physical press does. `release` switches it off again.

Reading the result:

- A **Pi Camera** points at the board. It reads the LCD text with OCR (`JOY : LEFT`) and watches whether LD1 is blinking.
- The board's **RS232 serial port** goes to the Pi through a USB-serial adapter for log messages (`uart_log`, added later).
- An ADS1115 ADC can read voltages such as the potentiometer (`pot_voltage`).

A servo or solenoid pressing the joystick was considered and rejected: it is slower, wears the switch, and is harder to time within 200 ms. Electrical stimulation is the usual approach in industrial hardware-in-the-loop rigs.

## FYP 1 vs FYP 2

| | FYP 1 (now) | FYP 2 |
|---|---|---|
| Who presses | The tester, following the AI-generated steps on screen | Pi GPIO through optocouplers |
| Who reads LCD / LED | The tester, answering y/n | Pi Camera + OCR |
| Proof | Report from `run_manual.py` + phone video | Report + camera snapshots, saved automatically |
| Test files | Same YAML test cases | Same YAML test cases |

The test cases are identical in both phases; only the executor changes. This separation is a deliberate design choice.
