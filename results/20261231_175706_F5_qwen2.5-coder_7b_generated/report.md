# VaultTest run 20261231_175706_F5_qwen2.5-coder_7b_generated

- Build: **F5** (Countdown skips one number)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: generated
- Result: **5 of 7 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.0) request on at 9.47 s, car_amber on at 11.47 s |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.0) first car_amber phase from 11.47 s to 14.47 s |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 1.0) car_red on at 14.47 s, ped_green on at 15.47 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0); ask_tester: PASS (measured yes) |
| TC-TL-05 | REQ-TL-05 | FAIL | duration: FAIL (measured 10.0) first ped_green phase from 15.47 s to 25.47 s |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: PASS (measured 1.0) ped_red on at 25.47 s, car_green on at 26.47 s; state_after_reset: FAIL (measured {'car_red': False, 'ped_green': False, 'car_green': True, 'ped_red': True, 'request': False}) expected on but off: ['car_red', 'ped_green']; expected off but on: ['car_green', 'ped_red'] |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: timing
- Location: traffic_light.c line 113
- Code: `osDelay(T_REQUEST_MS);`
- Explanation: The delay for the pedestrian request to be accepted is set to 2000 milliseconds (2 seconds), but the requirement specifies a delay of 1.0 second (plus or minus 0.1 second). This discrepancy causes the pedestrian signal to turn green too late.
- Suggested fix: Change the value of T_REQUEST_MS to 1000U to match the requirement.

## Scoring against the seeded fault

```
{
  "fault": "F5",
  "name": "Countdown skips one number",
  "detected": true,
  "false_alarm": null,
  "localised": false,
  "category_correct": false,
  "diagnosed": false,
  "truth_line": 129
}
```
