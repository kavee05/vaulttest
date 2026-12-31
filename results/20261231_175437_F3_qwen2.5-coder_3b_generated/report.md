# VaultTest run 20261231_175437_F3_qwen2.5-coder_3b_generated

- Build: **F3** (Amber phase 1 s instead of 3 s)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **1 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 0.9) first car_amber phase from 11.97 s to 12.87 s; order: PASS (measured {'car_green': 9.833, 'car_amber': 11.967, 'car_red': 12.867}) |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': True, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: ['car_green']; duration: FAIL (measured 11.0) first ped_green phase from 13.87 s to 24.87 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': True, 'request': False}) expected on but off: ['ped_green']; expected off but on: ['car_green']; duration: PASS (measured 11.0) first ped_green phase from 13.87 s to 24.87 s |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': True, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: ['car_green']; delay: PASS (measured 0.966) ped_red on at 24.87 s, car_green on at 25.83 s; order: FAIL (measured {'ped_red': 9.833, 'car_green': 25.833, 'request': 9.833}) observed order: ped_red, request, car_green |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); order: FAIL (measured {'car_green': 9.833, 'ped_red': 24.867, 'car_red': 12.867, 'car_amber': 11.967, 'ped_green': 13.867, 'request': 9.833}) observed order: car_green, car_green, request, car_amber, car_red, ped_green, ped_red |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 115
- Code: `state = S1_CAR_AMBER;`
- Explanation: The car amber phase duration is set to 1000 ms (T_AMBER_MS), but the measured duration is 2.0 s (plus or minus 0.1 s). This suggests that the delay in the code is incorrect.
- Suggested fix: Change T_AMBER_MS to 3000U to match the measured duration.

## Scoring against the seeded fault

```
{
  "fault": "F3",
  "name": "Amber phase 1 s instead of 3 s",
  "detected": true,
  "false_alarm": null,
  "localised": false,
  "category_correct": false,
  "diagnosed": false,
  "truth_line": 13
}
```
