# VaultTest run 20261231_175817_F5_qwen2.5-coder_7b_reference

- Build: **F5** (Countdown skips one number)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **7 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.0) request on at 9.47 s, car_amber on at 11.47 s |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.0) first car_amber phase from 11.47 s to 14.47 s; order: PASS (measured {'car_green': 9.467, 'car_amber': 11.467, 'car_red': 14.467}) |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 1.0) car_red on at 14.47 s, ped_green on at 15.47 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | duration: FAIL (measured 10.0) first ped_green phase from 15.47 s to 25.47 s; ask_tester: FAIL (measured no) |
| TC-TL-06 | REQ-TL-06 | PASS | delay: PASS (measured 1.0) ped_red on at 25.47 s, car_green on at 26.47 s |
| TC-TL-07 | REQ-TL-07 | PASS | stays_off_while: PASS (measured 0.0) |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Scoring against the seeded fault

```
{
  "fault": "F5",
  "name": "Countdown skips one number",
  "detected": true,
  "false_alarm": null
}
```
