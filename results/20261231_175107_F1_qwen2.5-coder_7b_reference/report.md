# VaultTest run 20261231_175107_F1_qwen2.5-coder_7b_reference

- Build: **F1** (Pedestrian button read from the wrong pin)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **2 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | FAIL | delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; order: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-04 | REQ-TL-04 | FAIL | delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | FAIL | duration: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start; ask_tester: FAIL (measured no) |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: FAIL (measured None) the request lamp never lit, so the crossing cycle did not start |
| TC-TL-07 | REQ-TL-07 | PASS | stays_off_while: PASS (measured 0.0) |
| TC-TL-08 | REQ-TL-08 | FAIL | pin_check: FAIL (measured [{'signal': 'ped_button', 'status': 'MISMATCH', 'code': 'GPIOG pin 14', 'pin_map': 'GPIOG pin 15', 'file': 'pinmap.h', 'line': 21}]) white box |

## Scoring against the seeded fault

```
{
  "fault": "F1",
  "name": "Pedestrian button read from the wrong pin",
  "detected": true,
  "false_alarm": null
}
```
