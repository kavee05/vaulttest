# F01 · Local AI summary was wrong on the seeded-bug run

| | |
|---|---|
| Date found | 07/12/2026, first end-to-end test |
| Run | `reports/20261207_044507_bug.md` (seeded-bug build, LEFT/RIGHT swapped) |
| Component | Triage / report summary step (`run_manual.py` → `ai_summary`) |
| Model | qwen2.5-coder:3b via Ollama, laptop, offline |
| Status | 🟡 Partly fixed (counting). Diagnosis quality is an FYP 2 work item. |

## What was right

- The AI **wrote all 4 test cases correctly** from the requirements (valid on the first attempt).
- The tests **caught the bug**: TC-REQ-JOY-01 and TC-REQ-JOY-02 FAILED, the other two PASSED (2/4).
- The PASS/FAIL verdicts and the 2/4 in the report table are **computed by the code** from the tester's answers, so they are correct.

## What was wrong (only the AI-written summary at the bottom)

| | Real | AI said |
|---|---|---|
| Count | 2 passed, 2 failed | "3 passed, 1 failed" (and then listed 2 failed tests) |
| Cause | LEFT and RIGHT are swapped in the firmware | "A delay in the joystick detection logic" |

## Why it happened

1. **Small model.** A 3-billion-parameter model is good at structured output (writing a test in a fixed format) but weak at reasoning across several results.
2. **Counting was left to the AI.** Language models are unreliable at counting. The code already knew the counts but did not pass them in.
3. **No firmware code given.** The summary step only saw the test results, not `vaulttest_fw.c`. It had nothing to diagnose from, so it guessed.
4. **It latched onto the word "200 ms".** Both requirements say "within 200 ms", so "delay" was the most likely-sounding guess, even though the timing was fine.
5. **It did not connect the two failures.** Pressing LEFT showed RIGHT and pressing RIGHT showed LEFT. A person sees "swapped" straight away; the model treated them as two separate problems.
6. **Short tester notes.** The tester typed just "right" / "left". A fuller note ("pressed LEFT, LCD showed JOY : RIGHT") gives the model more to work with.

## Fixes

- [x] Pass/fail counts are computed in code and given to the model as fixed facts (commit `3911b77`).
- [ ] Tester prompt asks for a full observation ("what did the LCD show?") instead of a free note.
- [ ] Triage agent gets the relevant firmware source through RAG (ChromaDB), so it diagnoses from the code instead of guessing. (FYP 2)
- [ ] Look at all failures together and check for patterns such as swapped values. (FYP 2)
- [ ] Compare models on the same bug run: qwen2.5-coder 3B vs 7B on the laptop, and a larger model on the UTM HPC. (FYP 2 experiment)
- [ ] Re-run the seeded-bug test after each fix and log the result here.

## Why this matters for the project

This is the reason VaultTest separates **generation** (AI), **verdict** (code, from real observations) and **triage** (AI with evidence). The verdict was never wrong because it does not depend on the AI. The diagnosis needs evidence and a stronger model, which is exactly what FYP 2's RAG and triage agent are for.

## Re-run log

| Date | Change | Model | Count correct? | Cause correct? |
|---|---|---|---|---|
| 07/12/2026 | Baseline | qwen2.5-coder:3b | ❌ | ❌ |
