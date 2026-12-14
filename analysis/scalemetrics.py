"""Estimate near-side-on scale and stroke metrics for fully visible cycles."""
import numpy as np
from results import N, I, pp, dd, both, clipped, rec, hy, tx, ty, ready, filtersig, interp, upper, lower, gaps
avgSize = 47.5
# match near side-on, measure approximate reference at the bill, avoiding several outlying pixels of the object being carried
sel = (I >= pp[0]) & (I <= pp[2]) & both & ~clipped
billX = np.full(N, np.nan)
for i in I[sel]:
    bg, c, x0, y0, x1, y1, p = rec[i]
    v = int(hy[i] - y0)
    # front edge of upper mandible at 3 pixels above centre of template
    col = np.flatnonzero(p[v - 3, :] < c)
    billX[i] = x0 + col[-1] if col.size else np.nan
estPx = np.hypot(billX - tx, hy - 3 - ty)
anchor = round(float(np.nanmedian(estPx)))
ok = ready & ~clipped
uu = filtersig(interp(upper, ready), 6)
ll = filtersig(interp(lower - 1, ready), 6)
# restrict converted metrics to frames where bird is fully visible
for a, b in gaps(ok):
    uu[a:b] = filtersig(upper[a:b], 6)
    ll[a:b] = filtersig(lower[a:b] - 1, 6)
phases = []
for j, (a, b, k) in enumerate(zip(pp, dd, pp[1:])):
    complete = bool(ok[a:k + 1].all())
    for start, end, st, en, phase in [(a, b, uu[a], -ll[b], 'down'), (b, k, -ll[b], uu[k], 'up')]:
        dur = int(end - start)
        sweep = float(abs(en - st)) if complete else None
        phases.append(dict(cycle=j + 1, phase=phase, start=int(start), end=int(end), frames=dur, sweep=sweep, complete=complete))
