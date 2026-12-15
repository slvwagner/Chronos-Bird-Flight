"""Measure an image-plane head reference using the bill and local head contours."""

import csv
import numpy as np

from detect import filtersig
from extract import dest
from timing import PLAYBACK_FPS, WIDTH, HEIGHT, capture_ms
from track import I, N, rec, hx, hy, hq, tx, ty, gaps

folder = dest / "05-head"
folder.mkdir(exist_ok=True)


def section(i, col, expected, low, high):
    """Midpoint of the nearest contiguous dark run in a five-column section."""
    _, cut, x0, y0, _, _, patch = rec[i]
    j = int(col - x0)
    if patch is None or j < 2 or j + 2 >= patch.shape[1]:
        return np.nan
    mask = np.sum(patch[:, j-2:j+3] < cut, axis=1) >= 3
    runs = gaps(mask)
    if not len(runs):
        return np.nan
    center = y0 + (runs.sum(axis=1) - 1) / 2
    k = np.argmin(abs(center - expected))
    a, b = runs[k]
    if not low <= b-a <= high or abs(center[k] - expected) > 5:
        return np.nan
    return center[k]


def smooth_valid(values, sigma, minimum=1, linear=False):
    """Smooth each measured run separately. Never bridge a missing observation."""
    out = np.full(N, np.nan)
    for start, stop in gaps(np.isfinite(values)):
        signal = values[start:stop]
        if len(signal) < minimum:
            continue
        if linear and len(signal) > 12:
            # Extrapolate local velocity at the ends to avoid lag near a gap.
            n = round(4 * sigma)
            before = signal[0] + np.arange(-n, 0)*(signal[10]-signal[0])/10
            after = signal[-1] + np.arange(1, n+1)*(signal[-1]-signal[-11])/10
            out[start:stop] = filtersig(np.r_[before, signal, after], sigma)[n:-n]
        else:
            out[start:stop] = filtersig(signal, sigma)
    return out


# hx,hy marks the bill end, including the carried object. The eye is unresolved.
# The center of the visible head lies roughly 39 pixels back in the side view.
# Estimate its height directly from the local crown and jaw where unobstructed.
right = np.array([r[4] for r in rec])
bottom = np.array([r[5] for r in rec])
top = np.array([r[3] for r in rec])
match = (hq >= .875) & (hx < WIDTH) & (right < WIDTH)
raw_center = np.full(N, np.nan)
rear_raw = np.full(N, np.nan)
for i in I[match]:
    samples = [section(i, hx[i]-j, hy[i]-10, 18, 31) - (39-j)*.13
               for j in (41, 39, 37, 35, 33, 31)]
    good = np.array([s for s in samples if np.isfinite(s)])
    if len(good) >= 3 and abs(np.median(good) - (hy[i]-10)) <= 4:
        raw_center[i] = np.median(good)
    if np.isfinite(tx[i]):
        rear_raw[i] = section(i, tx[i]+64, ty[i]+4, 4, 25)

# Short local filter on the offset, independent of the old body stabilization.
# When the wing overlaps the crown, fall back to a bill-based head estimate.
correction = np.where(match, np.where(np.isfinite(raw_center), raw_center-hy, -10), np.nan)
head_x = smooth_valid(np.where(match, hx-39, np.nan), 2.2, 11, True)
head_y = smooth_valid(hy + smooth_valid(correction, 4), 2.2, 11, True)
tracked = np.isfinite(head_x) & np.isfinite(head_y)
rear = smooth_valid(np.where(tracked, head_y-rear_raw, np.nan), 8, 21)
rear_dx = smooth_valid(np.where(np.isfinite(rear), tx+64-head_x, np.nan), 8)
wings = tracked & (bottom < HEIGHT)
above = smooth_valid(np.where(wings, head_y-top, np.nan), 6)
below = smooth_valid(np.where(wings, head_y-(bottom-1), np.nan), 6)


def state(i):
    if not tracked[i]:
        return "frame_edge" if right[i] in (0, WIDTH) else "occluded"
    return "head_contour" if np.isfinite(raw_center[i]) else "bill_estimate"


def export():
    with (folder / "Head-frames.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["frame_zero_based", "playback_s", "ms_at_1069fps",
                         "head_x_px", "head_y_px", "head_tracking", "rear_above_head_px", "rear_dx_px",
                         "upper_edge_above_head_px", "lower_edge_above_head_px"])
        for i in I:
            def val(series):
                return f"{series[i]:.3f}" if np.isfinite(series[i]) else ""
            writer.writerow([i, f"{i / PLAYBACK_FPS:.6f}", f"{capture_ms(i):.3f}",
                             val(head_x), val(head_y), state(i), val(rear), val(rear_dx), val(above), val(below)])


if __name__ == "__main__":
    export()
