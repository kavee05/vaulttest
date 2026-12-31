"""VaultTest command line for the traffic light case study.

    python -m vaulttest.tl.cli flash  --build F3
    python -m vaulttest.tl.cli gen    --model qwen2.5-coder:7b
    python -m vaulttest.tl.cli run    --build F3 --video runs\\F3.mp4 --model qwen2.5-coder:7b
    python -m vaulttest.tl.cli serve

Everything runs on this machine. The only network address used is the local
Ollama server (localhost:11434).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from . import gen, oracle, triage, video, whitebox

ROOT = Path(__file__).resolve().parents[3]
FW = ROOT / "firmware" / "traffic_light"
RESULTS = ROOT / "results"
DASH = ROOT / "dashboard"
PINMAP = ROOT / "boards" / "mcbstm32f400_traffic_light_pinmap.yaml"
TRUTH = yaml.safe_load((ROOT / "eval" / "tl_faults.yaml").read_text(encoding="utf-8"))


def _uv4() -> str:
    for p in (os.path.expandvars(r"%LOCALAPPDATA%\Keil_v5\UV4\UV4.exe"), r"C:\Keil_v5\UV4\UV4.exe"):
        if os.path.exists(p):
            return p
    sys.exit("Keil uVision (UV4.exe) not found.")


def fault_no(build: str) -> int:
    return int(build.upper().lstrip("F"))


# ---------------------------------------------------------------- flash
def cmd_flash(a):
    n = fault_no(a.build)
    cfg = FW / "tl_config.h"
    text = cfg.read_text(encoding="utf-8")
    import re
    cfg.write_text(re.sub(r"#define TL_FAULT \d+", f"#define TL_FAULT {n}", text), encoding="utf-8")
    uv4 = _uv4()
    proj = str(FW / "TrafficLight.uvprojx")
    print(f"Building F{n} ...")
    subprocess.run([uv4, "-b", proj, "-t", "Debug", "-j0", "-o", str(FW / "build_log.txt")])
    log = (FW / "build_log.txt").read_text(errors="ignore")
    print("\n".join(l for l in log.splitlines() if "Error(s)" in l or "error:" in l))
    if " 0 Error(s)" not in log:
        sys.exit("Build failed, see firmware/traffic_light/build_log.txt")
    print("Flashing through the ULINK2 ...")
    subprocess.run([uv4, "-f", proj, "-t", "Debug", "-j0", "-o", str(FW / "flash_log.txt")])
    flog = (FW / "flash_log.txt").read_text(errors="ignore")
    print("\n".join(l for l in flog.splitlines() if "Verify" in l or "Error" in l or "Flash Load" in l))
    print(f"Done. The LCD should show the build name for F{n}." if n else "Done. The LCD should show BUILD CORRECT.")


# ---------------------------------------------------------------- generate
def cmd_gen(a):
    out = ROOT / "tests" / "generated" / "tl" / a.model.replace(":", "_")
    print(f"Generating black box tests with {a.model} (local) into {out}")
    tests = gen.generate_all(a.model, out)
    ok = sum(t["_meta"]["valid"] for t in tests)
    first = sum(t["_meta"]["first_attempt_valid"] for t in tests)
    secs = sum(t["_meta"]["seconds"] for t in tests)
    summary = {"model": a.model, "tests": len(tests), "valid": ok, "first_attempt_valid": first,
               "seconds_total": round(secs, 1), "date": dt.datetime.now().isoformat(timespec="seconds")}
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"{ok}/{len(tests)} valid ({first} on the first attempt), {secs:.0f} s in total")


# ---------------------------------------------------------------- run
QUESTIONS_HINT = "Answer y or n."


def _load_tests(a) -> list[dict]:
    if a.tests == "reference":
        files = sorted((ROOT / "tests" / "reference_tl").glob("TC-TL-*.json"))
    else:
        files = sorted((ROOT / "tests" / "generated" / "tl" / a.model.replace(":", "_")).glob("TC-TL-*.json"))
    tests = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    return [t for t in tests if t.get("_meta", {}).get("valid", True)]


def _ask(tests, answers_file):
    qs = []
    for t in tests:
        for c in t["checks"]:
            if c["type"] == "ask_tester" and c["question"] not in qs:
                qs.append(c["question"])
    if answers_file and Path(answers_file).exists():
        return yaml.safe_load(Path(answers_file).read_text(encoding="utf-8")) or {}
    answers = {}
    if qs:
        print("\nTester questions (" + QUESTIONS_HINT + ")")
    for q in qs:
        while True:
            r = input(f"  {q} ").strip().lower()
            if r in ("y", "yes", "n", "no"):
                answers[q] = "yes" if r.startswith("y") else "no"
                break
    return answers


def score(build: int, diag: dict | None, results: list[dict]) -> dict:
    truth = TRUTH[f"F{build}"]
    detected = any(r["verdict"] == "FAIL" for r in results)
    s = {"fault": f"F{build}", "name": truth["name"], "detected": detected if build else None,
         "false_alarm": detected if build == 0 else None}
    if build and diag and "line" in diag:
        rows = whitebox.export_build(build)[truth["file"]]
        tline = next(k for k, _, t in rows if truth["match"] in t)
        try:
            line = int(diag.get("line", -1))
        except (TypeError, ValueError):
            line = -1
        s["localised"] = (diag.get("file") == truth["file"] and abs(line - tline) <= 1) or \
                         (truth["match"] in str(diag.get("code", "")))
        s["category_correct"] = diag.get("category") == truth["category"]
        s["diagnosed"] = s["localised"] and s["category_correct"]
        s["truth_line"] = tline
    return s


def cmd_run(a):
    n = fault_no(a.build)
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    run_id = f"{stamp}_F{n}_{a.model.replace(':', '_')}_{a.tests}"
    out = RESULTS / run_id
    out.mkdir(parents=True, exist_ok=True)
    pinmap = yaml.safe_load(PINMAP.read_text(encoding="utf-8"))
    tests = _load_tests(a)
    print(f"Run {run_id}: {len(tests)} tests")
    if not a.video and not a.timeline:
        vids = sorted(glob.glob(str(ROOT / "runs" / f"F{n}.*")))
        vids = [v for v in vids if v.lower().endswith((".mp4", ".mov", ".avi", ".mkv"))]
        if vids:
            a.video = vids[0]
        else:
            sys.exit(f"No video found. Save the recording as runs\\F{n}.mp4 (or .mov).")
    if a.video:
        print("Analysing the video (black box observation) ...")
        tl = video.analyse(Path(a.video), pinmap["led_index"], out)
        if a.keep_video:
            shutil.copy(a.video, out / Path(a.video).name)
    else:
        tl = json.loads(Path(a.timeline).read_text(encoding="utf-8"))
    ans_file = Path(a.answers) if a.answers else ROOT / "runs" / f"answers_F{n}.yaml"
    answers = _ask(tests, ans_file)
    if not ans_file.exists() and answers:
        ans_file.parent.mkdir(parents=True, exist_ok=True)
        ans_file.write_text(yaml.safe_dump(answers, sort_keys=False), encoding="utf-8")
    results = [oracle.run_test(t, tl, answers) for t in tests]
    # white box requirement REQ-TL-08: computed by the pin check, no model
    pins = whitebox.pin_check(whitebox.export_build(n))
    wb_ok = all(p["status"] == "match" for p in pins)
    results.append({"test": "TC-TL-08", "requirement": "REQ-TL-08", "verdict": "PASS" if wb_ok else "FAIL",
                    "checks": [{"check": {"type": "pin_check"}, "result": "PASS" if wb_ok else "FAIL",
                                "measured": [p for p in pins if p["status"] != "match"], "note": "white box"}]})
    for r in results:
        print(f"  [{r['verdict']:7}] {r['test']}")
    diag = None
    if any(r["verdict"] == "FAIL" for r in results) and not a.no_triage:
        print(f"Triage with {a.model} (local) ...")
        diag = triage.diagnose(results, n, a.model)
        print(f"  {diag.get('category')} at {diag.get('file')} line {diag.get('line')}: {diag.get('explanation')}")
    sc = score(n, diag, results)
    ctx = None
    if n:
        f = TRUTH[f"F{n}"]["file"]
        if diag and diag.get("file") in ("pinmap.h", "traffic_light.c"):
            f = diag["file"]
        rows = whitebox.export_build(n)[f]
        marks = [sc.get("truth_line") or 0]
        try:
            marks.append(int(diag.get("line")))
        except (TypeError, ValueError, AttributeError):
            pass
        lo, hi = max(1, min(marks) - 5), max(marks) + 5
        ctx = {"file": f, "rows": [[k, t] for k, _, t in rows if lo <= k <= hi and hi - lo < 60]}
    record = {"run_id": run_id, "date": dt.datetime.now().isoformat(timespec="seconds"),
              "build": f"F{n}", "build_name": TRUTH[f"F{n}"]["name"], "model": a.model, "tests_source": a.tests,
              "offline_note": "All analysis ran on this machine; model served by Ollama on localhost.",
              "timeline": tl, "answers": answers, "results": results, "diagnosis": diag, "score": sc, "code_context": ctx,
              "passed": sum(r["verdict"] == "PASS" for r in results), "total": len(results)}
    (out / "results.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    from . import report
    report.write(record, out)
    report.update_index(RESULTS, DASH)
    print(f"{record['passed']}/{record['total']} passed. Report: {out / 'report.html'}")


def cmd_serve(a):
    from . import report
    report.update_index(RESULTS, DASH)
    import http.server
    import functools
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DASH))
    print(f"Dashboard on http://localhost:{a.port}  (Ctrl+C to stop)")
    http.server.ThreadingHTTPServer(("127.0.0.1", a.port), handler).serve_forever()


def main():
    p = argparse.ArgumentParser(prog="vaulttest")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("flash"); f.add_argument("--build", required=True); f.set_defaults(fn=cmd_flash)
    g = sub.add_parser("gen"); g.add_argument("--model", default="qwen2.5-coder:7b"); g.set_defaults(fn=cmd_gen)
    r = sub.add_parser("run")
    r.add_argument("--build", required=True)
    r.add_argument("--video")
    r.add_argument("--timeline")
    r.add_argument("--model", default="qwen2.5-coder:7b")
    r.add_argument("--tests", choices=["generated", "reference"], default="generated")
    r.add_argument("--answers")
    r.add_argument("--no-triage", action="store_true")
    r.add_argument("--keep-video", action="store_true")
    r.set_defaults(fn=cmd_run)
    s = sub.add_parser("serve"); s.add_argument("--port", type=int, default=8501); s.set_defaults(fn=cmd_serve)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
