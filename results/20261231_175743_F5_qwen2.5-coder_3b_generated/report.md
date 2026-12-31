# VaultTest run 20261231_175743_F5_qwen2.5-coder_3b_generated

- Build: **F5** (Countdown skips one number)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **2 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.0) first car_amber phase from 11.47 s to 14.47 s; order: PASS (measured {'car_green': 9.467, 'car_amber': 11.467, 'car_red': 14.467}) |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': True, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: ['car_green']; duration: FAIL (measured 10.0) first ped_green phase from 15.47 s to 25.47 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': True, 'request': False}) expected on but off: ['ped_green']; expected off but on: ['car_green']; duration: FAIL (measured 10.0) first ped_green phase from 15.47 s to 25.47 s |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': True, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: ['car_green']; delay: PASS (measured 1.0) ped_red on at 25.47 s, car_green on at 26.47 s; order: FAIL (measured {'ped_red': 9.467, 'car_green': 26.467, 'request': 9.467}) observed order: ped_red, request, car_green |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); order: FAIL (measured {'car_green': 9.467, 'ped_red': 25.467, 'car_red': 14.467, 'car_amber': 11.467, 'ped_green': 15.467, 'request': 9.467}) observed order: car_green, car_green, request, car_amber, car_red, ped_green, ped_red |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 115
- Code: `state = S1_CAR_AMBER;`
- Explanation: The code sets the state to S1_CAR_AMBER after the car green phase, but the test expects the car amber phase to last 3.0 seconds. The delay in the code is T_AMBER_MS, which is 3000 milliseconds (3 seconds).
- Suggested fix: Change T_AMBER_MS to 3000U to match the expected duration of the car amber phase.

## Scoring against the seeded fault

```
{
  "fault": "F5",
  "name": "Countdown skips one number",
  "detected": true,
  "false_alarm": null,
  "localised": false,
  "category_correct": true,
  "diagnosed": false,
  "truth_line": 129
}
```
