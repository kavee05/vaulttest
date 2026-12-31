# VaultTest run 20261231_175642_F4_qwen2.5-coder_7b_reference

- Build: **F4** (Pedestrian green during car amber)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **4 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.0) request on at 9.07 s, car_amber on at 11.07 s |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 2.133) first car_amber phase from 11.07 s to 13.20 s; order: PASS (measured {'car_green': 9.067, 'car_amber': 11.067, 'car_red': 13.2}) |
| TC-TL-04 | REQ-TL-04 | FAIL | delay: FAIL (measured 1.867) car_red on at 13.20 s, ped_green on at 15.07 s; never_together: FAIL (measured 3.0) ped_green and car_green both on for 3.00 s from 8.10 s; never_together: FAIL (measured 2.133) ped_green and car_amber both on for 2.13 s from 11.07 s |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.033) first ped_green phase from 15.07 s to 26.10 s; ask_tester: PASS (measured yes) |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: FAIL (measured 17.7) ped_red on at 9.37 s, car_green on at 27.07 s |
| TC-TL-07 | REQ-TL-07 | FAIL | stays_off_while: FAIL (measured 5.0) request was on for 5.00 s while ped_green was on (from 9.07 s) |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Scoring against the seeded fault

```
{
  "fault": "F4",
  "name": "Pedestrian green during car amber",
  "detected": true,
  "false_alarm": null
}
```
