"""Black box observer: reads the board LEDs from a video of a test run.

The firmware starts with a lamp test (board LED 0..7 light one after the
other for 300 ms). The analyser follows the steps below.

1. Small camera movements are removed by aligning every frame to the first
   one (phase correlation), so a slightly bumped phone still works.
2. The board LEDs are red, so each frame is turned into a "redness" map
   (red minus the larger of green and blue). Large red areas such as the
   LCD lamps are ignored; only small spots count as LEDs.
3. The lamp test is found as eight short pulses, each starting 0.25 to 0.7 s
   after the previous one, at eight different places. Their order gives the
   LED index of each place.
4. Every frame, the redness at each LED is compared with the on and off
   levels seen in the lamp test, with hysteresis, and turned into on and off
   intervals in seconds, using the video's own frame times.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import cv2
import numpy as np

MAX_WIDTH = 1280
MIN_AREA, MAX_AREA = 4, 1500
SWITCH_COST = 3.0
GLOW_ADD = 0.5
GAIN_MIN, GAIN_MAX = 0.8, 1.25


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
        if w > MAX_WIDTH:
            frame = cv2.resize(frame, (MAX_WIDTH, int(h * MAX_WIDTH / w)), interpolation=cv2.INTER_AREA)
        yield t, frame
    cap.release()


def _redness(img):
    b, g, r = cv2.split(img.astype(np.int16))
    return np.clip(r - np.maximum(g, b), 0, 255).astype(np.uint8)


def _reading(img):
    mode = os.environ.get("VT_READ", "max")
    if mode == "red":
        return cv2.GaussianBlur(_redness(img), (3, 3), 0)
    if mode == "max":
        return cv2.GaussianBlur(img.max(2), (3, 3), 0)
    if mode == "mix":
        r = _redness(img).astype(np.int16); v = img.max(2).astype(np.int16)
        return cv2.GaussianBlur(np.clip((r + v) // 2, 0, 255).astype(np.uint8), (3, 3), 0)


class _Tracker:
    """Follows the camera when the phone is held in the hand.

    Corner features (ORB) are taken from the reference frame, everywhere except
    a band around the LEDs, which change all the time. Every frame is matched
    against the reference and a similarity transform (shift, rotation, scale)
    is fitted with RANSAC, so a repeating pattern such as the row of buttons
    cannot pull the estimate one LED over. The tracker reports how the centre
    of the LED column moved.
    """

    def __init__(self, first, box, band=14):
        self.orb = cv2.ORB_create(1500)
        g = cv2.cvtColor(first, cv2.COLOR_BGR2GRAY)
        mask = np.full(g.shape, 255, np.uint8)
        x0, y0, x1, y1 = box
        mask[max(0, int(y0 - band)):int(y1 + band + 1), max(0, int(x0 - band)):int(x1 + band + 1)] = 0
        self.kp, self.des = self.orb.detectAndCompute(g, mask)
        self.bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        self.c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, 1.0])
        self.last = (0.0, 0.0)
        self.enabled = self.des is not None and len(self.kp) >= 30
        self._make_patch(first, box)

    def shift(self, img):
        if not self.enabled:
            return self.last
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        kp, des = self.orb.detectAndCompute(g, None)
        if des is None or len(kp) < 20:
            return self.last
        m = self.bf.match(self.des, des)
        if len(m) < 20:
            return self.last
        src = np.float32([self.kp[x.queryIdx].pt for x in m])
        dst = np.float32([kp[x.trainIdx].pt for x in m])
        A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0)
        if A is None or inl is None or int(inl.sum()) < 15:
            return self.last
        p = A @ self.c
        coarse = (float(p[0] - self.c[0]), float(p[1] - self.c[1]))
        self.last = self._refine(g, coarse)
        return self.last

    def _make_patch(self, first, box, margin=40):
        x0, y0, x1, y1 = box
        h, w = first.shape[:2]
        self.px0, self.py0 = max(0, int(x0 - margin)), max(0, int(y0 - margin))
        self.px1, self.py1 = min(w, int(x1 + margin)), min(h, int(y1 + margin))
        tpl = cv2.cvtColor(first[self.py0:self.py1, self.px0:self.px1], cv2.COLOR_BGR2GRAY).astype(np.float32)
        band = np.zeros(tpl.shape, bool)
        band[max(0, int(y0 - self.py0 - 12)):int(y1 - self.py0 + 13), max(0, int(x0 - self.px0 - 12)):int(x1 - self.px0 + 13)] = True
        tpl[band] = tpl[~band].mean() if (~band).any() else tpl.mean()
        self.tpl = tpl

    def _refine(self, g, coarse, search=6):
        """Pixel-accurate shift: match the board patch around the LEDs near the coarse estimate."""
        h, w = g.shape
        dx0, dy0 = int(round(coarse[0])), int(round(coarse[1]))
        sx0 = max(0, self.px0 + dx0 - search); sy0 = max(0, self.py0 + dy0 - search)
        sx1 = min(w, self.px1 + dx0 + search); sy1 = min(h, self.py1 + dy0 + search)
        win = g[sy0:sy1, sx0:sx1].astype(np.float32)
        if win.shape[0] < self.tpl.shape[0] or win.shape[1] < self.tpl.shape[1]:
            return coarse
        res = cv2.matchTemplate(win, self.tpl, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(res)
        if score < 0.4:
            return coarse
        return (float(sx0 + loc[0] - self.px0), float(sy0 + loc[1] - self.py0))


def _spots(red, thr=60):
    _, m = cv2.threshold(red, thr, 255, cv2.THRESH_BINARY)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        w, h, a = stats[i, cv2.CC_STAT_WIDTH], stats[i, cv2.CC_STAT_HEIGHT], stats[i, cv2.CC_STAT_AREA]
        if MIN_AREA <= a <= MAX_AREA and max(w, h) <= 3 * max(1, min(w, h)):
            out.append((float(cent[i][0]), float(cent[i][1])))
    return out


def find_leds(path: Path, search_s: float = 30.0, n_leds: int = 8) -> dict:
    """Locate the LEDs from the lamp test near the start of the video."""
    snap = None
    open_p, pulses = [], []      # a pulse is a red spot that stays in place over consecutive frames
    last_t = None
    for t, img in _frames(path):
        if t > search_s:
            break
        if snap is None:
            snap = img.copy()
        spots = _spots(_redness(img))
        still = []
        for x, y in spots:
            for p in open_p:
                if abs(p["x"] - x) < 7 and abs(p["y"] - y) < 7:
                    p["xs"].append(x); p["ys"].append(y); p["end"] = t
                    p["x"], p["y"] = x, y
                    still.append(p); open_p.remove(p)
                    break
            else:
                still.append({"x": x, "y": y, "xs": [x], "ys": [y], "start": t, "end": t})
        pulses.extend(open_p)    # spots that disappeared in this frame
        open_p = still
        last_t = t
    pulses.extend(open_p)
    if snap is None:
        raise ValueError("video is empty")
    pulses = [{"x": float(np.median(p["xs"])), "y": float(np.median(p["ys"])), "start": p["start"], "end": p["end"]}
              for p in pulses if 0.15 <= p["end"] - p["start"] <= 0.5]
    pulses.sort(key=lambda p: p["start"])
    best, best_score = None, None

    def score(run):
        xs = np.array([p["x"] for p in run]); ys = np.array([p["y"] for p in run])
        pts = np.stack([xs - xs.mean(), ys - ys.mean()], 1)
        sv = np.linalg.svd(pts, compute_uv=False)
        line_err = sv[1] / max(sv[0], 1e-6)          # 0 for a perfect straight line
        steps = np.hypot(np.diff(xs), np.diff(ys))
        step_err = steps.std() / max(steps.mean(), 1e-6)
        gaps = np.diff([p["start"] for p in run])
        return line_err * 2 + step_err * 0.5 + gaps.std() * 4

    def extend(run):
        nonlocal best, best_score
        if len(run) == n_leds:
            sc = score(run)
            if best_score is None or sc < best_score:
                best, best_score = list(run), sc
            return
        last = run[-1]
        for p in pulses:
            g = p["start"] - last["start"]
            if g < 0.3:
                continue
            if g > 0.55:
                break
            d = np.hypot(p["x"] - last["x"], p["y"] - last["y"])
            if 4 < d < 60 and all(np.hypot(p["x"] - q["x"], p["y"] - q["y"]) > 4 for q in run):
                run.append(p); extend(run); run.pop()

    for p0 in pulses:
        extend([p0])
    if best is None:
        raise ValueError("lamp test not found: start recording, then press RESET on the board")
    leds = [{"index": k, "x": round(p["x"], 1), "y": round(p["y"], 1), "on_t": p["start"], "off_t": p["end"]} for k, p in enumerate(best)]
    return {"leds": leds, "lamp_test_start": best[0]["start"], "lamp_test_end": best[-1]["end"] + 0.1, "snapshot": snap}


def _roi(red, x, y, r=4, mean=False):
    xi, yi = int(round(x)), int(round(y))
    patch = red[max(0, yi - r):yi + r + 1, max(0, xi - r):xi + r + 1]
    if not patch.size:
        return 0.0
    return float(patch.mean()) if mean else float(patch.max())


def analyse(path: Path, led_index: dict[str, int], out_dir: Path | None = None) -> dict:
    """Return the on/off intervals of each signal, in seconds from the video start."""
    found = find_leds(path)
    leds = found["leds"]
    lt0, lt1 = found["lamp_test_start"], found["lamp_test_end"]
    xs = [l["x"] for l in leds]; ys = [l["y"] for l in leds]
    box = (min(xs), min(ys), max(xs), max(ys))
    ref = None
    for t, img in _frames(path):
        if t >= lt0:
            ref = img; break
    tracker = _Tracker(ref, box)
    # pass 1: camera shift per frame and the redness around the LEDs
    m = 160
    cx0, cy0 = max(0, int(box[0] - m)), max(0, int(box[1] - m))
    T, D, R = [], [], []
    for t, img in _frames(path):
        dx, dy = tracker.shift(img)
        T.append(t); D.append((dx, dy))
        R.append(_reading(img)[cy0:int(box[3] + m), cx0:int(box[2] + m)].copy())
    D = np.array(D, dtype=float)
    # smooth the shift so one bad match does not move the sampling point
    if len(D) > 9:
        k = np.ones(5) / 5
        D = np.stack([np.convolve(np.pad(D[:, i], 2, mode="edge"), k, mode="valid") for i in range(2)], 1)
    Tn = np.array(T)
    # LED position in the reference frame: the brightest red pixel near the pulse,
    # in every frame of the pulse, with the camera shift taken out
    pos = []
    for l in leds:
        px, py = [], []
        for j in np.where((Tn >= l["on_t"] + 0.03) & (Tn <= l["off_t"] - 0.03))[0]:
            r = R[j]
            x0 = int(l["x"] - cx0); y0 = int(l["y"] - cy0)
            ya, xa = max(0, y0 - 10), max(0, x0 - 10)
            patch = r[ya:y0 + 11, xa:x0 + 11]
            if patch.size == 0 or patch.max() == 0:
                continue
            yy, xx = np.unravel_index(int(patch.argmax()), patch.shape)
            px.append(xa + xx + cx0 - D[j, 0]); py.append(ya + yy + cy0 - D[j, 1])
        pos.append((np.median(px) if px else l["x"] - D[0, 0], np.median(py) if py else l["y"] - D[0, 1]))
    # the eight LEDs sit in a straight, evenly spaced column: fit that and use it
    k = np.arange(len(leds)); P = np.array(pos)
    A = np.stack([np.ones_like(k), k], 1).astype(float)
    cx = np.linalg.lstsq(A, P[:, 0], rcond=None)[0]; cy = np.linalg.lstsq(A, P[:, 1], rcond=None)[0]
    for i, l in enumerate(leds):
        l["rx"], l["ry"] = float(cx[0] + cx[1] * i), float(cy[0] + cy[1] * i)
        l["x"], l["y"] = round(l["rx"], 1), round(l["ry"], 1)
    pitch = float(np.hypot(cx[1], cy[1]))
    rr = max(1, min(3, int(pitch / 4)))
    # Read a profile along the LED column: three points per LED pitch, from half
    # a pitch before the first LED to half a pitch after the last. The lamp test
    # then shows what this profile looks like for each LED on its own, so small
    # errors in where exactly each LED sits do not matter.
    n_pts = 3 * len(leds) + 1
    u = np.linspace(-0.5, len(leds) - 0.5, n_pts)
    ux, uy = cx[1] / max(pitch, 1e-6), cy[1] / max(pitch, 1e-6)          # unit vector along the column
    # The same profile is also read slightly shifted (along and across the
    # column). Each frame later uses the shift that fits best, which absorbs
    # tracking errors smaller than half an LED pitch.
    offs = [(a, b) for a in (-1 / 3, -1 / 6, 0.0, 1 / 6, 1 / 3) for b in (-0.25, 0.0, 0.25)]
    S_all = np.empty((len(offs), len(T), n_pts))
    for o, (a, b) in enumerate(offs):
        qx = cx[0] + cx[1] * u + (a * ux - b * uy) * pitch
        qy = cy[0] + cy[1] * u + (a * uy + b * ux) * pitch
        for j in range(len(T)):
            for q in range(n_pts):
                S_all[o, j, q] = _roi(R[j], qx[q] + D[j, 0] - cx0, qy[q] + D[j, 1] - cy0, r=rr, mean=True)
    o0 = offs.index((0.0, 0.0))
    Sm = S_all[o0]
    del R
    T = np.array(T)
    # Neighbouring LEDs are only about a dozen pixels apart, so the glow of one
    # lit LED reaches the sampling point of the next. The lamp test lights one
    # LED at a time, which gives the crosstalk directly: column k of M is what
    # the eight sampling points read when only LED k is on. Each frame is then
    # decoded as described below.
    n = len(leds)
    in_lt = (T >= lt0) & (T <= lt1)
    gaps = np.zeros(len(T), bool)
    for l in leds:
        gaps |= (T >= l["on_t"] - 0.02) & (T <= l["off_t"] + 0.08)
    dark = in_lt & ~gaps
    base = np.median(Sm[dark], 0) if dark.sum() >= 3 else np.percentile(Sm[in_lt], 5, 0)
    M = np.zeros((n_pts, n))
    for k, l in enumerate(leds):
        on = (T >= l["on_t"] + 0.06) & (T <= l["off_t"] - 0.04)
        M[:, k] = np.median(Sm[on], 0) - base if on.any() else 0
    pats = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(bool)     # patterns x n
    Mp = np.clip(M, 0, None)                                                    # points x n
    contrib = pats[:, None, :] * Mp[None, :, :]                                 # patterns x points x n
    summed = contrib.sum(2)
    summed = contrib.max(2) + GLOW_ADD * (summed - contrib.max(2))             # glows add up only partly
    cap = Mp.max(1) * 1.05                                                      # a point never reads more than its brightest single LED
    scale = max(float(Mp.max()), 1.0) / 3.0
    P = np.minimum(summed, cap[None, :]) / scale
    Y_all = (S_all - base[None, None, :]) / scale                               # shifts x frames x points
    PP = (P ** 2).sum(1)                                                        # patterns
    def emission(j):
        # The phone changes its exposure, so each pattern may be scaled by a
        # gain between 0.6 and 1.6 to fit the frame's overall brightness.
        y = Y_all[:, j, :]                                                      # shifts x points
        yp = y @ P.T                                                            # shifts x patterns
        g = np.clip(yp / np.maximum(PP, 1e-6)[None, :], GAIN_MIN, GAIN_MAX)
        e = (y ** 2).sum(1)[:, None] - 2 * g * yp + g ** 2 * PP[None, :]
        return e.min(0)
    # Viterbi over the frames: changing an LED costs SWITCH_COST, so a single
    # noisy frame (glare, a finger passing) cannot flip a lamp on and off.
    ham = (pats[:, None, :] != pats[None, :, :]).sum(2) * SWITCH_COST          # patterns x patterns
    nP = len(pats)
    back = np.empty((len(T), nP), np.int16)
    cost = emission(0)
    back[0] = np.arange(nP)
    for j in range(1, len(T)):
        tot = cost[:, None] + ham                                               # from x to
        back[j] = tot.argmin(0)
        cost = tot[back[j], np.arange(nP)] + emission(j)
    best_pat = np.empty(len(T), int)
    best_pat[-1] = int(cost.argmin())
    for j in range(len(T) - 1, 0, -1):
        best_pat[j - 1] = back[j, best_pat[j]]
    X = pats[best_pat].astype(float)
    states = {}
    for k, l in enumerate(leds):
        x = X[:, k]
        st, state = [], False
        for v in x:
            state = v >= 0.5
            st.append(state)
        st = np.array(st)
        i = 0
        while i < len(st):          # remove glitches shorter than 3 frames
            j = i
            while j < len(st) and st[j] == st[i]:
                j += 1
            if 0 < i and j < len(st) and j - i < 3:
                st[i:j] = st[i - 1]
            i = j
        states[l["index"]] = st
        c = 3 * k + 1
        l["on_level"], l["off_level"] = round(float(M[c, k] + base[c]), 1), round(float(base[c]), 1)
    signals = {}
    for name, idx in led_index.items():
        st = states[idx]
        iv, start = [], None
        for k in range(len(T)):
            if T[k] <= lt1:
                continue
            if st[k] and start is None:
                start = T[k]
            if not st[k] and start is not None:
                iv.append([round(float(start), 3), round(float(T[k]), 3)]); start = None
        if start is not None:
            iv.append([round(float(start), 3), round(float(T[-1]), 3)])
        signals[name] = iv
    dt = np.diff(T)
    timeline = {
        "video": Path(path).name, "frames": int(len(T)), "duration_s": round(float(T[-1]), 3),
        "fps": round(float(1 / np.median(dt)), 2) if len(dt) else None,
        "lamp_test_start": round(float(lt0), 3), "lamp_test_end": round(float(lt1), 3),
        "leds": leds, "signals": signals,
    }
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        snap = found["snapshot"]
        for l in leds:
            cv2.circle(snap, (int(l["x"]), int(l["y"])), 5, (0, 255, 255), 1)
            cv2.putText(snap, str(l["index"]), (int(l["x"]) + 8, int(l["y"]) + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        cv2.imwrite(str(out_dir / "led_positions.jpg"), snap)
        (out_dir / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    return timeline
