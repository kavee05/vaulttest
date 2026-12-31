# VaultTest run 20261231_175608_F4_qwen2.5-coder_3b_generated

- Build: **F4** (Pedestrian green during car amber)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **1 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 2.133) first car_amber phase from 11.07 s to 13.20 s; order: PASS (measured {'car_green': 9.067, 'car_amber': 11.067, 'car_red': 13.2}) |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': True, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: ['car_green']; duration: FAIL (measured 11.033) first ped_green phase from 15.07 s to 26.10 s; never_together: FAIL (measured 3.0) car_green and ped_green both on for 3.00 s from 8.10 s; never_together: FAIL (measured 2.133) car_amber and ped_green both on for 2.13 s from 11.07 s |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': True, 'request': False}) expected on but off: ['ped_green']; expected off but on: ['car_green']; duration: PASS (measured 11.033) first ped_green phase from 15.07 s to 26.10 s |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': True, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: ['car_green']; delay: FAIL (measured 17.7) ped_red on at 9.37 s, car_green on at 27.07 s; order: FAIL (measured {'ped_red': 9.367, 'car_green': 27.067, 'request': 9.067}) observed order: request, ped_red, car_green |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); order: FAIL (measured {'car_green': 9.067, 'ped_red': 9.367, 'car_red': 13.2, 'car_amber': 11.067, 'ped_green': 15.067, 'request': 9.067}) observed order: car_green, car_green, request, ped_red, car_amber, car_red, ped_green |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 115
- Code: `state = S1_CAR_AMBER;`
- Explanation: The car amber phase duration is set to 3000 ms (3 seconds), but the measured duration is 2133 ms (2.133 seconds). This suggests that the delay in the code is incorrect.
- Suggested fix: Change the delay in the code to 3000 ms.

## Scoring against the seeded fault

```
{
  "fault": "F4",
  "name": "Pedestrian green during car amber",
  "detected": true,
  "false_alarm": null,
  "localised": true,
  "category_correct": true,
  "diagnosed": true,
  "truth_line": 116
}
```
