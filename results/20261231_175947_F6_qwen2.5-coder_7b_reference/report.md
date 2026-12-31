# VaultTest run 20261231_175947_F6_qwen2.5-coder_7b_reference

- Build: **F6** (Button accepted during the crossing)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **5 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | FAIL | state_after_reset: FAIL (measured {'car_green': False, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) expected on but off: ['car_green']; expected off but on: []; ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.0) request on at 9.57 s, car_amber on at 11.57 s |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.0) first car_amber phase from 11.57 s to 14.57 s; order: PASS (measured {'car_green': 9.567, 'car_amber': 11.567, 'car_red': 14.567}) |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 1.0) car_red on at 14.57 s, ped_green on at 15.57 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.0) first ped_green phase from 15.57 s to 26.57 s; ask_tester: PASS (measured yes) |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: FAIL (measured 11.267) ped_red on at 16.30 s, car_green on at 27.57 s |
| TC-TL-07 | REQ-TL-07 | FAIL | stays_off_while: FAIL (measured 0.967) request was on for 0.97 s while ped_green was on (from 24.00 s) |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Scoring against the seeded fault

```
{
  "fault": "F6",
  "name": "Button accepted during the crossing",
  "detected": true,
  "false_alarm": null
}
```
