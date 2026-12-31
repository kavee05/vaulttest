# VaultTest run 20261231_175839_F6_qwen2.5-coder_7b_generated

- Build: **F6** (Button accepted during the crossing)
- Model: qwen2.5-coder:7b (local, Ollama on localhost)
- Tests: generated
- Result: **5 of 7 passed**

| Test | Requirement | Verdict | Details |
| --- | --- | --- | --- |
| TC-TL-01 | REQ-TL-01 | FAIL | state_after_reset: FAIL (measured {'car_green': False, 'ped_red': True, 'car_red': False, 'car_amber': False, 'ped_green': False, 'request': False}) expected on but off: ['car_green']; expected off but on: [] |
| TC-TL-02 | REQ-TL-02 | PASS | delay: PASS (measured 2.0) request on at 9.57 s, car_amber on at 11.57 s |
| TC-TL-03 | REQ-TL-03 | PASS | duration: PASS (measured 3.0) first car_amber phase from 11.57 s to 14.57 s |
| TC-TL-04 | REQ-TL-04 | PASS | delay: PASS (measured 1.0) car_red on at 14.57 s, ped_green on at 15.57 s; never_together: PASS (measured 0.0); never_together: PASS (measured 0.0); ask_tester: PASS (measured yes) |
| TC-TL-05 | REQ-TL-05 | PASS | duration: PASS (measured 11.0) first ped_green phase from 15.57 s to 26.57 s |
| TC-TL-06 | REQ-TL-06 | FAIL | delay: FAIL (measured 11.267) ped_red on at 16.30 s, car_green on at 27.57 s; state_after_reset: FAIL (measured {'car_red': False, 'ped_green': False, 'car_green': False, 'ped_red': True, 'request': False}) expected on but off: ['car_red', 'ped_green']; expected off but on: ['ped_red'] |
| TC-TL-08 | REQ-TL-08 | PASS | pin_check: PASS (measured []) white box |

## Diagnosis (failure triage agent)

- Category: firmware_logic
- Location: traffic_light.c line 116
- Code: `osDelay(T_AMBER_MS);`
- Explanation: The amber phase duration is set to 3.0 seconds, but the code uses a delay of 3000 milliseconds (3.0 seconds), which matches the requirement.
- Suggested fix: No fix needed. The delay is correct.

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
