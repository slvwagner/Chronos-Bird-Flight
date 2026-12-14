"""Track the tail midpoint with a local prediction from earlier frames."""
import numpy as np
from look import rec
hx, hy, hq = np.load('head.npy').T
N = len(hx)
I = np.arange(N)
times = I / 60


def gaps(cond):
    return np.flatnonzero(np.diff(np.r_[False, cond, False])).reshape(-1, 2)


def interp(a, good):
    return np.interp(I, I[good], a[good])


def tail_pos():
    pos = np.zeros((N, 2)) * np.nan
    for i in range(9, 2517):
        bg, c, x, y, r, b, p = rec[i]
        if i < 14:
            ex = x
            ey = y + 12
        else:
            ex, ey = pos[i - 1] + (pos[i - 1] - pos[i - 5]) / 4
        # Use a lower starting point when the raised wing enters the search region.
        if 2105 <= i <= 2224 or 2439 <= i <= 2515:
            ex = x
            ey = b - 36
        # find horizontal stripe entering at leftmost point of tail
        mask = p < c
        u0 = max(0, round(ex - x + 5))
        u1 = min(r - x, max(u0 + 12, round(ex - x + 25)))
        score = np.sum(mask[:, u0:u1], axis=1) / max(1, u1 - u0)
        v = np.arange(b - y) + y
        # peak near predicted
        j = (score - 0.033 * np.abs(v - ey)).argmax()
        q = np.flatnonzero(score >= min(0.52, score[j]))
        q = q[np.abs(q - j) < 30]
        run = min(np.split(q, 1 + np.flatnonzero(np.diff(q) > 1)), key=lambda a: np.min(abs(a - j)))
        a = int(run[0])
        k = int(run[-1])
        ty = (a + k) / 2 + y
        tx = x + np.flatnonzero(mask[max(a - 3, 0):k + 4].any(axis=0))[0]
        pos[i] = [tx, ty]
    return pos.T


tx, ty = tail_pos()
dx = hx - tx
dy = hy - ty
