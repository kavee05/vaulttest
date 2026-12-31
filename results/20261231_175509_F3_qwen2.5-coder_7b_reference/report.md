# VaultTest run 20261231_175509_F3_qwen2.5-coder_7b_reference

- Build: **F3** (Amber phase 1 s instead of 3 s)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **6 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | FAIL | delay: FAIL (measured 2.134) request on at 9.83 s, car_amber on at 11.97 s |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 0.9) first car_amber phase from 11.97 s to 12.87 s; order: PASS (measured {'car_green': 9.833, 'car_amber': 11.967, 'car_red': 12.867}) |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 1.0) car_red on at 12.87 s, ped_green on at 13.87 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.0) first ped_green phase from 13.87 s to 24.87 s; ask_tester: PASS (measured yes) |
| TC-TL-06 | REQ-TL-06 | PASS | delay: PASS (measured 0.966) ped_red on at 24.87 s, car_green on at 25.83 s |
| TC-TL-07 | REQ-TL-07 | PASS | stays_off_while: PASS (measured 0.0) |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Scoring against the seeded fault

```
{
  "fault": "F3",
  "name": "Amber phase 1 s instead of 3 s",
  "detected": true,
  "false_alarm": null
}
```
