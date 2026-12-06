# VaultTest

**A Sovereign Multi-Agent LLM System for Hardware-in-the-Loop Test Generation and Failure Triage of Embedded Firmware**

Final Year Project (SAIA 3122 FYP 1 / FYP 2), Bachelor of Artificial Intelligence, Universiti Teknologi Malaysia
Student: Kaveetiran A/L Sitambaram (A24AI0038) · Supervisor: Assoc. Prof. Dr. Noor Azurati binti Ahmad@Salleh

---

## What it does

An engineer uploads product requirements. VaultTest writes test cases for each requirement, builds and flashes the firmware, runs the tests on a real board through a small test rig, and reports pass or fail per requirement. When a test fails, the AI explains why and suggests a fix. The engineer approves every change. Everything runs offline on local hardware, so no source code leaves the machine.

![Architecture](docs/diagrams/architecture.png)

## Hardware

| Part | Role |
|---|---|
| Keil MCBSTM32F400 (STM32F407) | Device under test |
| ULINK2 + Keil MDK (Windows) | Build and flash |
| Raspberry Pi 5 | Test controller: GPIO inputs, serial capture, relay, ADC, camera |
| AMD Ryzen laptop (Vulkan) or UTM lab GPU PC | Local AI node |

## Software

| Layer | Tool |
|---|---|
| Local LLM | llama.cpp / Ollama with Qwen2.5-Coder |
| Retrieval | ChromaDB + local embedding model |
| Agents | Requirements analyser, Test generator, Executor, Repair (fixes tests only), Triage |
| Orchestration | LangGraph |

## Repository layout

```
docs/          PRD, diagrams, meeting notes
requirements/  Sample product requirements (REQ-*)
firmware/      Board firmware and seeded-fault variants
rig/           Raspberry Pi test controller scripts
src/vaulttest/ AI agents, RAG, orchestrator, report
tests/         Unit tests for VaultTest itself
eval/          Seeded-fault experiments and results
```


## Run the FYP 1 proof of concept (Windows laptop)

1. `firmware/vaulttest_fw/flash_correct.bat`: build and flash the firmware (blinker + joystick together).
2. `1_generate_tests.bat`: the local model writes test cases for REQ-LED-01, REQ-BTN-01, REQ-JOY-01, REQ-JOY-02 (offline).
3. `2_run_tests_correct.bat`: you act as the rig. Follow each step on the board, answer y/n. The local model writes the report (`reports/*.html`).
4. `firmware/vaulttest_fw/flash_bug.bat`, then `3_run_tests_bug.bat`: same tests on the seeded-bug build. The joystick tests should FAIL.

How the Raspberry Pi takes over the tester's job in FYP 2: [`docs/rig_explained.md`](docs/rig_explained.md).

## Latest results (07/12/2026): first end-to-end test on the real board ✅

Requirement → local AI writes the test (offline) → test run on the real MCBSTM32F400 → PASS/FAIL report written by the local AI. The same 4 AI-generated tests were run on two firmware builds.

| Test (AI-generated) | Requirement | Correct build | Seeded-bug build (LEFT/RIGHT swapped) |
|---|---|---|---|
| TC-REQ-LED-01 | Blinker runs after reset (LD1 500 ms on/off, LCD `LED : RUNNING`) | ✅ PASS | ✅ PASS |
| TC-REQ-BTN-01 | USER button stops and restarts the blinker | ✅ PASS | ✅ PASS |
| TC-REQ-JOY-01 | Joystick LEFT shows `JOY : LEFT` while the blinker keeps running | ✅ PASS | ❌ FAIL (saw RIGHT) |
| TC-REQ-JOY-02 | Joystick RIGHT shows `JOY : RIGHT` | ✅ PASS | ❌ FAIL (saw LEFT) |
| **Total** | | **4/4** | **2/4: the bug was caught by exactly the two tests that cover it** |

Model: qwen2.5-coder:3b on the laptop through Ollama, no internet. Executor in FYP 1: the tester follows the AI's steps by hand; in FYP 2 the Raspberry Pi rig does it ([`docs/rig_explained.md`](docs/rig_explained.md)).

| Correct build | Bug build |
|---|---|
| ![Correct build](docs/evidence/2026-12-07_test_run_correct_build.gif) | ![Bug build](docs/evidence/2026-12-07_test_run_bug_build.gif) |

- Correct build videos: [part 1](docs/evidence/2026-12-07_test_run_correct_build_part1.mp4), [part 2](docs/evidence/2026-12-07_test_run_correct_build_part2.mp4); report [`20261207_041418_correct.md`](reports/20261207_041418_correct.md)
- Bug build videos: [part 1](docs/evidence/2026-12-07_test_run_bug_build_part1.mp4), [part 2](docs/evidence/2026-12-07_test_run_bug_build_part2.mp4), [part 3](docs/evidence/2026-12-07_test_run_bug_build_part3.mp4); report [`20261207_044507_bug.md`](reports/20261207_044507_bug.md)
- Terminal output: [`2026-12-07_test_run_terminal_all_pass.png`](docs/evidence/2026-12-07_test_run_terminal_all_pass.png)
- Generated test cases: [`tests/generated/`](tests/generated)
- Firmware build log (0 errors, Verify OK): [`2026-12-07_vaulttest_fw_build_log.htm`](docs/evidence/2026-12-07_vaulttest_fw_build_log.htm)

**Finding on the AI triage step.** The 3B model's summary of the bug run miscounted (it wrote 3 passed, 1 failed) and blamed "a delay in joystick detection" instead of swapped directions. Test generation was reliable, but diagnosis needs more than the test results. FYP 2 response: pass counts in from code (done), give the triage agent the firmware source through RAG, and compare larger models (7B locally, bigger on the UTM HPC). Full write-up: [`docs/findings/F01`](docs/findings/F01_triage_summary_wrong.md).

## Earlier results (07/12/2026): board bring-up

**Board programmed through the ULINK2 (Keil MCBSTM32F400 running Blinky)**

![Board demo](docs/evidence/2026-12-07_board_blinky_demo.gif)

Full video: [2026-12-07_board_blinky_demo.mp4](docs/evidence/2026-12-07_board_blinky_demo.mp4) · Keil output: [Verify OK](docs/evidence/2026-12-07_keil_flash_verify_ok.jpg)

**Local AI writes a hardware test from a requirement, fully offline (airplane mode on)**

![Offline test generation](docs/evidence/2026-12-07_offline_test_generation.png)

## Progress

See **[PROGRESS.md](PROGRESS.md)** for the live checklist and **[Milestones](../../milestones)** / **[Issues](../../issues)** for tasks.

| Phase | When | Status |
|---|---|---|
| 0. Title, proposal, PRD, diagrams | FYP 1 | ✅ Done |
| 1. Literature review (Chapter 2) | FYP 1 | 🟡 Draft done, awaiting supervisor |
| 2. Toolchain and board bring-up | FYP 1 | 🟡 Board flashed, local LLM running |
| 3. System and rig design (Chapter 3) | FYP 1 | 🟡 Draft done, wiring diagram pending |
| 4. First end-to-end test (blinker + joystick) | FYP 1 | ✅ Correct build 4/4 PASS; bug build 2/4, bug caught |
| 5. FYP 1 report and presentation | FYP 1 | ⏳ Not started |
| 6. Full rig and all five agents | FYP 2 | — |
| 7. Seeded-bug experiments | FYP 2 | — |
| 8. Final report and demo | FYP 2 | — |
