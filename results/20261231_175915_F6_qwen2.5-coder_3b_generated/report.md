# VaultTest run 20261231_175915_F6_qwen2.5-coder_3b_generated

- Build: **F6** (Button accepted during the crossing)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **2 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.0) first car_amber phase from 11.57 s to 14.57 s; order: PASS (measured {'car_green': 9.567, 'car_amber': 11.567, 'car_red': 14.567}) |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': False, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: []; duration: FAIL (measured 11.0) first ped_green phase from 15.57 s to 26.57 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': False, 'request': False}) expected on but off: ['ped_green']; expected off but on: []; duration: PASS (measured 11.0) first ped_green phase from 15.57 s to 26.57 s |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': False, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: []; delay: FAIL (measured 11.267) ped_red on at 16.30 s, car_green on at 27.57 s; order: FAIL (measured {'ped_red': 9.567, 'car_green': 27.567, 'request': 9.567}) observed order: ped_red, request, car_green |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: FAIL (measured {'car_green': False, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) expected on but off: ['car_green']; expected off but on: []; order: FAIL (measured {'car_green': 9.567, 'ped_red': 16.3, 'car_red': 14.567, 'car_amber': 11.567, 'ped_green': 15.567, 'request': 9.567}) observed order: car_green, car_green, request, car_amber, car_red, ped_green, ped_red |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 113
- Code: `state = S1_CAR_AMBER;`
- Explanation: The code sets the state to S1_CAR_AMBER immediately after the car green phase, without waiting for the pedestrian button to be pressed. This causes the car to enter the amber phase before the pedestrian button is pressed, which is not allowed by the requirements.
- Suggested fix: Add a delay after the car green phase to wait for the pedestrian button to be pressed.

## Scoring against the seeded fault

```
{
  "fault": "F6",
  "name": "Button accepted during the crossing",
  "detected": true,
  "false_alarm": null,
  "localised": false,
  "category_correct": true,
  "diagnosed": false,
  "truth_line": 93
}
```
