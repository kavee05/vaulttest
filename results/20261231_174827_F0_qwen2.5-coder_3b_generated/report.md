# VaultTest run 20261231_174827_F0_qwen2.5-coder_3b_generated

- Build: **F0** (Correct build)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **2 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.002) first car_amber phase from 12.42 s to 15.43 s; order: PASS (measured {'car_green': 10.422, 'car_amber': 12.423, 'car_red': 15.425}) |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': True, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: ['car_green']; duration: FAIL (measured 11.022) first ped_green phase from 16.41 s to 27.43 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': True, 'request': False}) expected on but off: ['ped_green']; expected off but on: ['car_green']; duration: PASS (measured 11.022) first ped_green phase from 16.41 s to 27.43 s |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': True, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: ['car_green']; delay: PASS (measured 1.002) ped_red on at 27.43 s, car_green on at 28.43 s; order: FAIL (measured {'ped_red': 10.422, 'car_green': 28.432, 'request': 10.422}) observed order: ped_red, request, car_green |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); order: FAIL (measured {'car_green': 10.422, 'ped_red': 27.43, 'car_red': 15.425, 'car_amber': 12.423, 'ped_green': 16.408, 'request': 10.422}) observed order: car_green, car_green, request, car_amber, car_red, ped_green, ped_red |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 115
- Code: `state = S1_CAR_AMBER;`
- Explanation: The code sets the state to S1_CAR_AMBER immediately after the car green phase, without waiting for the pedestrian button to be pressed. This causes the car to enter the amber phase before the pedestrian button is pressed, which violates the requirement that the car amber phase lasts 3.0 s after the car signal turns red.
- Suggested fix: Add a delay after the car green phase to ensure the pedestrian button is pressed before the car enters the amber phase.

## Scoring against the seeded fault

```
{
  "fault": "F0",
  "name": "Correct build",
  "detected": null,
  "false_alarm": true
}
```
