"""Failure triage agent: white box diagnosis of failed black box tests.

The agent receives the failed tests with their measured values, the
requirements, the code as compiled for this build (with line numbers), the
board pin map, and the results of the code-based pin check. It returns one
diagnosis for the run. Facts are computed by code; the model explains and
locates.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from . import llm, whitebox

ROOT = Path(__file__).resolve().parents[3]
CATEGORIES = ["firmware_logic", "hardware_related", "timing", "faulty_test"]

SYSTEM = """You are the failure triage agent of VaultTest, a hardware-in-the-loop testing system for
embedded firmware. Black box tests have run on a real traffic light board. You perform the
white box analysis: read the firmware code and the board pin map, and find the ONE most
likely cause of the failures.

Categories:
- firmware_logic: wrong state order, a missing condition or wrong control flow in the code
- hardware_related: the code uses a pin, port or peripheral that does not match the board pin map
- timing: a delay or duration constant in the code is wrong
- faulty_test: the code and pin map meet the requirement, so the test itself must be wrong

Rules:
- Use the measured values. They are facts, computed by the test executor.
- The PIN CHECK lines are facts computed by code. Trust them.
- Point to the exact line number in the numbered code where the fault is.
- Several failed tests often share one cause. Look for the single change that explains all of them.
- Reply with JSON only:
{"category": "<one of the four>", "file": "<pinmap.h or traffic_light.c>", "line": <int>,
 "code": "<the faulty line, copied>", "explanation": "<two or three sentences>",
 "evidence": ["<measured fact>", "..."], "suggested_fix": "<one sentence; the engineer applies it>"}"""


def _summary(results: list[dict]) -> str:
    lines = []
    for r in results:
        lines.append(f"{r['test']} ({r['requirement']}): {r['verdict']}")
        for c in r["checks"]:
            ck = {k: v for k, v in c["check"].items()}
            lines.append(f"   check {ck} -> {c['result']}, measured={c['measured']} {c['note']}")
    return "\n".join(lines)


def diagnose(results: list[dict], fault: int, model: str) -> dict:
    failed = [r for r in results if r["verdict"] == "FAIL"]
    export = whitebox.export_build(fault)
    pins = whitebox.pin_check(export)
    reqs = [yaml.safe_load(p.read_text(encoding="utf-8"))
            for p in sorted((ROOT / "requirements" / "traffic_light").glob("REQ-TL-*.yaml"))]
    pinmap = (ROOT / "boards" / "mcbstm32f400_traffic_light_pinmap.yaml").read_text(encoding="utf-8")
    pin_lines = [f"PIN CHECK {p['signal']}: {p['status']} (code {p.get('code')}, pin map {p.get('pin_map')}, "
                 f"{p.get('file')} line {p.get('line')})" for p in pins]
    user = ("REQUIREMENTS\n" + "\n".join(f"{r['id']}: {r['description'].strip()}" for r in reqs)
            + "\n\nTEST RESULTS ON THE BOARD\n" + _summary(results)
            + "\n\nBOARD PIN MAP\n" + pinmap
            + "\n" + "\n".join(pin_lines)
            + "\n\nFIRMWARE CODE AS COMPILED\n" + whitebox.as_text(export)
            + f"\n\n{len(failed)} test(s) failed. Give your diagnosis as JSON.")
    try:
        d, secs = llm.chat_json(model, SYSTEM, user)
    except Exception as e:
        d, secs = {"error": str(e)}, 0.0
    d["_meta"] = {"model": model, "seconds": round(secs, 1), "failed_tests": [r["test"] for r in failed]}
    d["pin_check"] = pins
    return d
