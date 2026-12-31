"""White box view of the firmware.

export_build() produces the code exactly as it is compiled for one build:
the TL_FAULT conditionals are resolved, comments are removed and the build
name strings are hidden, so the analysis sees what the compiler sees and
nothing that names the seeded fault.

pin_check() compares every pin used in the code with the board pin map.
Both are deterministic code; their findings are given to the model as facts.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
FW_DIR = ROOT / "firmware" / "traffic_light"
FILES = ["pinmap.h", "traffic_light.c"]


def _strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def _resolve(lines: list[str], fault: int) -> list[tuple[int, str]]:
    out, stack = [], []          # stack of (this_branch_active, any_branch_taken)
    for n, line in enumerate(lines, 1):
        s = line.strip()
        m = re.match(r"#if\s+TL_FAULT\s*==\s*(\d+)", s)
        if m:
            cond = int(m.group(1)) == fault
            stack.append([cond, cond])
            continue
        m = re.match(r"#elif\s+TL_FAULT\s*==\s*(\d+)", s)
        if m and stack:
            cond = (not stack[-1][1]) and int(m.group(1)) == fault
            stack[-1] = [cond, stack[-1][1] or cond]
            continue
        if s.startswith("#else") and stack:
            stack[-1] = [not stack[-1][1], True]
            continue
        if s.startswith("#endif") and stack:
            stack.pop()
            continue
        if all(a for a, _ in stack):
            out.append((n, line))
    return out


def export_build(fault: int) -> dict[str, list[tuple[int, int, str]]]:
    """Return {file: [(line_in_export, line_in_source, text), ...]} for the build."""
    result = {}
    for f in FILES:
        src = (FW_DIR / f).read_text(encoding="utf-8")
        src = _strip_comments(src)
        src = re.sub(r'static const char \*build_name \(void\) \{.*?\n\}\n', "", src, flags=re.S)
        src = re.sub(r'GLCD_DrawString\(0U, 24U, build_name\(\)\);', "", src)
        kept = _resolve(src.split("\n"), fault)
        rows, k = [], 0
        blank = False
        for n, line in kept:
            if not line.strip():
                if blank:
                    continue
                blank = True
            else:
                blank = False
            k += 1
            rows.append((k, n, line.rstrip()))
        result[f] = rows
    return result


def as_text(export: dict) -> str:
    parts = []
    for f, rows in export.items():
        parts.append(f"=== {f} ===")
        parts += [f"{k:4d}| {t}" for k, _, t in rows]
    return "\n".join(parts)


def pin_check(export: dict, pinmap_path: Path | None = None) -> list[dict]:
    pinmap = yaml.safe_load((pinmap_path or ROOT / "boards" / "mcbstm32f400_traffic_light_pinmap.yaml").read_text())
    rows = export["pinmap.h"]
    code = {}
    for k, _, t in rows:
        m = re.match(r"\s*#define\s+PIN_(\w+)\s*\{\s*GPIO(\w)\s*,\s*GPIO_PIN_(\d+)\s*\}", t)
        if m:
            code[m.group(1).lower()] = ("GPIO" + m.group(2), int(m.group(3)), k)
    port = next((re.search(r"GPIO\w", t).group(0), k) for k, _, t in rows if "PED_BUTTON_PORT" in t and "#define" in t)
    pin = next((int(re.search(r"GPIO_PIN_(\d+)", t).group(1)), k) for k, _, t in rows if re.search(r"#define\s+PED_BUTTON_PIN\s", t))
    code["ped_button"] = (port[0], pin[0], pin[1])
    findings = []
    for sig, spec in pinmap["signals"].items():
        if sig not in code:
            findings.append({"signal": sig, "status": "not found in code"})
            continue
        p, n, line = code[sig]
        ok = (p == spec["port"] and n == spec["pin"])
        findings.append({"signal": sig, "status": "match" if ok else "MISMATCH",
                         "code": f"{p} pin {n}", "pin_map": f"{spec['port']} pin {spec['pin']}",
                         "file": "pinmap.h", "line": line})
    return findings
