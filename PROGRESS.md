# Progress tracker

Tick a box when a task is done and commit. Latest update at the top of the log.

## Phase 0 · Title, proposal and design documents ✅
- [x] FYP title approved by supervisor
- [x] FYP 1 proposal form submitted
- [x] PRD (Keil version) — `docs/VaultTest_PRD.pdf`
- [x] System architecture diagram — `docs/diagrams/architecture.png`
- [x] Run Test flow diagram — `docs/diagrams/run_test_flow.png`
- [x] Supervision logbook: meetings 1 to 3 (15/10, 23/10, 04/11/2026)
- [x] Board and debugger received (MCBSTM32F400 + ULINK2)

## Phase 1 · Literature review → Chapter 2
- [x] Collect 25 to 40 papers (2021 to 2026) into a reference manager
- [x] Firmware and embedded testing, hardware-in-the-loop
- [x] Requirements-based testing, black box / white box / grey box
- [x] LLMs for test generation (single agent vs multi-agent)
- [x] RAG for code, local LLMs, sovereign AI
- [x] LLM-based failure diagnosis / fault localisation
- [x] Comparison table of existing tools and the research gap
- [x] Chapter 2 drafted (29 sources, matrix in `docs/literature/matrix.md`)
- [ ] Chapter 2 draft sent to supervisor

## Phase 2 · Toolchain and board bring-up
- [x] Install Keil MDK and ULINK2 driver on Windows
- [x] Flash the Blinky example to the MCBSTM32F400
- [ ] Read joystick, LCD and UART sections of the board manual; write the pin map
- [ ] Build and flash from the command line (UV4 -b / -f) so it can be automated
- [ ] Serial output from the board seen on the laptop (USB-RS232)
- [x] Run Qwen2.5-Coder locally on the AMD laptop (llama.cpp Vulkan or Ollama)
- [ ] Ask supervisor about access to a UTM lab GPU PC

## Phase 3 · System and rig design → Chapter 3
- [x] Architecture and flow diagrams
- [ ] Rig wiring diagram (Pi 5 ↔ board pins, voltage levels checked)
- [x] Requirement and test case formats (YAML)
- [x] Agent design: inputs, outputs and prompts for each agent
- [x] Evaluation plan: seeded faults, metrics, baselines
- [x] Chapter 3 drafted
- [ ] Chapter 3 draft sent to supervisor

## Phase 4 · First end-to-end test (proof of concept)
- [x] Firmware with blinker + joystick running together (`firmware/vaulttest_fw`), built and flashed
- [x] Manual executor: tester follows the AI's steps, local AI writes the report (`src/vaulttest/run_manual.py`)
- [x] Run all 4 tests on the correct build and record video (4/4 PASS)
- [ ] Pi script presses joystick LEFT and reads the LCD (FYP 2)
- [x] AI-generated tests pass on the real board
- [x] LLM generates the same test from the requirement
- [x] Seeded-bug build ready (LEFT/RIGHT swapped, `flash_bug.bat`)
- [x] Run the tests on the bug build: REQ-JOY-01/02 FAIL, others PASS (2/4)
- [x] Demo video recorded

## Phase 5 · FYP 1 submission
- [ ] Chapter 1 Introduction (schedule: `docs/fyp1_schedule.md`)
- [ ] FYP 1 report compiled (Chapters 1 to 3 + PoC results)
- [ ] Presentation slides
- [ ] Logbook up to date

## FYP 2 (next semester)
- [ ] Camera, relay and ADC added to the rig
- [ ] Repair and triage agents
- [ ] LangGraph orchestration and audit log
- [ ] Dashboard and traceability report
- [ ] Seeded-bug experiments and baseline comparison
- [ ] Final report and demonstration
- [ ] Infineon PSoC board adapter (FYP 2, ask supervisor for the board)

---

## Log
- **07/12/2026 04:45** — Same 4 tests on the seeded-bug build: 2/4, joystick LEFT/RIGHT tests FAIL as expected. Local AI summary miscounted and guessed the wrong cause, so counts are now passed in from code; triage quality noted as an FYP 2 item (RAG over firmware source, larger models).
- **07/12/2026 04:14** — First end-to-end run: 4 AI-generated tests (LED, USER button, joystick LEFT, joystick RIGHT) run on the board, 4/4 PASS. Report written by the local model offline. Videos, report and generated tests committed.
- **07/12/2026 (night)** — VaultTest firmware written (blinker + joystick as two RTOS threads, optional seeded bug), built 0 errors and flashed via ULINK2 (Verify OK). Requirements updated to match. Manual executor and local AI report added. Rig explanation in `docs/rig_explained.md`.
- **07/12/2026** — Keil MDK 5.43a installed; Blinky (DFP 2.17.1, MDK-Middleware 7.17.0) built and flashed via ULINK2 (Verify OK). Ollama + qwen2.5-coder:3b generated a valid TC for REQ-JOY-01 in 36.7 s with airplane mode on. Evidence in `docs/evidence/`.
- **24/11/2026** — Chapter 3 first draft written (framework, requirements, design, evaluation plan, schedule).
- **24/11/2026** — Literature collected and verified; Chapter 2 first draft written.
- **24/11/2026** — Repository created. Design documents uploaded. Implementation not started.
