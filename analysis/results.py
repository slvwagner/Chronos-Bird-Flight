"""Estimate a smooth body reference, visibility flags and wing extrema."""
import numpy as np
from detect import filtersig
from track import N, I, interp, gaps, rec, hx, hy, hq, tx, ty, dx, dy
from numpy.lib.stride_tricks import sliding_window_view


def median(a, n):
    return np.median(sliding_window_view(np.pad(a, n, mode='edge'), 2 * n + 1), axis=1)
# Match tail and bill, reject wingtip matches and compensate when bill goes offscreen.
both = ((hq > 0.83) | (hq > 0.67) & (I >= 2314) & (I < 2367)) & (dx > 172) & (dx < 250) & (dy >= 8) & (dy <= 34) & (hx <= 1281)
full = (I >= 9) & (I <= 2513)


def fuse(t, err, blend):
    raw = interp(err, both)
    est = filtersig(median(raw, 10), 10)
    # De-emphasize rapid changes of silhouette length from brief tip occlusion.
    good = both & (abs(err - est) < 6)
    th = interp(t, full)
    # Exclude a short overlap with the wing at the tail tip.
    if t is tx:
        th = interp(th, (I < 2302) | (I > 2326))
    forward = interp(err, good)
    scale = filtersig(forward, 9)
    weight = filtersig(good.astype(float), 4)
    return th + blend * scale + weight * (forward - scale)


def extend(a):
    a = a.copy()
    a[:9] = a[9] + (I[:9] - 9) * (a[20] - a[9]) / 11
    a[2514:] = a[2513] + (I[2514:] - 2513) * (a[2513] - a[2496]) / 17
    return a


def smoothlock(c):
    c = extend(c)
    return filtersig(c, 3.1)
# Place the reference 56% of the way from the tail toward the bill.
x = smoothlock(fuse(tx, dx, 0.56))
y = smoothlock(fuse(ty, dy, 0.56))
L, T, R, B = np.array([r[2:6] for r in rec]).T
clipped = (R == 1280) | (B == 1024)
visible = R > 0
ready = full & (x >= 0) & (x < 1280) & (y >= 0) & (y < 1024)
upper = y - T
lower = B - y
ups = filtersig(np.where(ready, upper, 0), 6)
lows = filtersig(np.where(ready, lower, 0), 6)


def peaks(a, m=85):
    return np.flatnonzero((a == sliding_window_view(np.pad(a, 100, mode='edge'), 201).max(axis=1)) & (a > m) & (I > 70) & (I < 2460))


pp = peaks(ups)
dd = peaks(lows)
