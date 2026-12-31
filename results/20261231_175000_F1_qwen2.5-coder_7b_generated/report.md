# VaultTest run 20261231_175000_F1_qwen2.5-coder_7b_generated

- Build: **F1** (Pedestrian button read from the wrong pin)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: generated
- Result: **1 of 7 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) |
| TC-TL-02 | REQ-TL-02 | FAIL | delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-04 | REQ-TL-04 | FAIL | delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0); ask_tester: FAIL (measured no) |
| TC-TL-05 | REQ-TL-05 | FAIL | duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; state_after_reset: FAIL (measured {'car_red': False, 'ped_green': False, 'car_green': True, 'ped_red': True, 'request': False}) expected on but off: ['car_red', 'ped_green']; expected off but on: ['car_green', 'ped_red'] |
| TC-TL-08 | REQ-TL-08 | FAIL | pin_check: FAIL (measured [{'signal': 'ped_button', 'status': 'MISMATCH', 'code': 'GPIOG pin 14', 'pin_map': 'GPIOG pin 15', 'file': 'pinmap.h', 'line': 21}]) white box |

## Diagnosis (failure triage agent)

- Category: hardware_related
- Location: pinmap.h line 21
- Code: `#define PED_BUTTON_PIN  GPIO_PIN_14`
- Explanation: The firmware expects the pedestrian button to be connected to GPIOG pin 14, but the board pin map specifies GPIOG pin 15.
- Suggested fix: Change the definition of PED_BUTTON_PIN in pinmap.h to GPIO_PIN_15.

## Scoring against the seeded fault

```
{
  "fault": "F1",
  "name": "Pedestrian button read from the wrong pin",
  "detected": true,
  "false_alarm": null,
  "localised": true,
  "category_correct": true,
  "diagnosed": true,
  "truth_line": 21
}
```
