"""Executor verdicts: evaluates each check of a test against the measured timeline.

No language model is involved here. A test passes only if every check passes.
"""
from __future__ import annotations

OVERLAP_TOL_S = 0.10   # a change of two lamps in the same instant may show up to 3 frames apart


def _on_edges(timeline, sig, after):
    return [a for a, b in timeline["signals"].get(sig, []) if a >= after - 1e-6]


def _intervals_after(timeline, sig, after):
    return [(a, b) for a, b in timeline["signals"].get(sig, []) if a >= after - 1e-6]


def _is_on(timeline, sig, t):
    return any(a <= t <= b for a, b in timeline["signals"].get(sig, []))


def request_time(timeline):
    edges = _on_edges(timeline, "request", timeline["lamp_test_end"])
    return edges[0] if edges else None


def check(c: dict, tl: dict, answers: dict) -> dict:
    t = c["type"]
    t_req = request_time(tl)
    res = {"check": c, "result": "FAIL", "measured": None, "note": ""}

    def need_request():
        if t_req is None:
            res["note"] = "the request lamp never lit, so the crossing cycle did not start"
            return False
        return True

    if t == "state_after_reset":
        at = tl["lamp_test_end"] + 1.5
        bad_on = [s for s in c["on"] if not _is_on(tl, s, at)]
        bad_off = [s for s in c["off"] if _is_on(tl, s, at)]
        res["measured"] = {s: _is_on(tl, s, at) for s in c["on"] + c["off"]}
        ok = not bad_on and not bad_off
        res["note"] = "" if ok else f"expected on but off: {bad_on}; expected off but on: {bad_off}"
    elif t == "delay":
        if not need_request():
            return res
        start = t_req if c["from_signal"] == "request" else next(iter(_on_edges(tl, c["from_signal"], t_req)), None)
        if start is None:
            res["note"] = f"{c['from_signal']} never turned on in the cycle"
            return res
        end = next(iter(_on_edges(tl, c["to_signal"], start + 1e-3)), None)
        if end is None:
            res["note"] = f"{c['to_signal']} never turned on after {c['from_signal']}"
            return res
        m = round(end - start, 3)
        res["measured"] = m
        ok = abs(m - c["expect_s"]) <= c["tol_s"] + 1e-9
        res["note"] = f"{c['from_signal']} on at {start:.2f} s, {c['to_signal']} on at {end:.2f} s"
    elif t == "duration":
        if not need_request():
            return res
        iv = _intervals_after(tl, c["signal"], t_req)
        if c["signal"] == "request":
            iv = [(a, b) for a, b in tl["signals"]["request"] if a >= t_req - 1e-6]
        if not iv:
            res["note"] = f"{c['signal']} never turned on in the cycle"
            return res
        a, b = iv[0]
        m = round(b - a, 3)
        res["measured"] = m
        ok = abs(m - c["expect_s"]) <= c["tol_s"] + 1e-9
        res["note"] = f"first {c['signal']} phase from {a:.2f} s to {b:.2f} s"
    elif t == "order":
        if not need_request():
            return res
        times = []
        for s in c["signals"]:
            e = _on_edges(tl, s, t_req - 0.05)
            if s == c["signals"][0] and _is_on(tl, s, t_req):
                e = [t_req]
            times.append(e[0] if e else None)
        res["measured"] = dict(zip(c["signals"], times))
        ok = None not in times and all(times[i] < times[i + 1] for i in range(len(times) - 1))
        if not ok:
            seen = sorted((tt, s) for s, tt in zip(c["signals"], times) if tt is not None)
            res["note"] = "observed order: " + ", ".join(s for _, s in seen)
    elif t == "never_together":
        s1, s2 = c["signals"][:2]
        worst = 0.0
        when = None
        for a1, b1 in _intervals_after(tl, s1, tl["lamp_test_end"]):
            for a2, b2 in tl["signals"].get(s2, []):
                ov = min(b1, b2) - max(a1, a2)
                if ov > worst:
                    worst, when = ov, max(a1, a2)
        res["measured"] = round(worst, 3)
        ok = worst <= OVERLAP_TOL_S
        res["note"] = "" if ok else f"{s1} and {s2} both on for {worst:.2f} s from {when:.2f} s"
    elif t == "stays_off_while":
        s1, s2 = c["signal"], c["while_signal"]
        worst, when = 0.0, None
        for a2, b2 in _intervals_after(tl, s2, tl["lamp_test_end"]):
            for a1, b1 in tl["signals"].get(s1, []):
                ov = min(b1, b2) - max(a1, a2)
                if ov > worst:
                    worst, when = ov, max(a1, a2)
        res["measured"] = round(worst, 3)
        ok = worst <= OVERLAP_TOL_S
        res["note"] = "" if ok else f"{s1} was on for {worst:.2f} s while {s2} was on (from {when:.2f} s)"
    elif t == "ask_tester":
        ans = answers.get(c["question"])
        if ans is None:
            res["result"] = "NOT RUN"
            res["note"] = "no tester answer"
            return res
        res["measured"] = ans
        ok = str(ans).strip().lower() == c["expect"].strip().lower()
    else:
        res["note"] = f"unknown check {t}"
        return res
    res["result"] = "PASS" if ok else "FAIL"
    return res


def run_test(tc: dict, tl: dict, answers: dict) -> dict:
    results = [check(c, tl, answers) for c in tc["checks"]]
    if any(r["result"] == "FAIL" for r in results):
        verdict = "FAIL"
    elif all(r["result"] == "PASS" for r in results):
        verdict = "PASS"
    else:
        verdict = "NOT RUN"
    return {"test": tc["id"], "requirement": tc["requirement"], "verdict": verdict, "checks": results}
