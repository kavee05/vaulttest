# Project Progress

VaultTest: A Sovereign Multi-Agent LLM System for Hardware-in-the-Loop Test Generation and Failure Triage of Embedded Firmware

Kaveetiran A/L Sitambaram (A24AI0038) · Supervisor: Assoc. Prof. Dr. Noor Azurati binti Ahmad@Salleh

Last updated: 18/12/2026 (FYP 1, Week 10)

## Summary

| Phase | Description | Period | Status |
|---|---|---|---|
| 0 | Title, proposal and design documents | Weeks 1–4 | Completed |
| 1 | Literature review (Chapter 2) | Weeks 5–6 | Draft submitted, pending supervisor review |
| 2 | Toolchain and board bring-up | Week 8 | Completed |
| 3 | Methodology and system design (Chapters 3 and 4) | Weeks 6–11 | Chapter 3 revised to template; Chapter 4 in progress |
| 4 | Proof of concept on the board | Weeks 8–9 | Completed |
| 4b | Traffic light case study: firmware, fault builds, black box and white box AI testing, dashboard | Weeks 10–13 | Planned |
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
| Supervisor review and revision | Completed 18/12/2026 | Revised: Section 2.2 now eight challenges in testing embedded software (including data sovereignty), new Section 2.3 on black box, functional and white box testing including hardware-related faults, Research Gap section with challenge tables, preprints replaced, APA style |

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
| Supervisor review and revision | Completed 18/12/2026 | Chapter 3 rewritten in the UTM template structure (methodology choice, phases, technology, requirement analysis); traffic light case study, seeded faults and accuracy targets of at least 90% |
| Chapter 4: Requirement Analysis and Design | In progress, Week 10–11 | Architecture, agents, test flow, traffic light firmware design, dashboard design |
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

## Phase 4b: Traffic Light Case Study (FYP 1)

Agreed with the supervisor on 18/12/2026: VaultTest is demonstrated on a traffic light controller with a pedestrian crossing, tested with black box functional tests (colour sequence and timing) and white box analysis of the code, including hardware-related faults such as a wrong pin number.

| Task | Status |
| --- | --- |
| Set up Keil MDK, ULINK2 driver and Ollama on the new laptop (HP OMEN 15, RTX 5060) | Planned |
| Traffic light firmware: car and pedestrian signals on LEDs and LCD, USER button, LCD countdown | Planned |
| Fault builds: wrong button pin, swapped LEDs, short amber, unsafe green, countdown skip, button during crossing | Planned |
| Requirements REQ-TL-01 to REQ-TL-08 as YAML | Planned |
| Black box test generation and guided execution with video timing | Planned |
| White box analysis of code and pin map by the local model | Planned |
| Localhost dashboard (Streamlit) | Planned |
| Model comparison: Qwen2.5-Coder 3B and 7B on the laptop, larger model on the UTM HPC | Planned |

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
| Dashboard extended (static page, localhost and Vercel) | Approve or reject fixes, traceability report |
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
| 5 | 07/12/2026 | Chapter 2 and 3 review; proof-of-concept results (online, Webex) | Restructure Chapter 2 (challenges, sovereignty, research gap, APA); VaultTest introduced from the research gap and Chapter 3; detection and diagnosis targets of at least 90%; pedestrian crossing pilot scenario; FYP 1 scope LED, button, LCD, joystick with dashboard; FYP 2 full Keil board, Infineon dropped |

## Log

| Date | Activity |
|---|---|
| 31/12/2026 | FYP 1 report rebuilt with the real results (Section 4.4.2); Report Review and No Plagiarism forms filled except signature and IC. |
| 31/12/2026 | 21 analysis runs on the laptop (7 builds x 7B tests, 3B tests, baseline). Baseline: 8/8 on F0, all 6 faults detected. 7B tests: 6/6 detected, 1 false alarm from a wrong generated test. Triage 7B: 3/6 lines found. |
| 31/12/2026 | F0 to F6 flashed through the ULINK2 and recorded by phone. LED analyser reworked for real video: lamp-test LED finding, feature tracking for a hand-held phone, glow and saturation model, Viterbi smoothing. |
| 31/12/2026 | Keil MDK 5.43a (Community licence) and packs installed on the new laptop; Ollama with Qwen2.5-Coder 3B and 7B; tests generated (7B 6/7 valid in 46 s, 3B 5/7 in 383 s). Validator fixed to reject non-object steps. |
| 07/12/2026 | Seeded-fault run: 2 / 4 passed, both joystick tests failed as expected. AI summary miscounted and misdiagnosed (Finding F01); counts now supplied by code. |
| 07/12/2026 | Correct-build run: 4 / 4 passed. Generated test cases, report and video committed. |
| 07/12/2026 | Firmware under test written (blinker and joystick threads, seeded-fault option); built with 0 errors and flashed (verify OK). Guided executor and report added. |
| 07/12/2026 | Keil MDK 5.43a installed; Blinky built and flashed through the ULINK2. Local model generated a valid test case offline in 36.7 s. |
| 28/11/2026 | UTM FAI HPC registration endorsed by supervisor. |
| 24/11/2026 | Chapter 2 and Chapter 3 first drafts completed and sent to supervisor. Repository created. |
