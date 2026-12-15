"""Filter unreliable tail measurements and export synchronized CSV tables."""
import csv
import numpy as np
from extract import dest
from timing import PLAYBACK_FPS, capture_ms
from results import N, I, B, T, ready, gaps, pp, dd, clipped
from tailmeasure import wide, tilt, valid, reference, rel, ctop, cbot, slope, offset, raw
out = dest / '03-tail'
out.mkdir(exist_ok=True)
# Keep the thickness measurement when the head or a wingtip alone leaves the image.
eligible = (I >= 60) & (I <= 2410) & ready & np.isfinite(wide) & np.isfinite(tilt)
# Reviewed wing overlaps or unstable tip locations, using half-open intervals.
for lo, hi in [(2020, 2041), (2086, 2111), (2226, 2242), (2246, 2368)]:
    eligible[lo:hi] = False


def dropbrief(mask, count=21):
    res = mask.copy()
    for a, b in gaps(res):
        if b - a < count:
            res[a:b] = False
    return res


eligible = dropbrief(eligible)


def cleanfilter(v, mask):
    vals = np.full(N, np.nan)
    for a, b in gaps(mask):
        r = v[a:b]
        vals[a:b] = [np.median(r[max(0, j - 10):j + 11]) for j in range(len(r))]
    return vals


width = cleanfilter(wide, eligible)
# Do not resolve relative tilt where the feather edge is only a few pixels wide.
resolved = dropbrief(eligible & valid & (width >= 6), 50)
angle = cleanfilter(rel, resolved)
bodyref = cleanfilter(reference, resolved)
mid = (pp + dd + 1) // 2


def phase(i):
    for j, (a, b) in enumerate(zip(pp, dd)):
        if a <= i < b:
            return (j + 1, 'Downstroke')
        if j + 1 < len(pp) and b <= i < pp[j + 1]:
            return (j + 1, 'Upstroke')
    return (0, 'Partial cycle')


def reason(i):
    if not eligible[i]:
        return 'No clear tail sample'
    if clipped[i]:
        return 'Bird partly outside frame'
    if width[i] < 6:
        return 'Thin profile'
    if not resolved[i]:
        return 'Reference uncertain'
    return 'Profile and tilt'


def export():
    with (out / 'Tail-frames.csv').open('w', encoding='utf8', newline='') as stream:
        wr = csv.writer(stream, lineterminator="\n")
        wr.writerow(['frame_zero_based', 'playback_s', 'ms_at_1069fps', 'wingbeat', 'phase', 'bird_edge_clipped', 'tail_profile_px', 'tail_tilt_deg_tip_up_positive', 'bird_silhouette_height_px', 'measurement_status'])
        for i in I:
            j, s = phase(i)
            wr.writerow([i, f'{i / PLAYBACK_FPS:.6f}', f'{capture_ms(i):.3f}', j or '', s, int(clipped[i]), f'{width[i]:.2f}' if eligible[i] else '', f'{angle[i]:.2f}' if resolved[i] else '', B[i] - T[i] if not clipped[i] and ready[i] else '', reason(i)])
    with (out / 'Downstroke-comparison.csv').open('w', encoding='utf8', newline='') as stream:
        wr = csv.writer(stream, lineterminator="\n")
        wr.writerow(['downstroke', 'raised_frame', 'lowered_frame', 'midpoint_frame', 'playback_s', 'ms_at_1069fps', 'midpoint_profile_px', 'midpoint_tilt_deg', 'midpoint_silhouette_height_px', 'stroke_edge_clipping'])
        for j, (a, b, i) in enumerate(zip(pp, dd, mid), 1):
            wr.writerow([j, a, b, i, f'{i / PLAYBACK_FPS:.5f}', f'{capture_ms(i):.3f}', f'{width[i]:.2f}' if eligible[i] else '', f'{angle[i]:.2f}' if resolved[i] else '', B[i] - T[i], int(clipped[a:b + 1].any())])
if __name__ == '__main__':
    export()
