"""Test case format for the traffic light case study and its validator.

A generated test is accepted only if it passes validate(). The checks use a
small fixed vocabulary so that the verdict can be computed by code.
"""
from __future__ import annotations

SIGNALS = ["car_red", "car_amber", "car_green", "ped_red", "ped_green", "request"]
ACTIONS = ["reset_board", "wait_s", "press", "wait_until", "observe"]
CHECK_TYPES = {
    "state_after_reset": {"on": list, "off": list},
    "delay": {"from_signal": str, "to_signal": str, "expect_s": (int, float), "tol_s": (int, float)},
    "duration": {"signal": str, "expect_s": (int, float), "tol_s": (int, float)},
    "order": {"signals": list},
    "never_together": {"signals": list},
    "stays_off_while": {"signal": str, "while_signal": str},
    "ask_tester": {"question": str, "expect": str},
}

SPEC_FOR_MODEL = """Test case JSON shape:
{
  "id": "TC-TL-<nn>",
  "requirement": "REQ-TL-<nn>",
  "purpose": "<one sentence>",
  "steps": [ {"action": "reset_board"},
             {"action": "wait_s", "value": <number>},
             {"action": "press", "input": "ped_button"},
             {"action": "wait_until", "signal": "<signal>", "state": "on" or "off", "timeout_s": <number>},
             {"action": "observe", "what": "<what the tester looks at>"} ],
  "checks": [ one or more of:
     {"type": "state_after_reset", "on": [<signals>], "off": [<signals>]},
     {"type": "delay", "from_signal": "<signal turning on first>", "to_signal": "<signal turning on later>", "expect_s": <number>, "tol_s": <number>},
     {"type": "duration", "signal": "<signal>", "expect_s": <number>, "tol_s": <number>},
     {"type": "order", "signals": [<signals in the order they turn on>]},
     {"type": "never_together", "signals": [<two signals>]},
     {"type": "stays_off_while", "signal": "<signal>", "while_signal": "<signal>"},
     {"type": "ask_tester", "question": "<yes/no question about the LCD>", "expect": "yes" or "no"} ]
}
Signals: car_red, car_amber, car_green, ped_red, ped_green, request (the request lamp).
Input: ped_button. Use ask_tester only for what is shown on the LCD."""


def validate(tc: dict) -> list[str]:
    errs: list[str] = []
    for k in ("id", "requirement", "steps", "checks"):
        if k not in tc:
            errs.append(f"missing field {k}")
    if errs:
        return errs
    for s in tc["steps"]:
        if s.get("action") not in ACTIONS:
            errs.append(f"unknown action {s.get('action')!r}")
        if s.get("action") == "wait_until" and s.get("signal") not in SIGNALS:
            errs.append(f"unknown signal {s.get('signal')!r} in step")
    if not tc["checks"]:
        errs.append("no checks")
    for c in tc["checks"]:
        t = c.get("type")
        if t not in CHECK_TYPES:
            errs.append(f"unknown check type {t!r}")
            continue
        for field, typ in CHECK_TYPES[t].items():
            if field not in c or not isinstance(c[field], typ):
                errs.append(f"{t}: field {field} missing or wrong type")
        for field in ("signal", "from_signal", "to_signal", "while_signal"):
            if field in c and c[field] not in SIGNALS:
                errs.append(f"{t}: unknown signal {c[field]!r}")
        for field in ("signals", "on", "off"):
            for sname in c.get(field, []) if isinstance(c.get(field), list) else []:
                if sname not in SIGNALS:
                    errs.append(f"{t}: unknown signal {sname!r}")
    return errs
