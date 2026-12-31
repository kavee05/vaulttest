"""Run report (Markdown and HTML) and the data files the dashboard reads."""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path


def _md(rec: dict) -> str:
    L = [f"# VaultTest run {rec['run_id']}", "",
         f"- Build: **{rec['build']}** ({rec['build_name']})",
         f"- Model: {rec['model']} (local, Ollama on localhost)",
         f"- Tests: {rec['tests_source']}",
         f"- Result: **{rec['passed']} of {rec['total']} passed**", "",
         "| Test | Requirement | Verdict | Details |", "| --- | --- | --- | --- |"]
    for r in rec["results"]:
        det = "; ".join(f"{c['check']['type']}: {c['result']} (measured {c['measured']}) {c['note']}".strip()
                        for c in r["checks"])
        L.append(f"| {r['test']} | {r['requirement']} | {r['verdict']} | {det} |")
    d = rec.get("diagnosis")
    if d:
        L += ["", "## Diagnosis (failure triage agent)", "",
              f"- Category: {d.get('category')}", f"- Location: {d.get('file')} line {d.get('line')}",
              f"- Code: `{d.get('code')}`", f"- Explanation: {d.get('explanation')}",
              f"- Suggested fix: {d.get('suggested_fix')}"]
    s = rec.get("score", {})
    L += ["", "## Scoring against the seeded fault", "", "```", json.dumps(s, indent=2), "```"]
    return "\n".join(L) + "\n"


def write(rec: dict, out: Path) -> None:
    md = _md(rec)
    (out / "report.md").write_text(md, encoding="utf-8")
    body = html.escape(md)
    (out / "report.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>VaultTest report</title>"
        "<style>body{font:14px/1.5 system-ui;margin:2rem auto;max-width:960px;white-space:pre-wrap}</style>"
        f"<body>{body}</body>", encoding="utf-8")


def update_index(results_dir: Path, dash_dir: Path) -> None:
    data = dash_dir / "data"
    (data / "runs").mkdir(parents=True, exist_ok=True)
    rows = []
    for f in sorted(results_dir.glob("*/results.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        rid = rec["run_id"]
        shutil.copy(f, data / "runs" / f"{rid}.json")
        snap = f.parent / "led_positions.jpg"
        if snap.exists():
            shutil.copy(snap, data / "runs" / f"{rid}_leds.jpg")
        d = rec.get("diagnosis") or {}
        rows.append({"run_id": rid, "date": rec["date"], "build": rec["build"], "build_name": rec["build_name"],
                     "model": rec["model"], "tests_source": rec["tests_source"],
                     "passed": rec["passed"], "total": rec["total"], "score": rec.get("score", {}),
                     "diagnosis_category": d.get("category"), "diagnosis_line": d.get("line")})
    gen = []
    for s in sorted((results_dir.parent / "tests" / "generated" / "tl").glob("*/summary.json")):
        gen.append(json.loads(s.read_text(encoding="utf-8")))
    (data / "index.json").write_text(json.dumps({"runs": rows, "generation": gen}, indent=2), encoding="utf-8")
