# VaultTest

## A Sovereign Multi-Agent LLM System for Hardware-in-the-Loop Test Generation and Failure Triage of Embedded Firmware

Final Year Project (FYP 1: SAIA 3122, FYP 2), Bachelor of Artificial Intelligence, Faculty of Artificial Intelligence, Universiti Teknologi Malaysia

| | |
|---|---|
| Author | Kaveetiran A/L Sitambaram (A24AI0038) |
| Supervisor | Assoc. Prof. Dr. Noor Azurati binti Ahmad@Salleh |
| Session | 2026/2027 |
| Status | FYP 1: traffic light case study run on the real board (31/12/2026) |
| Live dashboard | https://vaulttest-dashboard.vercel.app |

---

## Overview

Embedded firmware is still tested largely by hand: an engineer reads the requirements, writes test cases, flashes the board, presses buttons and watches the result. Cloud AI tools could automate parts of this, but many organisations cannot send proprietary firmware and requirements to external services.

VaultTest automates requirements-based testing of embedded firmware on real hardware using language models that run entirely on local machines. Given a set of product requirements, the system:

1. generates a test case for each requirement,
2. executes the test on the physical board through a hardware-in-the-loop test rig,
3. decides PASS or FAIL from what is actually observed on the board, and
4. for failures, produces a diagnosis and a suggested fix for an engineer to review.

All language models run on the local machine through Ollama, so no requirement or source code is sent to an AI service. Only results that the engineer chooses to publish appear on the dashboard.

The system is demonstrated on a traffic light controller with a pedestrian crossing running on the Keil MCBSTM32F400 board. Black box functional tests check the colour sequence and timing on the real board, and white box analysis of the firmware code and pin map locates faults, including hardware-related faults such as a wrong pin number. The test rig only stimulates and observes the board; it never modifies the firmware under test.

![System architecture](docs/diagrams/architecture.png)

## Traffic Light Case Study Results (FYP 1)

The correct build (F0) and six seeded-fault builds (F1 to F6) were flashed to the MCBSTM32F400 through the ULINK2 and recorded with a hand-held phone. The LED analyser reads the six signals from each video, the verdicts are computed in code, and the triage agent reads the compiled code and the pin map. Tests came from two local models (Qwen2.5-Coder 7B and 3B) and from a hand-written baseline. Full numbers are in `results/` and on the live dashboard: https://vaulttest-dashboard.vercel.app (source in `dashboard/`).

| Build | Seeded fault | 7B generated tests | Baseline tests | 7B diagnosis |
|---|---|---|---|---|
| F0 | none | 6 of 7 passed (1 false alarm) | 8 of 8 passed | n/a |
| F1 | Button read from the wrong pin | detected | detected | right line and category |
| F2 | Car red and amber pins swapped | detected | detected | right line and category |
| F3 | Amber 1 s instead of 3 s | detected | detected | line missed |
| F4 | Walk green during car amber | detected | detected | right line, wrong category |
| F5 | Countdown skips one number | detected | detected | line missed |
| F6 | Button accepted during the crossing | detected | detected | line missed |

- Detection: 6 of 6 faults with both the generated and the baseline tests.
- False alarms on the correct build: 0 with the baseline tests, 1 with the 7B tests and 4 with the 3B tests. Each came from a generated test that was valid in form but wrong in meaning.
- Localisation by the triage agent: 3 of 6 (7B) and 2 of 6 (3B); right line and right category for 2 of 6 with both models.
- Test generation: 7B produced 6 of 7 valid tests in 46 s, and 3B produced 5 of 7 in 383 s, on an RTX 5060 laptop GPU.
- Timing on the correct build: amber 3.00 s, walk 11.02 s, press-to-amber 2.00 s, all within the ±0.1 s limits.

The LED analyser follows a hand-held camera using board features, and reads each LED's profile as recorded in the lamp test at reset. In two of the seven videos it misread one LED for up to about 3 s, when three neighbouring LEDs were lit at the same time. This did not hide either fault.

### Running the case study on Windows

The launchers in `tools/windows/` cover the whole run: `1_setup_python`, `2_pull_models`, `3_generate_tests`, `flash_F0` to `flash_F6` (Keil build and ULINK2 flash), `run_F0` to `run_F6` or `run_all` (analysis of `runs/F<n>.mp4`), and `9_dashboard`.

## Proof-of-Concept Results (FYP 1)

The FYP 1 proof of concept demonstrates the full chain on the target board: requirement, locally generated test case, execution on the real MCBSTM32F400, verdict and report. The same four generated test cases were run against two firmware builds: a correct build, and a seeded-fault build in which the joystick LEFT and RIGHT directions are deliberately swapped.

The four test cases have two roles:

- **Fault-detection tests** (joystick): cover the behaviour that contains the seeded fault. They should pass on the correct build and fail on the faulty build.
- **Control tests** (LED blinker and USER button): cover behaviour that the fault does not touch. They confirm that the board, firmware, test generator and executor work end to end, and that a fault in one feature is not reported against unrelated features. They should pass on both builds.

### Fault detection: joystick

| Test case (generated) | Requirement | Correct build | Seeded-fault build |
|---|---|---|---|
| TC-REQ-JOY-01 | Joystick LEFT shows `JOY : LEFT` within 200 ms while the blinker keeps running | PASS | FAIL (observed `JOY : RIGHT`) |
| TC-REQ-JOY-02 | Joystick RIGHT shows `JOY : RIGHT` within 200 ms | PASS | FAIL (observed `JOY : LEFT`) |

| Correct build | Seeded-fault build |
|---|---|
| ![Correct build joystick test](docs/evidence/2026-12-07_correct_build_joystick.gif) | ![Seeded-fault build joystick test](docs/evidence/2026-12-07_fault_build_joystick.gif) |
| Pushing the joystick shows the correct direction (`JOY : LEFT` for LEFT). Both tests pass. | Pushing LEFT shows `JOY : RIGHT`; pushing RIGHT shows `JOY : LEFT`. Both tests fail. |

The seeded fault affects the joystick only, so these are the only tests whose result differs between the two builds.

### Control tests: blinker and USER button

| Test case (generated) | Requirement | Correct build | Seeded-fault build |
|---|---|---|---|
| TC-REQ-LED-01 | LED LD1 blinks after reset (500 ms on / 500 ms off); LCD shows `LED : RUNNING` | PASS | PASS |
| TC-REQ-BTN-01 | USER button stops and restarts the blinker | PASS | PASS |

| Correct build | Seeded-fault build |
|---|---|
| ![Correct build control tests](docs/evidence/2026-12-07_correct_build_control_tests.gif) | ![Seeded-fault build control tests](docs/evidence/2026-12-07_fault_build_control_tests.gif) |
| LD1 blinks; the USER button toggles `LED : STOPPED` and `LED : RUNNING`. | Same behaviour as the correct build (LCD header `BUG BUILD`). The fault does not affect the blinker or the button. |

### Summary

| | Correct build | Seeded-fault build |
|---|---|---|
| Fault-detection tests | 2 / 2 passed | 0 / 2 passed |
| Control tests | 2 / 2 passed | 2 / 2 passed |
| **Total** | **4 / 4** | **2 / 4** |

The seeded fault was detected by exactly the tests that cover the affected behaviour, while the control tests continued to pass.

**Configuration**

- Test generation: qwen2.5-coder:3b served by Ollama on the development laptop, network disabled.
- Execution (FYP 1): a human tester follows the generated steps and records each observation. In FYP 2 this role is taken over by the Raspberry Pi test rig, using the same test case files.
- Verdict: computed by the executor from the recorded observations, not by the language model.

**Evidence**

| Item | Correct build | Seeded-fault build |
|---|---|---|
| Test report | [report](reports/20261207_041418_correct.md) | [report with reviewer remarks](reports/20261207_044507_bug.md) |
| Video | [part 1](docs/evidence/2026-12-07_test_run_correct_build_part1.mp4), [part 2](docs/evidence/2026-12-07_test_run_correct_build_part2.mp4), [part 3 (joystick)](docs/evidence/2026-12-07_test_run_correct_build_part3_joystick.mp4) | [part 1](docs/evidence/2026-12-07_test_run_bug_build_part1.mp4), [part 2 (joystick)](docs/evidence/2026-12-07_test_run_bug_build_part2.mp4), [part 3](docs/evidence/2026-12-07_test_run_bug_build_part3.mp4) |

- Generated test cases: [`tests/generated/`](tests/generated)
- Executor output: [terminal screenshot](docs/evidence/2026-12-07_test_run_terminal_all_pass.png)
- Firmware build and flash log (0 errors, verify OK): [build log](docs/evidence/2026-12-07_vaulttest_fw_build_log.htm)

**Observation on failure triage**

Test generation was reliable: all four test cases were valid on the first attempt. The language-model summary of the seeded-fault run, however, miscounted the results and attributed the failures to a timing delay rather than to swapped directions. The verdicts themselves were unaffected because they do not depend on the model. This motivates the FYP 2 triage design: counts supplied by code (implemented), firmware source provided to the triage agent through retrieval, and a comparison of model sizes. Details: [Finding F01](docs/findings/F01_triage_summary_wrong.md).

### Board bring-up

Before the proof of concept, the toolchain and local model were verified separately: the Keil Blinky example was built and flashed through the ULINK2 ([video](docs/evidence/2026-12-07_board_blinky_demo.mp4), [verify OK](docs/evidence/2026-12-07_keil_flash_verify_ok.jpg)), and the local model generated a valid test case with the laptop in airplane mode ([screenshot](docs/evidence/2026-12-07_offline_test_generation.png)).

## Hardware

| Component | Role | Phase |
|---|---|---|
| Keil MCBSTM32F400 evaluation board (STM32F407IG, Arm Cortex-M4) | Device under test: LEDs, USER button, joystick, colour LCD | FYP 1 |
| Keil ULINK2 debug adapter | Programming and flashing the board | FYP 1 |
| Development laptop (AMD Ryzen, Windows 11) | Firmware build, local language model, test execution and reporting | FYP 1 |
| Raspberry Pi 5 | Test rig controller: drives board inputs through GPIO and optocouplers, captures serial output | FYP 2 |
| Raspberry Pi Camera Module | Reads LCD text (OCR) and LED state | FYP 2 |
| USB-RS232 adapter | Serial log capture from the board | FYP 2 |
| ADS1115 ADC | Analogue measurements, e.g. potentiometer voltage | FYP 2 |
| UTM FAI HPC (access approved) | Larger local models for comparison experiments | FYP 2 |
| Infineon PSoC board (subject to supervisor approval) | Second device under test to show board independence | FYP 2 |

How the rig drives the board without mechanical actuators: [`docs/rig_explained.md`](docs/rig_explained.md).

## Software

| Layer | Tool | Phase |
|---|---|---|
| Firmware toolchain | Keil MDK 5.43a (µVision), Arm Compiler 6, CMSIS 6.4.0, CMSIS-RTX5 RTOS | FYP 1 |
| Board support | Keil::STM32F4xx_DFP 2.17.1, Keil::MDK-Middleware 7.17.0 (LED, Buttons, Joystick, Graphic LCD) | FYP 1 |
| Local model runtime | Ollama | FYP 1 |
| Language model | Qwen2.5-Coder 3B (7B and larger models to be compared) | FYP 1 |
| Implementation | Python 3, PyYAML, Requests | FYP 1 |
| Test generator | `src/vaulttest/generate_test.py`: requirement to validated test case, local host enforced | FYP 1 |
| Executor and report | `src/vaulttest/run_manual.py`: guided execution, verdicts, Markdown/HTML/JSON report | FYP 1 |
| Retrieval (RAG) | ChromaDB with a local embedding model over firmware source and datasheets | FYP 2 |
| Agents | Requirements analyser, test generator, executor, test repair, failure triage | FYP 2 |
| Orchestration | LangGraph, with an audit log of every agent action | FYP 2 |
| Rig control | Python on Raspberry Pi OS (GPIO, serial, camera, OCR) | FYP 2 |
| Dashboard | Streamlit on localhost: requirements, live results, traceability report, approve/reject fixes | FYP 2 |

## Reproducing the Proof of Concept

Requirements: Windows laptop with Keil MDK 5.43a and the packs above, ULINK2 connected to the MCBSTM32F400, Python 3 (`pip install -r requirements.txt`), Ollama with `qwen2.5-coder:3b` pulled. Full setup notes: [`docs/setup_fyp1_poc.md`](docs/setup_fyp1_poc.md).

| Step | Script | Action |
|---|---|---|
| 1 | `firmware/vaulttest_fw/flash_correct.bat` | Builds the firmware with the fault disabled and flashes it through the ULINK2. Close µVision first. |
| 2 | `1_generate_tests.bat` | The local model generates test cases for REQ-LED-01, REQ-BTN-01, REQ-JOY-01 and REQ-JOY-02 into `tests/generated/`. |
| 3 | `2_run_tests_correct.bat` | Runs the test cases on the correct build. The executor prompts for each step and observation, then writes the report to `reports/`. |
| 4 | `firmware/vaulttest_fw/flash_bug.bat` | Builds the seeded-fault firmware (LCD header shows `BUG BUILD`) and flashes it. |
| 5 | `3_run_tests_bug.bat` | Runs the same test cases on the seeded-fault build. |
| 6 | `firmware/vaulttest_fw/flash_correct.bat` | Restores the correct firmware. |

## Repository Structure

```
boards/          Board adapter: inputs, observations and actions available on the MCBSTM32F400
requirements/    Product requirements (REQ-*.yaml)
firmware/        Firmware under test (Keil µVision project, correct and seeded-fault builds)
src/vaulttest/   Test generator, executor and report; agents, RAG and orchestrator (FYP 2)
tests/generated/ Test cases generated by the local model
reports/         Test reports from runs on the board
docs/            PRD, diagrams, schedule, setup notes, findings, evidence
notebooks/       Colab notebook for model experiments on public samples
rig/             Raspberry Pi rig software (FYP 2)
eval/            Seeded-fault experiments (FYP 2)
```

## Project Status

| Phase | Scope | Status |
|---|---|---|
| 0 | Title, proposal, PRD, architecture | Completed |
| 1 | Literature review (Chapter 2) | Revised after supervisor review, 18/12/2026 |
| 2 | Toolchain and board bring-up | Completed |
| 3 | Methodology and system design (Chapters 3 and 4) | Completed in the UTM template |
| 4 | Proof of concept on the board | Completed: correct build 4/4, seeded-fault build 2/4 |
| 4b | Traffic light case study with black box and white box AI testing, dashboard | Completed: 21 runs on the real board, 31/12/2026 |
| 5 | FYP 1 report, poster and presentation | Report sent for supervisor review; poster and presentation for Week 16 |
| 6 | Raspberry Pi rig and the five agents | FYP 2 |
| 7 | Seeded-fault experiments and model comparison | FYP 2 |
| 8 | Final report and demonstration | FYP 2 |

Detailed progress: [PROGRESS.md](PROGRESS.md). FYP 1 schedule: [docs/fyp1_schedule.md](docs/fyp1_schedule.md). Findings: [docs/findings](docs/findings/README.md).

## Acknowledgements

Keil MCBSTM32F400 board and ULINK2 provided by the supervisor. The firmware project is based on the Keil MCBSTM32F400 Demo example (Arm Limited, BSD-3-Clause).
