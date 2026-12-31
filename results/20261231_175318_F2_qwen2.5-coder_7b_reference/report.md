# VaultTest run 20261231_175318_F2_qwen2.5-coder_7b_reference

- Build: **F2** (Car red and car amber pins swapped)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **4 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | FAIL | delay: FAIL (measured 5.002) request on at 11.11 s, car_amber on at 16.11 s |
| TC-TL-03 | REQ-TL-03 | FAIL | duration: FAIL (measured 13.021) first car_amber phase from 16.11 s to 29.13 s; order: FAIL (measured {'car_green': 11.105, 'car_amber': 16.107, 'car_red': 13.105}) observed order: car_green, car_red, car_amber |
| TC-TL-04 | REQ-TL-04 | FAIL | delay: FAIL (measured 4.002) car_red on at 13.11 s, ped_green on at 17.11 s; never_together: PASS (measured 0.0); never_together: FAIL (measured 11.02) ped_green and car_amber both on for 11.02 s from 17.11 s |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.02) first ped_green phase from 17.11 s to 28.13 s; ask_tester: PASS (measured yes) |
| TC-TL-06 | REQ-TL-06 | PASS | delay: PASS (measured 1.018) ped_red on at 28.11 s, car_green on at 29.13 s |
| TC-TL-07 | REQ-TL-07 | PASS | stays_off_while: PASS (measured 0.0) |
| TC-TL-08 | REQ-TL-08 | FAIL | pin_check: FAIL (measured [{'signal': 'car_red', 'status': 'MISMATCH', 'code': 'GPIOH pin 6', 'pin_map': 'GPIOH pin 3', 'file': 'pinmap.h', 'line': 13}, {'signal': 'car_amber', 'status': 'MISMATCH', 'code': 'GPIOH pin 3', 'pin_map': 'GPIOH pin 6', 'file': 'pinmap.h', 'line': 14}]) white box |

## Scoring against the seeded fault

```
{
  "fault": "F2",
  "name": "Car red and car amber pins swapped",
  "detected": true,
  "false_alarm": null
}
```
