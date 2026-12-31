# VaultTest run 20261231_175402_F3_qwen2.5-coder_7b_generated

- Build: **F3** (Amber phase 1 s instead of 3 s)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: generated
- Result: **4 of 7 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) |
| TC-TL-02 | REQ-TL-02 | FAIL | delay: FAIL (measured 2.134) request on at 9.83 s, car_amber on at 11.97 s |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 0.9) first car_amber phase from 11.97 s to 12.87 s |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 1.0) car_red on at 12.87 s, ped_green on at 13.87 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0); ask_tester: PASS (measured yes) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.0) first ped_green phase from 13.87 s to 24.87 s |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: PASS (measured 0.966) ped_red on at 24.87 s, car_green on at 25.83 s; state_after_reset: FAIL (measured {'car_red': False, 'ped_green': False, 'car_green': True, 'ped_red': True, 'request': False}) expected on but off: ['car_red', 'ped_green']; expected off but on: ['car_green', 'ped_red'] |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: timing
- Location: traffic_light.c line 113
- Code: `osDelay(T_REQUEST_MS);`
- Explanation: The delay for the request phase is set to 2000 milliseconds (2 seconds), but the measured delay is 2134 milliseconds. This discrepancy indicates that the delay constant is incorrect.
- Suggested fix: Change the value of T_REQUEST_MS from 2000U to 2134U.

## Scoring against the seeded fault

```
{
  "fault": "F3",
  "name": "Amber phase 1 s instead of 3 s",
  "detected": true,
  "false_alarm": null,
  "localised": false,
  "category_correct": true,
  "diagnosed": false,
  "truth_line": 13
}
```
