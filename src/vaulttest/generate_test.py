"""VaultTest test generator (FYP 1 proof of concept).

Reads one requirement (YAML), asks a LOCAL language model served by Ollama to
write a hardware test case for it, checks the result against the board adapter,
and saves it as YAML in tests/generated/.

Sovereignty: the script refuses any model host that is not on this machine,
so the requirement and board details never leave the laptop.

Usage:
    python src/vaulttest/generate_test.py requirements/REQ-JOY-01.yaml
    python src/vaulttest/generate_test.py requirements/REQ-JOY-01.yaml --model qwen2.5-coder:7b
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
import yaml

ROOT = Path(__file__).resolve().parents[2]
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}

SYSTEM_PROMPT = """You are the test generator agent of VaultTest, a hardware-in-the-loop
firmware testing system. You write ONE test case for ONE product requirement.

Rules:
- The expected result comes ONLY from the requirement text, never from guessing what the code does.
- Use only the actions, inputs and observations listed for the board.
- Start every test with reset_board.
- Reply with JSON only, no explanation, in exactly this shape:
{
  "id": "TC-<same suffix as the requirement id>",
  "requirement": "<requirement id>",
  "purpose": "<one sentence>",
  "steps": [ {"action": "reset_board"},
             {"action": "press", "input": "<input>", "hold_ms": <int>},
             {"action": "release", "input": "<input>"},
             {"action": "wait_ms", "value": <int>} ],
  "checks": [ {"source": "<observation>", "equals": "<text>", "within_ms": <int>},
              {"source": "<observation>", "contains": "<text>"} ]
}"""


def check_local(host: str) -> None:
    name = urlparse(host).hostname
    if name not in LOCAL_HOSTS:
        sys.exit(f"Refusing model host '{host}': VaultTest only uses a model running on this machine.")


def build_prompt(req: dict, board: dict) -> str:
    return (
        "BOARD\n" + yaml.safe_dump({k: board[k] for k in ("name", "inputs", "observations", "actions")}, sort_keys=False)
        + "\nREQUIREMENT\n" + yaml.safe_dump(req, sort_keys=False)
        + "\nWrite the test case JSON now."
    )


def validate(tc: dict, req: dict, board: dict) -> list[str]:
    errors = []
    if tc.get("requirement") != req["id"]:
        errors.append(f"requirement must be {req['id']}")
    steps = tc.get("steps") or []
    if not steps or steps[0].get("action") != "reset_board":
        errors.append("first step must be reset_board")
    for s in steps:
        if s.get("action") not in board["actions"]:
            errors.append(f"unknown action {s.get('action')!r}")
        if s.get("action") in ("press", "release") and s.get("input") not in board["inputs"]:
            errors.append(f"unknown input {s.get('input')!r}")
    checks = tc.get("checks") or []
    if not checks:
        errors.append("at least one check is needed")
    for c in checks:
        if c.get("source") not in board["observations"]:
            errors.append(f"unknown observation {c.get('source')!r}")
        if "equals" not in c and "contains" not in c:
            errors.append("each check needs equals or contains")
    return errors


def ask_model(host: str, model: str, prompt: str, feedback: str | None = None) -> dict:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}]
    if feedback:
        messages.append({"role": "user", "content": "Your last answer had these problems, fix them:\n" + feedback})
    r = requests.post(f"{host}/api/chat", json={
        "model": model, "messages": messages, "format": "json", "stream": False,
        "options": {"temperature": 0.1},
    }, timeout=600)
    r.raise_for_status()
    return json.loads(r.json()["message"]["content"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("requirement")
    ap.add_argument("--board", default=str(ROOT / "boards" / "mcbstm32f400.yaml"))
    ap.add_argument("--model", default="qwen2.5-coder:3b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--retries", type=int, default=2)
    a = ap.parse_args()

    check_local(a.host)
    req = yaml.safe_load(Path(a.requirement).read_text())
    board = yaml.safe_load(Path(a.board).read_text())
    prompt = build_prompt(req, board)

    t0, feedback, tc, errors = time.time(), None, {}, ["not run"]
    for attempt in range(1, a.retries + 2):
        tc = ask_model(a.host, a.model, prompt, feedback)
        errors = validate(tc, req, board)
        print(f"attempt {attempt}: {'valid' if not errors else '; '.join(errors)}")
        if not errors:
            break
        feedback = "\n".join(errors)

    out_dir = ROOT / "tests" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{tc.get('id', 'TC-unknown')}.yaml"
    tc["_meta"] = {"model": a.model, "host": a.host, "seconds": round(time.time() - t0, 1),
                   "valid": not errors, "errors": errors}
    out.write_text(yaml.safe_dump(tc, sort_keys=False))
    print(f"saved {out.relative_to(ROOT)} in {tc['_meta']['seconds']} s")
    print(out.read_text())


if __name__ == "__main__":
    main()
