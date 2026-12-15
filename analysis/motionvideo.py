"""Render vertical reach and mean stroke speeds for the measured cycles."""
from timing import CAPTURE_FPS, PLAYBACK_FPS, capture_ms, hz, speed_m_s
from PIL import Image, ImageDraw

from extract import frames, dest
from panel import (
    label, dot, path_image, lt, lw, rt, rw, vh, top, DARK, WHITE, SOFT, MINT, GOLD, RULE,
)
from render import crop_frame, encoder, levels
from results import N, clipped, ready, x, y, pp, dd, gaps
from scalemetrics import uu, ll, phases, anchor, avgSize, ok


WIDTH, HEIGHT = (1600, 1240)
scale = avgSize / anchor

def speed(p):
    return speed_m_s(p['sweep'] * scale, p['frames'])

def avg(k):
    return sum((p[k] for p in phases[0:4:2])) / 2

def rate(j):
    samples = phases[j:4:2]
    return speed_m_s(sum(p['sweep'] for p in samples) * scale, sum(p['frames'] for p in samples))
dft = Image.new('RGB', (WIDTH, HEIGHT), DARK)
c = ImageDraw.Draw(dft)
BLUE = '#95c6f9'
label(c, 40, 39, 'Wing motion', 39, WHITE, 'b')
label(c, 41, 80, f'1280 × 1024   /   {CAPTURE_FPS:,} FPS   /   ASSUMED LENGTH  47.5 CM', 17, SOFT, 'b')
for u, hdr, sub in [(659, f'{hz((pp[-1] - pp[0]) / (len(pp) - 1)):.2f} Hz', 'Mean over 6 cycles'), (939, f"{avg('sweep') * scale:.0f} cm", 'Est. downward sweep¹'), (1254, f'{rate(0):.1f} / {rate(1):.1f} m/s', 'Est. down / up speed¹')]:
    c.line((u - 28, 23, u - 28, 88), RULE, 2)
    label(c, u, 41, hdr, 32, MINT if u != 659 else WHITE, 'b')
    label(c, u, 78, sub, 19, SOFT)
c.line((40, 102, 1560, 102), RULE)
label(c, lt, 125, 'Path in the camera frame', 23, WHITE, 'b')
label(c, rt, 125, 'Stabilized view', 23, WHITE, 'b')
label(c, 40, 798, 'Projected vertical reach', 23, WHITE, 'b')
label(c, 315, 799, 'Est. cm relative to body', 19, SOFT)
for u, clr, txt in [(625, MINT, 'Upper edge'), (808, BLUE, 'Lower edge'), (990, GOLD, 'Partly out of frame')]:
    dot(c, u, 800, 6, clr)
    label(c, u + 16, 798, txt, 19, SOFT)
label(c, 1560, 799, 'Capture time (ms)', 19, SOFT, 'r', 'rm')
startX, endX, baseline = (120, 1558, 928)

def gx(i):
    return round(startX + (endX - startX) * i / (N - 1))

def gy(v):
    return round(baseline - 2 * v)
for tick_ms in range(0, int(capture_ms(N-1)) + 1, 250):
    u = gx(tick_ms * CAPTURE_FPS / 1000)
    c.line((u, 834, u, 1011), RULE)
    label(c, u, 1034, str(tick_ms), 18, SOFT, 'm', 'mm')
for v in [40, 20, 0, -20, -40]:
    label(c, 99, gy(v), str(v), 17, SOFT, 'm', 'rm')
    c.line((startX, gy(v), endX, gy(v)), RULE)
for a, b in gaps(clipped):
    c.rectangle((gx(a), 832, gx(b), 1010), '#2c2e2c')
    c.rectangle((gx(a), 831, gx(b), 835), GOLD)
for a, b in gaps(ok):
    for vals, fc, lc in [(uu, '#20464b', MINT), (-ll, '#1d374e', BLUE)]:
        trace = [(gx(i), gy(vals[i] * scale)) for i in range(a, b)]
        c.polygon([(gx(a), baseline)] + trace + [(gx(b - 1), baseline)], fill=fc)
        c.line(trace, lc, 3)
c.line((startX, baseline, endX, baseline), '#708491', 1)
for j, i in enumerate(pp):
    if ok[i]:
        dot(c, gx(i), gy(uu[i] * scale), 6, MINT, DARK, 2)
for i in dd:
    if ok[i]:
        dot(c, gx(i), gy(-ll[i] * scale), 6, BLUE, DARK, 2)
label(c, 40, 1075, 'Estimated mean vertical speed per stroke (m/s)', 22, WHITE, 'b')
for u, clr, txt in [(628, BLUE, 'Down'), (760, MINT, 'Up')]:
    dot(c, u, 1076, 6, clr)
    label(c, u + 16, 1074, txt, 19, SOFT)
label(c, 1560, 1075, 'Only complete, unclipped cycles', 18, SOFT, 'r', 'rm')
c.line((startX, 1164, endX, 1164), RULE, 2)
for j, p in enumerate(phases):
    u0 = gx(p['start'])
    u1 = gx(p['end'])
    if p['complete']:
        v = speed(p)
        topY = 1164 - round(v * 12)
        col = BLUE if j % 2 == 0 else MINT
        c.rectangle((u0 + 1, topY, u1 - 2, 1164), fill=col)
        label(c, (u0 + u1) // 2, round((topY + 1164) / 2), f'{v:.1f}', 19, DARK, 'b', 'mm')
    elif j == 6:
        label(c, (u0 + gx(phases[9]['end'])) // 2, 1133, 'Cycles 4–5 clipped', 18, GOLD, 'r', 'mm')
label(c, 40, 1202, '¹ First two cycles, viewed nearly side-on. Scale assumes 47.5 cm over 228 px. Perspective and camera motion limit interpretation.', 19, SOFT)

def compose(i, im, stable, still=False):
    scene = dft.copy()
    scene.paste(path_image(i, im, still), (lt, top))
    scene.paste(stable.resize((rw, vh), Image.Resampling.BICUBIC), (rt, top))
    dr = ImageDraw.Draw(scene)
    if still:
        msg = 'Numbers mark raised wings'
    elif not ready[i]:
        msg = 'Center outside frame'
    else:
        msg = ('Partial   ' if clipped[i] else '') + f'x {min(1279, round(x[i])):4d}    y {round(y[i]):4d} px'
    label(dr, lt + lw, 126, msg, 19, GOLD if clipped[i] and (not still) else SOFT, 'r' if still else 'm', 'rm')
    label(dr, rt + rw, 126, f'{capture_ms(i):6.1f} ms capture   /   {i / PLAYBACK_FPS:05.2f} s playback', 19, SOFT, 'm', 'rm')
    if not still:
        u = gx(i)
        for a, b in [(842, 1011), (1097, 1165)]:
            dr.line((u, a, u, b), WHITE, 2)
        dr.polygon([(u - 6, 829), (u + 6, 829), (u, 837)], WHITE)
        if ok[i]:
            for h, color in [(uu[i], MINT), (-ll[i], BLUE)]:
                dot(dr, u, gy(h * scale), 6, DARK, color, 3)
    return scene


if __name__ == '__main__':
    title = f'Wing motion | {CAPTURE_FPS} fps | 47.5 cm length assumption'
    with encoder(dest / 'Motion-measurements.mp4', (WIDTH, HEIGHT), title) as stream:
        for i, a in enumerate(frames()):
            im = Image.fromarray(a).point(levels.tolist())
            stab = crop_frame(i, a)
            if i == 460:
                compose(i, im, stab, True).save(dest / 'Motion-measurements.png')
            stream.write(compose(i, im, stab).tobytes())
