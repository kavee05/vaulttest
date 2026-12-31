"""Test generator agent: writes black box tests from the traffic light requirements."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from . import dsl, llm

ROOT = Path(__file__).resolve().parents[3]
REQ_DIR = ROOT / "requirements" / "traffic_light"

SYSTEM = f"""You are the test generator agent of VaultTest, a hardware-in-the-loop testing
system for embedded firmware. You write ONE black box test case for ONE product requirement
of a pedestrian crossing traffic light running on a real board.

Rules:
- Take every expected value and tolerance ONLY from the requirement text.
- Do not guess how the firmware is written. You cannot see the code.
- Start the steps with reset_board. A human tester or a camera performs the steps.
- Reply with JSON only.

{dsl.SPEC_FOR_MODEL}"""


def load_requirements(kind: str = "black box") -> list[dict]:
    reqs = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(REQ_DIR.glob("REQ-TL-*.yaml"))]
    return [r for r in reqs if r.get("type") == kind]


def generate(req: dict, model: str, retries: int = 1) -> dict:
    user = "REQUIREMENT\n" + yaml.safe_dump(req, sort_keys=False) + "\nWrite the test case JSON now."
    total = 0.0
    attempts = []
    for attempt in range(retries + 1):
        try:
            tc, secs = llm.chat_json(model, SYSTEM, user)
        except Exception as e:  # malformed JSON or connection error
            tc, secs = {}, 0.0
            errs = [f"model error: {e}"]
        else:
            errs = dsl.validate(tc)
        total += secs
        attempts.append({"attempt": attempt + 1, "seconds": round(secs, 1), "errors": errs})
        if not errs:
            break
        user += "\n\nYour previous answer had these problems: " + "; ".join(errs) + ". Fix them and reply with JSON only."
    tc = dict(tc) if isinstance(tc, dict) else {}
    tc["id"] = "TC-" + req["id"][4:]
    tc["requirement"] = req["id"]
    tc["_meta"] = {"model": model, "seconds": round(total, 1), "valid": not errs,
                   "first_attempt_valid": not attempts[0]["errors"], "attempts": attempts}
    return tc


def generate_all(model: str, out_dir: Path) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    tests = []
    for req in load_requirements():
        tc = generate(req, model)
        (out_dir / f"{tc['id']}.json").write_text(json.dumps(tc, indent=2), encoding="utf-8")
        print(f"  {tc['id']}: {'valid' if tc['_meta']['valid'] else 'INVALID'} in {tc['_meta']['seconds']} s")
        tests.append(tc)
    return tests
