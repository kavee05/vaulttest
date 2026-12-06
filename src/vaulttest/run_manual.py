"""VaultTest manual executor (FYP 1).

Runs the AI-generated test cases on the real board with a person as the
"rig": the script reads each test step out in plain words, the tester does it
on the board and answers what they saw. At the end the LOCAL model (Ollama)
writes a short report, including a likely cause for any failed test, and the
script saves the report as Markdown, HTML and JSON in reports/.

In FYP 2 the Raspberry Pi rig replaces the person: it presses the inputs and
reads the LCD/LED with a camera, using the same test files.

Usage:
    python src/vaulttest/run_manual.py --build correct
    python src/vaulttest/run_manual.py --build bug
"""
from __future__ import annotations

import argparse
import html
import json
import sys
import time
import webbrowser
from datetime import datetime
from pathlib import Path

import requests
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_test import check_local  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]

INPUT_WORDS = {
    "joystick_left": "the joystick LEFT",
    "joystick_right": "the joystick RIGHT",
    "joystick_up": "the joystick UP",
    "joystick_down": "the joystick DOWN",
    "joystick_select": "the joystick straight down (SELECT)",
    "button_user": "the USER button",
}

REPORT_PROMPT = """You are the triage agent of VaultTest. Below are the results of
hardware tests run on a Keil MCBSTM32F400 board. Each test came from a written
requirement. Write a short test report in plain English for an engineer:
1. One line overall result, using the "counts" field exactly as given.
2. For each FAILED test: what was expected, what the tester saw, and the most
   likely cause in the firmware, in 2-3 sentences. Do not invent details that
   are not in the results.
3. One line recommendation.
No markdown tables. Keep it under 200 words."""


def step_text(s: dict) -> str:
    a = s.get("action")
    if a == "reset_board":
        return "Press the black RESET button on the board."
    if a == "press":
        hold = s.get("hold_ms")
        extra = f" and hold it for about {hold} ms" if hold else ""
        return f"Push {INPUT_WORDS.get(s.get('input'), s.get('input'))}{extra}."
    if a == "release":
        return f"Let go of {INPUT_WORDS.get(s.get('input'), s.get('input'))}."
    if a == "wait_ms":
        v = int(s.get("value", 0))
        return f"Wait about {max(v / 1000, 0.5):g} s."
    return f"{a} {s}"


def check_text(c: dict) -> str:
    want = c.get("equals", c.get("contains"))
    src = c.get("source")
    if src == "lcd_text":
        q = f'Does the LCD show "{want}"?'
    elif src == "led_state":
        q = f"Is LED LD1 {want}?"
    else:
        q = f"Does {src} show \"{want}\"?"
    if c.get("within_ms"):
        q += f" (straight away, within {c['within_ms']} ms)"
    return q


def ask_yn(prompt: str) -> bool:
    while True:
        a = input(f"   {prompt} [y/n]: ").strip().lower()
        if a in ("y", "yes"):
            return True
        if a in ("n", "no"):
            return False


def run_test(tc: dict, req: dict | None) -> dict:
    print("\n" + "=" * 70)
    print(f"{tc['id']}  (requirement {tc['requirement']})")
    if req:
        print(f"Requirement: {req.get('description', req.get('title'))}")
    print(f"Purpose: {tc.get('purpose', '')}")
    print("-" * 70)
    t0 = time.time()
    steps, checks = tc.get("steps", []), tc.get("checks", [])
    # A person cannot read the LCD after letting go, so checks are asked while
    # the input is still held. If there is one check per press (e.g. press
    # USER twice), each check is asked right after its own press.
    presses = [i for i, s in enumerate(steps) if s.get("action") == "press"]
    plan: dict[int, list] = {}
    if len(presses) > 1 and len(presses) == len(checks):
        for i, c in zip(presses, checks):
            plan.setdefault(i, []).append(c)
    elif presses:
        plan[presses[0]] = list(checks)
    else:
        plan[len(steps) - 1] = list(checks)
    results = []
    for i, s in enumerate(steps):
        input(f"  Step {i + 1}: {step_text(s)}  (Enter when done)")
        for c in plan.get(i, []):
            ok = ask_yn(("While still holding: " if s.get("action") == "press" else "") + check_text(c))
            seen = "" if ok else input("   What did you see instead? ").strip()
            results.append({"check": check_text(c), "pass": ok, "seen": seen})
    verdict = "PASS" if results and all(r["pass"] for r in results) else "FAIL"
    print(f"  ==> {verdict}")
    return {"test": tc["id"], "requirement": tc["requirement"],
            "requirement_text": (req or {}).get("description", ""),
            "verdict": verdict, "checks": results, "seconds": round(time.time() - t0, 1)}


def ai_summary(host: str, model: str, run: dict) -> str:
    # Counts are computed here, not by the model: on 07/12/2026 the 3B model
    # miscounted (said 3 passed when 2 had passed), so the facts go in fixed.
    res = run["results"]
    run = dict(run, counts={"passed": sum(r["verdict"] == "PASS" for r in res),
                            "failed": sum(r["verdict"] == "FAIL" for r in res),
                            "total": len(res)})
    try:
        r = requests.post(f"{host}/api/chat", json={
            "model": model, "stream": False, "options": {"temperature": 0.2},
            "messages": [{"role": "system", "content": REPORT_PROMPT},
                         {"role": "user", "content": json.dumps(run, indent=2)}],
        }, timeout=600)
        r.raise_for_status()
        return r.json()["message"]["content"].strip()
    except Exception as e:  # report still saved without the AI part
        return f"(AI summary not available: {e})"


def write_reports(run: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{run['started'].replace(':', '').replace('-', '').replace(' ', '_')}_{run['build']}"
    (out_dir / f"{stem}.json").write_text(json.dumps(run, indent=2))

    passed = sum(r["verdict"] == "PASS" for r in run["results"])
    lines = [f"# VaultTest report: {run['build']} firmware", "",
             f"- Date: {run['started']}", f"- Board: {run['board']}",
             f"- Firmware build: {run['build']}", f"- Model (local): {run['model']} at {run['host']}",
             f"- Executor: {run['executor']}", f"- Result: **{passed}/{len(run['results'])} passed**", "",
             "| Test | Requirement | Verdict |", "|---|---|---|"]
    for r in run["results"]:
        lines.append(f"| {r['test']} | {r['requirement']} | {r['verdict']} |")
    lines += ["", "## Details", ""]
    for r in run["results"]:
        lines.append(f"### {r['test']}: {r['verdict']}")
        lines.append(f"Requirement: {r['requirement_text']}")
        for c in r["checks"]:
            mark = "[PASS]" if c["pass"] else "[FAIL]"
            lines.append(f"- {mark} {c['check']}" + (f" Seen: {c['seen']}" if c["seen"] else ""))
        lines.append("")
    lines += ["## AI summary (generated locally, offline)", "", run["ai_summary"], ""]
    md = "\n".join(lines)
    (out_dir / f"{stem}.md").write_text(md, encoding="utf-8")

    rows = "".join(
        f"<tr><td>{r['test']}</td><td>{r['requirement']}</td>"
        f"<td class='{r['verdict'].lower()}'>{r['verdict']}</td></tr>" for r in run["results"])
    details = ""
    for r in run["results"]:
        items = "".join(
            f"<li>{'[PASS]' if c['pass'] else '[FAIL]'} {html.escape(c['check'])}"
            + (f" <i>Seen: {html.escape(c['seen'])}</i>" if c["seen"] else "") + "</li>"
            for c in r["checks"])
        details += (f"<h3>{r['test']}: <span class='{r['verdict'].lower()}'>{r['verdict']}</span></h3>"
                    f"<p>{html.escape(r['requirement_text'])}</p><ul>{items}</ul>")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>VaultTest report</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:860px;margin:32px auto;padding:0 16px;color:#1d2433}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #d5dae3;padding:8px;text-align:left}}
th{{background:#eef1f6}}.pass{{color:#11793b;font-weight:700}}.fail{{color:#b3261e;font-weight:700}}
pre{{white-space:pre-wrap;background:#f5f7fa;padding:14px;border-radius:6px}}.meta td{{border:none;padding:2px 8px}}</style></head>
<body><h1>VaultTest report: {run['build']} firmware</h1>
<table class="meta"><tr><td>Date</td><td>{run['started']}</td></tr><tr><td>Board</td><td>{run['board']}</td></tr>
<tr><td>Local model</td><td>{run['model']} ({run['host']})</td></tr><tr><td>Executor</td><td>{run['executor']}</td></tr>
<tr><td>Result</td><td><b>{passed}/{len(run['results'])} passed</b></td></tr></table>
<h2>Results</h2><table><tr><th>Test</th><th>Requirement</th><th>Verdict</th></tr>{rows}</table>
<h2>Details</h2>{details}<h2>AI summary (generated locally, offline)</h2><pre>{html.escape(run['ai_summary'])}</pre>
</body></html>"""
    out = out_dir / f"{stem}.html"
    out.write_text(page, encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="correct", help="label for the firmware on the board, e.g. correct or bug")
    ap.add_argument("--tests", nargs="*", default=None, help="test files (default: tests/generated/*.yaml)")
    ap.add_argument("--model", default="qwen2.5-coder:3b")
    ap.add_argument("--host", default="http://localhost:11434")
    a = ap.parse_args()
    check_local(a.host)

    files = [Path(p) for p in a.tests] if a.tests else sorted((ROOT / "tests" / "generated").glob("TC-*.yaml"))
    if not files:
        sys.exit("No test files found. Run generate_test.py first.")
    reqs = {}
    for p in (ROOT / "requirements").glob("*.yaml"):
        r = yaml.safe_load(p.read_text())
        reqs[r["id"]] = r
    board = yaml.safe_load((ROOT / "boards" / "mcbstm32f400.yaml").read_text())["name"]

    print(f"VaultTest manual run  |  board: {board}  |  firmware build: {a.build}")
    print(f"{len(files)} test(s). You are the rig: do each step on the board, then answer what you see.")
    run = {"started": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "build": a.build, "board": board,
           "model": a.model, "host": a.host,
           "executor": "Human tester following the AI-generated steps (FYP 1). Raspberry Pi rig in FYP 2.",
           "results": []}
    for f in files:
        tc = yaml.safe_load(f.read_text())
        run["results"].append(run_test(tc, reqs.get(tc.get("requirement"))))

    print("\nAsking the local model to write the summary (offline)...")
    run["ai_summary"] = ai_summary(a.host, a.model, {k: run[k] for k in ("build", "board", "results")})
    print("\n" + run["ai_summary"])
    out = write_reports(run, ROOT / "reports")
    print(f"\nReport saved: {out}")
    try:
        webbrowser.open(out.as_uri())
    except Exception:
        pass


if __name__ == "__main__":
    main()
