# VaultTest run 20261231_174733_F0_qwen2.5-coder_7b_generated

- Build: **F0** (Correct build)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: generated
- Result: **6 of 7 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | PASS | state_after_reset: PASS (measured {'car_green': True, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.001) request on at 10.42 s, car_amber on at 12.42 s |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.002) first car_amber phase from 12.42 s to 15.43 s |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 0.983) car_red on at 15.43 s, ped_green on at 16.41 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0); ask_tester: PASS (measured yes) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.022) first ped_green phase from 16.41 s to 27.43 s |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: PASS (measured 1.002) ped_red on at 27.43 s, car_green on at 28.43 s; state_after_reset: FAIL (measured {'car_red': False, 'ped_green': False, 'car_green': True, 'ped_red': True, 'request': False}) expected on but off: ['car_red', 'ped_green']; expected off but on: ['car_green', 'ped_red'] |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 117
- Code: `osDelay(T_AMBER_MS);`
- Explanation: The amber phase duration is set to 3.0 seconds, but the code uses a delay of 3000 milliseconds (3.0 seconds). This matches the requirement, but the issue lies in the state transition logic.
- Suggested fix: Ensure that the state transition logic correctly handles the amber phase duration.

## Scoring against the seeded fault

```
{
  "fault": "F0",
  "name": "Correct build",
  "detected": null,
  "false_alarm": true
}
```
