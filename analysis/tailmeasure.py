"""Fit subpixel edges of the projected tail and measure its local axis."""
import numpy as np
from results import N, rec, ready, clipped, both, hq, dx, dy
raw = np.load('tailraw.npy')
back = np.array([r[0] for r in rec])


def section(T, cut):
    # Along each sampled column, follow the nearest dark interval to the tip midpoint
    a = T[:, 24 + 10:24 + 40].astype(float)
    inside = (a <= cut) & (a > 0)
    k = np.arange(30)
    ref = np.argmin(np.where(inside, np.abs(np.arange(90)[:, None] - 45), 1000), axis=0)
    rows = np.arange(90)[:, None]
    top = np.max(np.where(~inside & (rows < ref), rows, -1), axis=0) + 1
    bt = np.min(np.where(~inside & (rows > ref), rows, 90), axis=0) - 1
    valid = (abs(ref - 45) <= 6) & (top > 0) & (bt < 89) & (top <= bt)
    top = np.clip(top, 1, 88)
    bt = np.clip(bt, 1, 88)

    def edge(q, p):
        return (cut - a[q, k]) / np.maximum(a[p, k] - a[q, k], 1)
    t = top - edge(top, top - 1)
    b = bt + edge(bt, bt + 1)
    valid &= (b - t < 35) & (abs((t + b) / 2 - 45) < 10)
    return (t - 45, b - 45, valid)


def measure(cut=0.685):
    A = np.full((N, 7), np.nan)
    for i in range(33, 2499):
        t, b, m = section(raw[i], round(back[i] * cut))
        if m[11:18].sum() < 5:
            continue
        d = b - t
        ctr = (b + t) / 2
        use = m & (abs(d - np.median(d[m])) < 8)
        # Thickness uses the median across columns 21 through 27 from the tip.
        weight = use[11:18]
        if weight.sum() < 4:
            continue
        A[i, :3] = [np.median(d[11:18][weight]), np.median(t[11:18][weight]), np.median(b[11:18][weight])]
        if use.sum() < 23:
            continue
        q = np.arange(10, 40)
        # Fit a straight line through valid section midpoints.
        r, s = np.polyfit(q[use], ctr[use], 1)
        score = np.sqrt(np.mean((q[use] * r + s - ctr[use]) ** 2))
        if score > 1.6 or abs(r) > 0.36:
            continue
        A[i, 3:] = [np.degrees(np.arctan(r)), s, r, score]
    return A.T


wide, ctop, cbot, tilt, offset, slope, rms = measure()
valid = ready & ~clipped & both & (hq > 0.85) & (dx > 181)
reference = np.degrees(np.arctan2(dy, dx))
rel = tilt - reference
