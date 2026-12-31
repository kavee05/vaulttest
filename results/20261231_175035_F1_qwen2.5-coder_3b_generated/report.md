# VaultTest run 20261231_175035_F1_qwen2.5-coder_3b_generated

- Build: **F1** (Pedestrian button read from the wrong pin)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **0 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; order: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': True, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: ['car_green']; duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': True, 'request': False}) expected on but off: ['ped_green']; expected off but on: ['car_green']; duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': True, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: ['car_green']; delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; order: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); order: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-08 | REQ-TL-08 | FAIL | pin_check: FAIL (measured [{'signal': 'ped_button', 'status': 'MISMATCH', 'code': 'GPIOG pin 14', 'pin_map': 'GPIOG pin 15', 'file': 'pinmap.h', 'line': 21}]) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 115
- Code: `state = S1_CAR_AMBER;`
- Explanation: The code sets the state to S1_CAR_AMBER immediately after the car green phase, without waiting for the request lamp to light. This causes the car amber phase to start before the request lamp has a chance to light, resulting in the failure of TC-TL-03.
- Suggested fix: Add a delay after setting the state to S1_CAR_AMBER to ensure the request lamp has a chance to light.

## Scoring against the seeded fault

```
{
  "fault": "F1",
  "name": "Pedestrian button read from the wrong pin",
  "detected": true,
  "false_alarm": null,
  "localised": false,
  "category_correct": false,
  "diagnosed": false,
  "truth_line": 21
}
```
