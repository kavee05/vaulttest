"""Black box observer: reads the board LEDs from a video of a test run.

The firmware starts with a lamp test (board LED 0..7 light one after the
other for 300 ms). The analyser finds each LED from that sequence, then
measures every LED in every frame and turns the result into on/off intervals.
Times come from the video's own frame timestamps, so a 30 fps phone video
gives a resolution of about 33 ms.
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

WORK_WIDTH = 640


def _frames(path: Path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise FileNotFoundError(f"cannot open video {path}")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
        h, w = frame.shape[:2]
        scale = WORK_WIDTH / w
        small = cv2.resize(frame, (WORK_WIDTH, int(h * scale)), interpolation=cv2.INTER_AREA)
        yield t, small
    cap.release()


def _value(img):
    return img.max(axis=2)  # HSV value channel = brightest colour component


def find_leds(path: Path, search_s: float = 25.0, n_leds: int = 8) -> dict:
    """Locate the LEDs from the lamp test at the start of the video."""
    sample, snap, count = [], None, 0
    for t, img in _frames(path):
        if t > search_s:
            break
        if count % 6 == 0:
            sample.append(_value(img))
        if snap is None:
            snap = img.copy()
        count += 1
    if count < 20:
        raise ValueError("video too short")
    base = np.percentile(np.stack(sample), 5, axis=0).astype(np.int16)
    events = []
    cur = None
    for t, img in _frames(path):
        if t > search_s:
            break
        d = np.clip(_value(img).astype(np.int16) - base, 0, 255).astype(np.uint8)
        d = cv2.GaussianBlur(d, (7, 7), 0)
        _, peak, _, loc = cv2.minMaxLoc(d)
        on = peak > 40
        if on and cur is not None and np.hypot(loc[0] - cur["pos"][0], loc[1] - cur["pos"][1]) < 12:
            cur["end"] = t
            cur["peak"] = max(cur["peak"], peak)
            cur["pts"].append(loc)
        else:
            if cur is not None:
                events.append(cur)
            cur = {"pos": loc, "start": t, "end": t, "peak": peak, "pts": [loc]} if on else None
    if cur is not None:
        events.append(cur)
    pulses = [e for e in events if 0.15 <= e["end"] - e["start"] + 1 / 30 <= 0.7]
    for i in range(len(pulses) - n_leds + 1):
        run = pulses[i:i + n_leds]
        gaps = [run[k + 1]["start"] - run[k]["start"] for k in range(n_leds - 1)]
        if all(0.25 <= g <= 0.7 for g in gaps):
            leds = []
            for k, e in enumerate(run):
                x = int(np.median([p[0] for p in e["pts"]]))
                y = int(np.median([p[1] for p in e["pts"]]))
                leds.append({"index": k, "x": x, "y": y, "on_t": e["start"]})
            return {"leds": leds, "lamp_test_start": run[0]["start"],
                    "lamp_test_end": run[-1]["end"] + 0.1, "snapshot": snap}
    raise ValueError("lamp test not found: start recording, then press RESET on the board")


def _roi_mean(v, x, y, r):
    y0, y1 = max(0, y - r), y + r + 1
    x0, x1 = max(0, x - r), x + r + 1
    return float(v[y0:y1, x0:x1].mean())


def analyse(path: Path, led_index: dict[str, int], out_dir: Path | None = None) -> dict:
    """Return the on/off intervals of each signal, in seconds from the video start."""
    found = find_leds(path)
    leds = found["leds"]
    r = 4
    series_t, series = [], {l["index"]: [] for l in leds}
    for t, img in _frames(path):
        v = _value(img)
        series_t.append(t)
        for l in leds:
            series[l["index"]].append(_roi_mean(v, l["x"], l["y"], r))
    T = np.array(series_t)
    lt0, lt1 = found["lamp_test_start"], found["lamp_test_end"]
    result_signals = {}
    states_by_led = {}
    for l in leds:
        s = np.array(series[l["index"]])
        on_mask = (T >= l["on_t"] + 0.05) & (T <= l["on_t"] + 0.25)
        off_mask = (T < lt0 - 0.1)
        if off_mask.sum() < 3:
            off_mask = (T >= lt0) & (T <= lt1) & ~((T >= l["on_t"] - 0.05) & (T <= l["on_t"] + 0.4))
        on_level = float(np.median(s[on_mask])) if on_mask.any() else float(s.max())
        off_level = float(np.median(s[off_mask])) if off_mask.any() else float(s.min())
        hi = off_level + 0.6 * (on_level - off_level)
        lo = off_level + 0.4 * (on_level - off_level)
        state, st = False, []
        for val in s:
            if not state and val >= hi:
                state = True
            elif state and val <= lo:
                state = False
            st.append(state)
        st = np.array(st)
        # remove single-frame glitches
        for k in range(1, len(st) - 1):
            if st[k - 1] == st[k + 1] != st[k]:
                st[k] = st[k - 1]
        states_by_led[l["index"]] = st
        l["on_level"], l["off_level"] = round(on_level, 1), round(off_level, 1)
    for name, idx in led_index.items():
        st = states_by_led[idx]
        intervals, start = [], None
        for k in range(len(T)):
            if T[k] <= lt1:
                continue
            if st[k] and start is None:
                start = T[k]
            if not st[k] and start is not None:
                intervals.append([round(float(start), 3), round(float(T[k]), 3)])
                start = None
        if start is not None:
            intervals.append([round(float(start), 3), round(float(T[-1]), 3)])
        result_signals[name] = intervals
    dt = np.diff(T)
    timeline = {
        "video": Path(path).name,
        "frames": int(len(T)),
        "duration_s": round(float(T[-1]), 3),
        "fps": round(float(1 / np.median(dt)), 2) if len(dt) else None,
        "lamp_test_start": round(float(lt0), 3),
        "lamp_test_end": round(float(lt1), 3),
        "leds": [{k: v for k, v in l.items()} for l in leds],
        "signals": result_signals,
    }
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        snap = found["snapshot"]
        for l in leds:
            cv2.circle(snap, (l["x"], l["y"]), 9, (0, 255, 255), 2)
            cv2.putText(snap, str(l["index"]), (l["x"] - 6, l["y"] - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.imwrite(str(out_dir / "led_positions.jpg"), snap)
        (out_dir / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    return timeline
