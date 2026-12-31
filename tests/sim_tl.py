"""Synthetic video of the traffic light board, used only to test the analyser
and the oracle in development. Real results always come from the real board."""
from __future__ import annotations

import cv2
import numpy as np

LEDS = 8
POS = [(180 + 40 * i, 300) for i in range(LEDS)]
COL = [(0, 0, 255), (0, 200, 255), (0, 255, 0), (0, 0, 255), (0, 255, 0), (255, 255, 255), (255, 255, 255), (255, 255, 255)]


def schedule(fault=0, t_reset=1.0, t_press=6.0, t_press2_offset=4.0, end=40.0):
    """Return a function t -> list of 8 booleans, mimicking the firmware."""
    lt = [(t_reset + 0.4 * i, t_reset + 0.4 * i + 0.3) for i in range(LEDS)]
    t0 = t_reset + 0.4 * LEDS + 0.7
    amber = 1.0 if fault == 3 else 3.0
    walk = 10.0 if fault == 5 else 11.0
    seq = []  # (start, end, car_r, car_a, car_g, ped_r, ped_g)
    pressed = None if fault == 1 else max(t_press, t0)
    if pressed is None:
        seq.append((t0, end, 0, 0, 1, 1, 0))
        req = []
    else:
        a = pressed + 2.0
        seq.append((t0, a, 0, 0, 1, 1, 0))
        if fault == 4:
            seq.append((a, a + amber, 0, 1, 0, 0, 1))
        else:
            seq.append((a, a + amber, 0, 1, 0, 1, 0))
        b = a + amber
        seq.append((b, b + 1, 1, 0, 0, 1, 0))
        w = b + 1
        seq.append((w, w + walk, 1, 0, 0, 0, 1))
        c = w + walk
        seq.append((c, c + 1, 1, 0, 0, 1, 0))
        seq.append((c + 1, end, 0, 0, 1, 1, 0))
        req = [(pressed, w)]
        if fault == 6:
            req.append((w + t_press2_offset, c + 1 + 30))

    def state(t):
        on = [False] * LEDS
        for i, (s, e) in enumerate(lt):
            if s <= t < e:
                on[i] = True
        for s, e, *v in seq:
            if s <= t < e:
                cr, ca, cg, pr, pg = v
                if fault == 2:
                    cr, ca = ca, cr
                on[0], on[1], on[2], on[3], on[4] = map(bool, (cr, ca, cg, pr, pg))
        for s, e in req:
            if s <= t < e:
                on[5] = True
        return on

    return state


def render(path, fault=0, fps=30.0, end=40.0, jitter=True, seed=1):
    rng = np.random.default_rng(seed)
    st = schedule(fault, end=end)
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (720, 480))
    n = int(end * fps)
    for k in range(n):
        t = k / fps
        img = np.full((480, 720, 3), 40, np.uint8)
        cv2.rectangle(img, (150, 60), (560, 250), (90, 60, 30), -1)   # LCD area
        for i, on in enumerate(st(t)):
            c = COL[i] if on else (70, 70, 70)
            cv2.circle(img, POS[i], 6, c, -1)
            if on:
                glow = img.copy()
                cv2.circle(glow, POS[i], 14, c, -1)
                img = cv2.addWeighted(img, 0.8, glow, 0.2, 0)
        noise = rng.integers(-6, 7, img.shape, dtype=np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        out.write(img)
    out.release()
