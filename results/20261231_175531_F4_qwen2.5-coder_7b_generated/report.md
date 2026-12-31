# VaultTest run 20261231_175531_F4_qwen2.5-coder_7b_generated

- Build: **F4** (Pedestrian green during car amber)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: generated
- Result: **4 of 7 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.0) request on at 9.07 s, car_amber on at 11.07 s |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 2.133) first car_amber phase from 11.07 s to 13.20 s |
| TC-TL-04 | REQ-TL-04 | FAIL | delay: FAIL (measured 1.867) car_red on at 13.20 s, ped_green on at 15.07 s; never_together: FAIL (measured 3.0) ped_green and car_green both on for 3.00 s from 8.10 s; never_together: FAIL (measured 2.133) ped_green and car_amber both on for 2.13 s from 11.07 s; ask_tester: PASS (measured yes) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.033) first ped_green phase from 15.07 s to 26.10 s |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: FAIL (measured 17.7) ped_red on at 9.37 s, car_green on at 27.07 s; state_after_reset: FAIL (measured {'car_red': False, 'ped_green': False, 'car_green': True, 'ped_red': True, 'request': False}) expected on but off: ['car_red', 'ped_green']; expected off but on: ['car_green', 'ped_red'] |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: timing
- Location: traffic_light.c line 117
- Code: `osDelay(T_AMBER_MS);`
- Explanation: The amber phase duration is set to 3.0 seconds, but the measured duration is 2.133 seconds. This discrepancy is due to an incorrect delay value.
- Suggested fix: Change T_AMBER_MS to 2133 to match the measured duration.

## Scoring against the seeded fault

```
{
  "fault": "F4",
  "name": "Pedestrian green during car amber",
  "detected": true,
  "false_alarm": null,
  "localised": true,
  "category_correct": false,
  "diagnosed": false,
  "truth_line": 116
}
```
