# Project Progress

VaultTest: A Sovereign Multi-Agent LLM System for Hardware-in-the-Loop Test Generation and Failure Triage of Embedded Firmware

Kaveetiran A/L Sitambaram (A24AI0038) · Supervisor: Assoc. Prof. Dr. Noor Azurati binti Ahmad@Salleh

Last updated: 07/12/2026 (FYP 1, Week 9)

## Summary

| Phase | Description | Period | Status |
|---|---|---|---|
| 0 | Title, proposal and design documents | Weeks 1–4 | Completed |
| 1 | Literature review (Chapter 2) | Weeks 5–6 | Draft submitted, pending supervisor review |
| 2 | Toolchain and board bring-up | Week 8 | Completed |
| 3 | Methodology and system design (Chapters 3 and 4) | Weeks 6–10 | Draft submitted, pending supervisor review |
| 4 | Proof of concept on the board | Weeks 8–9 | Completed |
| 5 | FYP 1 report, poster and presentation | Weeks 10–17 | Not started |
| 6 | FYP 2 implementation and evaluation | Next semester | Planned |

## Phase 0: Title, Proposal and Design Documents

| Task | Status | Output |
|---|---|---|
| FYP title approved by supervisor | Completed | Title as above |
| Project Proposal and Supervision Consent Form | Submitted 25/10/2026 | FAI-PPSCF_02 |
| Product requirements document (Keil board version) | Completed | `docs/VaultTest_PRD.pdf` |
| System architecture and Run Test flow diagrams | Completed | `docs/diagrams/` |
| Evaluation board and debugger received | Completed | MCBSTM32F400 and ULINK2 |

## Phase 1: Literature Review (Chapter 2)

| Task | Status | Output |
|---|---|---|
| Literature search, 2021–2026 (embedded and HIL testing, requirements-based testing, LLM test generation, multi-agent systems, RAG for code, local and sovereign AI, LLM fault diagnosis) | Completed | 29 sources |
| Literature matrix and research gap | Completed | `docs/literature/matrix.md` |
| Chapter 2 first draft | Completed 24/11/2026 | Submitted to supervisor as PDF |
| Supervisor review and revision | Pending | Discussion at meeting on 07/12/2026 |

## Phase 2: Toolchain and Board Bring-Up

| Task | Status | Output |
|---|---|---|
| Keil MDK 5.43a, packs and ULINK2 setup | Completed | Setup notes in `docs/setup_fyp1_poc.md` |
| Blinky example built and flashed | Completed | Verify OK, video in `docs/evidence/` |
| Local model running offline (Ollama, Qwen2.5-Coder 3B) | Completed | Valid test case generated in airplane mode |
| Command-line build and flash (UV4) | Completed | `flash_correct.bat`, `flash_bug.bat` |
| UTM FAI HPC access | Approved 28/11/2026 | For FYP 2 model comparison |
| Board pin map from schematic (joystick, button, reset lines) | In progress | Needed for the rig wiring design |
| Serial output from the board on the laptop (RS232) | Planned | FYP 2 rig |

## Phase 3: Methodology and System Design (Chapters 3 and 4)

| Task | Status | Output |
|---|---|---|
| Development methodology, tools and evaluation plan | Completed | Chapter 3 draft |
| Requirement, board adapter and test case formats (YAML) | Completed | `requirements/`, `boards/`, `tests/generated/` |
| Agent design: inputs, outputs and prompts | Completed | Chapter 3 draft |
| Chapter 3 first draft | Completed 24/11/2026 | Submitted to supervisor as PDF |
| Supervisor review and revision | Pending | Discussion at meeting on 07/12/2026 |
| Separate Chapter 4 (system design) as required by the FYP handbook | Planned, Week 10 | From the design sections of Chapter 3 |
| Raspberry Pi rig wiring diagram and parts list | Planned, Week 10 | Chapter 4; build in FYP 2 |

## Phase 4: Proof of Concept on the Board

| Task | Status | Output |
|---|---|---|
| Firmware under test: blinker and joystick as concurrent RTOS threads | Completed | `firmware/vaulttest_fw/` |
| Seeded-fault build (joystick LEFT/RIGHT swapped) | Completed | `SEED_BUG` option, `flash_bug.bat` |
| Requirements matching the firmware behaviour | Completed | REQ-LED-01, REQ-BTN-01, REQ-JOY-01, REQ-JOY-02 |
| Test cases generated locally | Completed | All 4 valid on the first attempt |
| Guided executor and report generation | Completed | `src/vaulttest/run_manual.py` |
| Test run on the correct build | Completed | 4 / 4 passed |
| Test run on the seeded-fault build | Completed | 2 / 4 passed; both joystick tests failed as expected |
| Video evidence of both runs | Completed | `docs/evidence/` |
| Review of the AI-written summary | Completed | Finding F01: summary miscounted and misdiagnosed; counting fixed |

## Phase 5: FYP 1 Report, Poster and Presentation

Report structure follows the FAI FYP Handbook 2026/2027 and the UTM thesis template.

| Task | Target week | Status |
|---|---|---|
| Logbook entry 5 (meeting 07/12/2026) | 9 | Pending |
| Logbook assessment 3 | 10 | Pending |
| Revise Chapters 2 and 3 from supervisor feedback | 10 | Pending |
| Chapter 1: Introduction | 10 | Not started |
| Chapter 4: System design, including proof-of-concept results as preliminary findings | 10–11 | Not started |
| Chapter 5: Conclusion and plan for FYP 2 | 11 | Not started |
| Appendices: Gantt chart for FYP 1 and FYP 2 plan | 11 | Not started |
| Full report in UTM template, Turnitin check | 12 | Not started |
| Report Review and Approval Form, No Plagiarism Endorsement Form | 12 | Not started |
| Digital poster | 12 | Not started |
| Supervisor review of all documents | 13 | Not started |
| Corrections | 14 | Not started |
| Submission on e-Learning | 15 (18–24 Jan 2027) | Not started |
| FYP Symposium: poster, 3 min presentation, 10 min Q&A | 16 (25–31 Jan 2027) | Not started |
| Post-symposium corrections and final submission | 17 | Not started |

## Phase 6: FYP 2 (Next Semester)

| Task | Notes |
|---|---|
| Raspberry Pi 5 rig: GPIO inputs through optocouplers, camera with OCR, serial capture, ADC | Replaces the human tester; same test case files |
| Five agents: requirements analyser, test generator, executor, test repair, failure triage | LangGraph orchestration with audit log |
| Retrieval over firmware source and datasheets | ChromaDB, local embeddings; addresses Finding F01 |
| Streamlit dashboard on localhost | Results, traceability report, approve or reject fixes |
| Seeded-fault experiments and baseline comparison | Detection rate, diagnosis accuracy, time per test |
| Model comparison | Qwen2.5-Coder 3B and 7B on the laptop, larger models on the UTM HPC |
| Second device under test | Infineon PSoC, subject to supervisor approval |
| Final report and demonstration | |

## Supervision Meetings

| No. | Date | Topic | Outcome |
|---|---|---|---|
| 1 | 15/10/2026 | FYP title | Title direction agreed |
| 2 | 23/10/2026 | Progress and consent form | Consent form submitted 25/10/2026 |
| 3 | 04/11/2026 | System diagram, Keil board | Start with MCBSTM32F400 and ULINK2; requirements-based testing; the rig observes and never changes code |
| 4 | 28/11/2026 | Progress update via WhatsApp; HPC registration | Chapters 2 and 3 drafts sent; HPC access endorsed |
| 5 | 07/12/2026 | Chapter 2 and 3 review; proof-of-concept results (online) | Restructure Chapter 2 (challenges, sovereignty, research gap, APA); VaultTest introduced from the research gap and Chapter 3; detection and diagnosis targets of at least 90%; pedestrian crossing pilot scenario; FYP 1 scope LED, button, LCD, joystick with dashboard; FYP 2 full Keil board, Infineon dropped |

## Log

| Date | Activity |
|---|---|
| 07/12/2026 | Seeded-fault run: 2 / 4 passed, both joystick tests failed as expected. AI summary miscounted and misdiagnosed (Finding F01); counts now supplied by code. |
| 07/12/2026 | Correct-build run: 4 / 4 passed. Generated test cases, report and video committed. |
| 07/12/2026 | Firmware under test written (blinker and joystick threads, seeded-fault option); built with 0 errors and flashed (verify OK). Guided executor and report added. |
| 07/12/2026 | Keil MDK 5.43a installed; Blinky built and flashed through the ULINK2. Local model generated a valid test case offline in 36.7 s. |
| 28/11/2026 | UTM FAI HPC registration endorsed by supervisor. |
| 24/11/2026 | Chapter 2 and Chapter 3 first drafts completed and sent to supervisor. Repository created. |
