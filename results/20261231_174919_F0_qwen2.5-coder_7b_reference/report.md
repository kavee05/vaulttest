# VaultTest run 20261231_174919_F0_qwen2.5-coder_7b_reference

- Build: **F0** (Correct build)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: reference
- Result: **8 of 8 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}); ask_tester: PASS (measured yes) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.001) request on at 10.42 s, car_amber on at 12.42 s |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.002) first car_amber phase from 12.42 s to 15.43 s; order: PASS (measured {'car_green': 10.422, 'car_amber': 12.423, 'car_red': 15.425}) |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 0.983) car_red on at 15.43 s, ped_green on at 16.41 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.022) first ped_green phase from 16.41 s to 27.43 s; ask_tester: PASS (measured yes) |
| TC-TL-06 | REQ-TL-06 | PASS | delay: PASS (measured 1.002) ped_red on at 27.43 s, car_green on at 28.43 s |
| TC-TL-07 | REQ-TL-07 | PASS | stays_off_while: PASS (measured 0.017) |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Scoring against the seeded fault

```
{
  "fault": "F0",
  "name": "Correct build",
  "detected": null,
  "false_alarm": false
}
```
