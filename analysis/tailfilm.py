"""Render tail detail and the synchronized silhouette and tilt measurements."""
from timing import CAPTURE_FPS, PLAYBACK_FPS, capture_ms
import numpy as np
from PIL import Image, ImageDraw

from extract import frames
from flighttail import (
    out, eligible, resolved, width, angle, bodyref, phase, ctop, cbot, slope, offset, raw,
)
from panel import label, dot, DARK, WHITE, SOFT, MINT, GOLD, RULE
from render import crop_frame, encoder, levels
from results import (
    N, x, y, tx, ty, clipped, ready, visible, gaps, filtersig, interp, upper, lower, pp, dd,
)


BLUE = '#9dc8fa'
# Camera coordinates map directly onto each enlarged inset, with no rotation.

def inset(i, zoom=8, annot=True):
    pil = Image.fromarray(raw[i, 20:70, 8:114]).point(levels.tolist()).resize((106 * zoom, 50 * zoom), Image.Resampling.BICUBIC).convert('RGB')
    if not annot or not eligible[i]:
        return pil
    d = ImageDraw.Draw(pil)

    def xy(a, b):
        return (int((16 + a + 0.5) * zoom), int((25 + b + 0.5) * zoom))

    def rule(a, b, c, w):
        d.line((*a, *b), fill=DARK, width=w + 2)
        d.line((*a, *b), fill=c, width=w)
    if resolved[i]:
        for k in range(-7, 74, 8):
            rule(xy(k, (k - 24) * np.tan(np.deg2rad(bodyref[i])) + offset[i] + 24 * slope[i]), xy(k + 4, (k + 4 - 24) * np.tan(np.deg2rad(bodyref[i])) + offset[i] + 24 * slope[i]), BLUE, 2)

        def pos(a):
            return xy(a, offset[i] + 24 * slope[i] + (a - 24) * np.tan(np.deg2rad(angle[i] + bodyref[i])))
        rule(pos(3), pos(49), MINT, 3)
    center = (ctop[i] + cbot[i]) / 2
    hi = center - width[i] / 2
    lo = center + width[i] / 2
    rule(xy(24, hi), xy(24, lo), GOLD, 3)
    for b in (hi, lo):
        rule(xy(22, b), xy(26, b), GOLD, 3)
    return pil

def tag(dr, x, y, text, tone):
    dot(dr, x, y, 6, tone)
    label(dr, x + 15, y - 1, text, 19, SOFT)
SIZE = (1600, 1160)
canvas = Image.new('RGB', SIZE, DARK)
dr = ImageDraw.Draw(canvas)
label(dr, 40, 43, 'Tail motion in flight', 39, WHITE, 'b')
label(dr, 437, 48, 'CHRONOS 1.4    /    1280 × 1024    /    03', 17, MINT, 'b')
dr.line((40, 82, 1560, 82), RULE)
label(dr, 40, 109, 'Stabilized view', 22, WHITE, 'b')
label(dr, 712, 109, 'Tail detail', 22, WHITE, 'b')
label(dr, 1560, 109, '8× enlargement  ·  original orientation', 18, SOFT, 'r', 'rm')
tag(dr, 719, 562, 'Profile height', GOLD)
tag(dr, 959, 562, 'Tail axis', MINT)
tag(dr, 1146, 562, 'Bill–tail reference (dashed)', BLUE)
dr.line((712, 588, 1560, 588), RULE)
label(dr, 712, 612, 'Visible tail height', 19, SOFT)
label(dr, 1001, 612, 'Relative tilt', 19, SOFT)
label(dr, 1268, 612, 'Wing phase', 19, SOFT)
dr.rectangle((40, 701, 1559, 758), '#193342')
label(dr, 40, 788, 'Wing position', 19, WHITE, 'b')
label(dr, 40, 815, 'Relative to body', 16, SOFT)
label(dr, 40, 840, 'Pixels', 16, SOFT)
label(dr, 40, 898, 'Tail height', 19, GOLD, 'b')
label(dr, 40, 925, 'Pixels', 16, SOFT)
label(dr, 40, 1001, 'Tail tilt', 19, MINT, 'b')
label(dr, 40, 1028, 'Tip up + / down −', 16, SOFT)
label(dr, 40, 1116, 'Playback (s)', 18, SOFT)
X0, X1 = (260, 1558)

def gx(i):
    return round(X0 + (X1 - X0) * i / (N - 1))

def wy(z):
    return round(816 - z * 0.216)

def hy(z):
    return round(968 - z * 2.56)

def ay(z):
    return round(1014 - z * 6.8)
for a, b in zip(pp, dd):
    dr.rectangle((gx(a), 776, gx(b), 1085), '#172d3b')
for j in range(0, N, 300):
    z = gx(j)
    dr.line((z, 776, z, 1085), RULE)
    label(dr, z, 1116, str(j // PLAYBACK_FPS), 18, SOFT, 'm', 'mm')
for yfun, nums, s in [(wy, [150, 0, -150], ''), (hy, [30, 15, 0], ''), (ay, [4, 0, -5, -10], '°')]:
    for num in nums:
        z = yfun(num)
        dr.line((X0, z, X1, z), RULE if num else '#4b6677')
        label(dr, X0 - 14, z, str(num) + s, 15, SOFT, 'm', 'rm')
wingok = ready & ~clipped
wingup = filtersig(interp(upper, ready), 6)
wingdown = -filtersig(interp(lower - 1, ready), 6)
for fun, arr, c, mask in [(wy, wingup, '#86aaba', wingok), (wy, wingdown, '#86aaba', wingok), (hy, width, GOLD, eligible), (ay, angle, MINT, resolved)]:
    for a, b in gaps(mask):
        dr.line([(gx(i), fun(arr[i])) for i in range(a, b)], c, 3)
for i in [250, 564]:
    dot(dr, gx(i), ay(angle[i]), 6, MINT, DARK, 2)
for i in [730, 1145]:
    dot(dr, gx(i), hy(width[i]), 6, GOLD, DARK, 2)
dr.rectangle((868, 1031, 1363, 1066), DARK)
label(dr, 1115, 1048, 'Tilt withheld where the tail is thin or the axis is uncertain', 18, SOFT, 'r', 'mm')

notes = [
    (124,'Watch the tail as the bird enters. The yellow bracket measures its visible height.'),
    (350,'First downstroke. The tail tip dips about 8° below the bill–tail reference, then rises.'),
    (460,'As the wings rise, the tail tip returns close to alignment with the reference.'),
    (680,'Second downstroke. A similar dip recurs, consistent with a repeated part of the wingbeat.'),
    (805,'The tail looks broad again, reaching about 30 pixels in height at 12.17 s.'),
    (999,'The tail narrows as the two wings overlap more in this view. A change in body orientation could explain both.'),
    (1300,'The tail now appears almost edge-on. This view cannot distinguish feather closure from rotation.'),
    (1419,'The thin tail profile makes small tilt measurements unreliable.'),
    (1585,'The bill leaves the frame. The visible tail can still be measured independently.'),
    (1708,'The lower wing approaches the frame edge. The tail briefly looks broader.'),
    (1920,'Both raised wings become easier to distinguish. The apparent bill-to-tail length is decreasing.'),
    (2111,'Wing overlap and the changing viewing angle limit what we can infer about steering.'),
    (2226,'The raised wings are now clearly separated in projection. The tail still looks narrow.'),
    (2411,'The bird appears shorter in this view. Its wing and tail contours become harder to separate.'),
    (2559,'A single moving camera cannot establish the turn direction or how much steering force the tail supplied.')
]

def compose(i, stabilized):
    a = canvas.copy()
    d = ImageDraw.Draw(a)
    label(d, 1560, 44, f'{i / PLAYBACK_FPS:05.2f} s playback   /   {capture_ms(i):6.1f} ms at {CAPTURE_FPS:,} fps', 22, SOFT, 'm', 'rm')
    a.paste(stabilized.resize((640, 540), Image.Resampling.BICUBIC), (40, 135))
    m = eligible[i]
    v = resolved[i]
    label(d, 680, 109, ('Clipped' if clipped[i] else 'Full silhouette') if visible[i] else 'Outside frame', 18, GOLD if clipped[i] else SOFT, 'r', 'rm')
    if m:
        a.paste(inset(i), (712, 135))
        px = 40 + (tx[i] - x[i] + 256) * 1.25
        py = 135 + (round(ty[i]) - y[i] + 216) * 1.25
        d.rectangle((px - 20, py - 31, px + 112, py + 31), outline=DARK, width=4)
        d.rectangle((px - 20, py - 31, px + 112, py + 31), outline=GOLD, width=2)
    else:
        d.rectangle((712, 135, 1559, 534), '#152b39')
        label(d, 1136, 334, 'No clear tail sample', 25, SOFT, 'r', 'mm')
    label(d, 712, 652, f'{width[i]:.1f} px' if m else '—', 31, GOLD, 'b')
    label(d, 1001, 652, f'{angle[i]:+.1f}°' if v else '—', 31, MINT, 'b')
    _, ph = phase(i)
    label(d, 1268, 652, ph, 27, WHITE, 'b')
    label(d, 61, 728, next((t for e, t in notes if i < e)), 22, WHITE)
    xx = gx(i)
    d.line((xx, 775, xx, 1086), WHITE, 2)
    d.polygon([(xx - 6, 769), (xx + 6, 769), (xx, 777)], fill=WHITE)
    for ok, arr, yfun, col in [(m, width, hy, GOLD), (v, angle, ay, MINT)]:
        if ok:
            dot(d, xx, yfun(arr[i]), 6, DARK, col, 3)
    return a


if __name__ == '__main__':
    title = 'Tail motion in flight | Chronos 1.4 | 1069 fps | Projected tail height and tilt'
    with encoder(out / 'Tail-motion.mp4', SIZE, title, crf=16, gop=30) as stream:
        for i, a in enumerate(frames()):
            stream.write(compose(i, crop_frame(i, a)).tobytes())
