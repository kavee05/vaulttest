# VaultTest run 20261231_175224_F2_qwen2.5-coder_3b_generated

- Build: **F2** (Car red and car amber pins swapped)
- Model: qwen2.5-coder:3b (local, Ollama on localhost)
- Tests: generated
- Result: **0 of 6 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 13.021) first car_amber phase from 16.11 s to 29.13 s; order: FAIL (measured {'car_green': 11.105, 'car_amber': 16.107, 'car_red': 13.105}) observed order: car_green, car_red, car_amber |
| TC-TL-04 | REQ-TL-04 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'car_green': True, 'car_amber': False, 'ped_green': False}) expected on but off: ['car_red']; expected off but on: ['car_green']; duration: FAIL (measured 11.02) first ped_green phase from 17.11 s to 28.13 s; never_together: PASS (measured 0.0); never_together: FAIL (measured 11.02) car_amber and ped_green both on for 11.02 s from 17.11 s |
| TC-TL-05 | REQ-TL-05 | FAIL | state_after_reset: FAIL (measured {'ped_green': False, 'car_red': False, 'car_amber': False, 'car_green': True, 'request': False}) expected on but off: ['ped_green']; expected off but on: ['car_green']; duration: PASS (measured 11.02) first ped_green phase from 17.11 s to 28.13 s |
| TC-TL-06 | REQ-TL-06 | FAIL | state_after_reset: FAIL (measured {'car_red': False, 'ped_red': True, 'request': False, 'car_green': True, 'ped_green': False}) expected on but off: ['car_red', 'request']; expected off but on: ['car_green']; delay: PASS (measured 1.018) ped_red on at 28.11 s, car_green on at 29.13 s; order: FAIL (measured {'ped_red': 11.105, 'car_green': 29.128, 'request': 11.105}) observed order: ped_red, request, car_green |
| TC-TL-07 | REQ-TL-07 | FAIL | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); order: FAIL (measured {'car_green': 11.105, 'ped_red': 28.11, 'car_red': 13.105, 'car_amber': 16.107, 'ped_green': 17.107, 'request': 11.105}) observed order: car_green, car_green, request, car_red, car_amber, ped_green, ped_red |
| TC-TL-08 | REQ-TL-08 | FAIL | pin_check: FAIL (measured [{'signal': 'car_red', 'status': 'MISMATCH', 'code': 'GPIOH pin 6', 'pin_map': 'GPIOH pin 3', 'file': 'pinmap.h', 'line': 13}, {'signal': 'car_amber', 'status': 'MISMATCH', 'code': 'GPIOH pin 3', 'pin_map': 'GPIOH pin 6', 'file': 'pinmap.h', 'line': 14}]) white box |

## Diagnosis (failure triage agent)

- Category: hardware_related
- Location: pinmap.h line 13
- Code: `PIN_CAR_RED     { GPIOH, GPIO_PIN_6 }`
- Explanation: The code uses GPIOH pin 6 for car_red, but the board pin map shows GPIOH pin 3.
- Suggested fix: Change the code to use GPIOH pin 3 for car_red.

## Scoring against the seeded fault

```
{
  "fault": "F2",
  "name": "Car red and car amber pins swapped",
  "detected": true,
  "false_alarm": null,
  "localised": true,
  "category_correct": true,
  "diagnosed": true,
  "truth_line": 13
}
```
