"""Render the image-plane trajectory, stabilized crop and wingbeat timeline."""
from timing import CAPTURE_FPS, PLAYBACK_FPS, capture_ms, hz
import functools
import subprocess as sp

from PIL import Image, ImageDraw, ImageFont
import numpy as np

from extract import source, dest, frames
from render import crop_frame, encoder, levels
from results import (
    N, I, x, y, ready, clipped, upper, lower, pp, ups, gaps, filtersig, interp,
)


@functools.lru_cache(maxsize=None)
def font(size, weight):
    """Use the Windows design fonts or DejaVu equivalents on Linux."""
    primary, fallback = {
        'm': ('consola.ttf', 'DejaVuSansMono.ttf'),
        'b': ('seguisb.ttf', 'DejaVuSans-Bold.ttf'),
        'r': ('segoeui.ttf', 'DejaVuSans.ttf'),
    }[weight]
    try:
        return ImageFont.truetype(primary, size)
    except OSError:
        # The fallback has wider glyphs in the fixed-width panels.
        return ImageFont.truetype(fallback, round(size * 0.89))


DARK = '#0d1c27'
WHITE = '#f3f7fa'
SOFT = '#aec3d1'
MINT = '#72e5cf'
GOLD = '#ffc36a'
RULE = '#304553'

def label(d, px, py, t, size=22, col=WHITE, w='r', a='lm'):
    d.text((px, py), t, fill=col, font=font(size, w), anchor=a)

def dot(d, px, py, r, fill, edge=None, k=1):
    d.ellipse((px - r, py - r, px + r, py + r), fill=fill, outline=edge, width=k)
tw, th = (1600, 1080)
lt, rt, top = (40, 832, 152)
lw, rw, vh = (768, 728, 614)
blank = Image.new('RGB', (tw, th), DARK)
d = ImageDraw.Draw(blank)
label(d, 40, 39, 'Bird flight', 40, WHITE, 'b')
label(d, 42, 79, f'CHRONOS 1.4    /    1280 × 1024    /    {CAPTURE_FPS:,} FPS CAPTURE', 17, SOFT, 'b')
period_frames = (pp[-1] - pp[0]) / (len(pp) - 1)
for u, hdr, sub in [
    (675, f'{period_frames:.1f} frames', 'Mean over 6 wingbeats'),
    (995, f'{capture_ms(period_frames):.1f} ms', 'Mean period'),
    (1282, f'{hz(period_frames):.2f} Hz', 'Wingbeat frequency'),
]:
    d.line((u - 28, 23, u - 28, 88), RULE, 2)
    label(d, u, 41, hdr, 32, MINT if u != 675 else WHITE, 'b')
    label(d, u, 78, sub, 19, SOFT)
d.line((40, 102, 1560, 102), RULE)
label(d, lt, 125, 'Path in the camera frame', 23, WHITE, 'b')
label(d, rt, 125, 'Stabilized view', 23, WHITE, 'b')
label(d, 40, 798, 'Wing movement', 24, WHITE, 'b')
label(d, 260, 800, 'Vertical reach relative to the body', 20, SOFT)
dot(d, 754, 800, 6, MINT)
label(d, 770, 799, 'Raised wings', 19, SOFT)
d.rectangle((940, 793, 952, 805), fill=GOLD)
label(d, 962, 799, 'Bird partly out of frame', 19, SOFT)
label(d, 1560, 799, 'Playback time (s)', 19, SOFT, 'r', 'rm')
left, right, base = (110, 1558, 929)

def xx(i):
    return round(left + (right - left) * i / (N - 1))

def yy(v):
    return round(base - 0.395 * v)
for i in [0, 300, 600, 900, 1200, 1500, 1800, 2100, 2400]:
    u = xx(i)
    d.line((u, 842, u, 1009), RULE)
    label(d, u, 1034, str(i // PLAYBACK_FPS), 19, SOFT, 'm', 'mm')
for v in [150, 0, -150]:
    gy = yy(v)
    label(d, 95, gy, str(v) if v else '0 px', 17, SOFT, 'm', 'rm')
    d.line((left, gy, right, gy), RULE, 1)
for start, end in gaps(clipped):
    d.rectangle((xx(start), 838, xx(end), 841), fill=GOLD)
inds = I[ready]
for vals, fc, lc in [(filtersig(interp(upper, ready), 6), '#20464b', MINT), (-filtersig(interp(lower - 1, ready), 6), '#1d374e', '#7ab2df')]:
    trace = [(xx(i), yy(vals[i])) for i in inds]
    d.polygon([(trace[0][0], base)] + trace + [(trace[-1][0], base)], fill=fc)
    d.line(trace, lc, 3)
d.line((left, base, right, base), '#708491', 1)
for j, i in enumerate(pp):
    dot(d, xx(i), yy(ups[i]), 7, MINT, DARK, 2)
    label(d, xx(i), yy(ups[i]) - 17, str(j + 1), 17, MINT, 'b', 'mm')
pt = [(round(x[i] * lw / 1280), round(y[i] * vh / 1024)) for i in I]

def path_image(i, im, still):
    p = im.resize((lw, vh), Image.Resampling.BILINEAR).convert('RGB')
    dr = ImageDraw.Draw(p)
    # Highlight the most recent tenth of a second at the capture rate.
    end = int(inds[-1]) if still else min(int(inds[-1]), int(i))
    start = int(inds[0])
    if end > start:
        dr.line(pt[start:end + 1], fill='#244052', width=5)
        dr.line(pt[start:end + 1], fill='#249795', width=2)
        for a, b in gaps(clipped):
            a = max(start, a)
            b = min(end, b)
            if b > a:
                dr.line(pt[a:b + 1], fill=GOLD, width=3)
        if not still and (not clipped[i]):
            dr.line(pt[max(start, i - round(CAPTURE_FPS / 10) + 1):end + 1], fill=MINT, width=3)
        if still:
            for j, k in enumerate(pp):
                u, v = pt[k]
                dot(dr, u, v, 13, DARK, GOLD if clipped[k] else MINT, 2)
                label(dr, u, v - 1, str(j + 1), 16, WHITE, 'b', 'mm')
    if ready[i] and (not still):
        u, v = pt[i]
        dot(dr, u, v, 7, GOLD if clipped[i] else MINT, DARK, 2)
    return p

def panel(i, im, stabilized, still=False):
    scene = blank.copy()
    scene.paste(path_image(i, im, still), (lt, top))
    scene.paste(stabilized.resize((rw, vh), Image.Resampling.BICUBIC), (rt, top))
    d = ImageDraw.Draw(scene)
    if still:
        msg = 'Numbers mark raised wings'
    elif not ready[i]:
        msg = 'Center outside frame'
    else:
        msg = ('Partial   ' if clipped[i] else '') + f'x {min(1279, round(x[i])):4d}    y {round(y[i]):4d} px'
    label(d, lt + lw, 126, msg, 19, GOLD if clipped[i] and (not still) else SOFT, 'r' if still else 'm', 'rm')
    label(d, rt + rw, 126, f'{capture_ms(i):6.1f} ms capture   /   {i / PLAYBACK_FPS:05.2f} s playback', 19, SOFT, 'm', 'rm')
    u = xx(i)
    if still:
        return scene
    d.line((u, 881, u, 1009), WHITE, 2)
    d.polygon([(u - 6, 829), (u + 6, 829), (u, 837)], WHITE)
    return scene

def sample(i):
    raw = sp.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{i / PLAYBACK_FPS:.7f}', '-i', source, '-frames:v', '1', '-vf', 'extractplanes=y', '-f', 'rawvideo', '-pix_fmt', 'gray', 'pipe:1'])
    a = np.frombuffer(raw, np.uint8).reshape(1024, 1280)
    return (Image.fromarray(a).point(levels.tolist()), crop_frame(i, a))


if __name__ == '__main__':
    title = 'Bird flight | Chronos 1.4 | 1069 fps | Body track and six wingbeat cycles'
    with encoder(dest / 'Flight-analysis.mp4', (tw, th), title) as stream:
        for i, a in enumerate(frames()):
            im = Image.fromarray(a).point(levels.tolist())
            stab = crop_frame(i, a)
            if i == 2169:
                panel(i, im, stab, True).save(dest / 'Overview.png')
            stream.write(panel(i, im, stab).tobytes())
