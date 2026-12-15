"""Compare the tail across four consecutive downstroke midpoints."""
from timing import CAPTURE_FPS, PLAYBACK_FPS, capture_ms
from PIL import Image, ImageDraw

from flighttail import mid, raw, width, ctop, cbot, angle, resolved, out
from panel import sample, label, DARK, MINT, WHITE, GOLD, SOFT, RULE
from render import levels
from results import T, B, y


w, h = (1820, 1130)
card = Image.new('RGB', (w, h), DARK)
cg = ImageDraw.Draw(card)
label(cg, 47, 35, f'CHRONOS 1.4     /     1280 × 1024     /     {CAPTURE_FPS:,} FPS     /     TAIL STUDY     /     03', 18, MINT, 'b')
label(cg, 45, 91, 'The tail narrows as the wings overlap', 47, WHITE, 'b')
label(cg, 46, 148, 'Four consecutive wingbeats, each shown halfway between the raised and lowered positions. The magnification is fixed across each row.', 23, SOFT)
for j, i in enumerate(mid[:4]):
    left = 46 + j * 438
    label(cg, left, 211, 'Downstroke ' + str(j + 1), 24, WHITE, 'b')
    label(cg, left + 414, 211, f'{capture_ms(i):.1f} ms   /   {i / PLAYBACK_FPS:.2f} s', 18, SOFT, 'm', 'rm')
    im, stab = sample(i)
    crop = stab.crop((108, 104, 404, 328)).resize((414, 314), Image.Resampling.LANCZOS)
    card.paste(crop, (left, 240))
    # Bracket showing total visible top-to-bottom extent
    lo = 240 + (112 + T[i] - y[i]) * 314 / 224
    hi = 240 + (112 + B[i] - 1 - y[i]) * 314 / 224
    cx = left + 20
    cg.line((cx, lo, cx, hi), DARK, 3)
    for r in (lo, hi):
        cg.line((cx - 5, r, cx + 5, r), DARK, 3)
    label(cg, left, 587, 'Silhouette height', 21, SOFT)
    label(cg, left + 414, 587, f'{B[i] - T[i]} px', 24, WHITE, 'b', 'rm')
    # 4.5x magnification with 92 x 48 source pixels
    img = Image.fromarray(raw[i, 21:69, 12:104]).point(levels.tolist()).resize((414, 216), Image.Resampling.BICUBIC)
    card.paste(img, (left, 631))
    center = (ctop[i] + cbot[i]) / 2
    cx = left + (12 + 24 + 0.5) * 4.5
    lo = 631 + (24.5 + center - width[i] / 2) * 4.5
    hi = lo + width[i] * 4.5
    for col, k in [(DARK, 6), (GOLD, 3)]:
        cg.line((cx, lo, cx, hi), col, k)
        for r in (lo, hi):
            cg.line((cx - 8, r, cx + 8, r), col, k)
    label(cg, left, 878, 'Tail height', 21, SOFT)
    label(cg, left + 414, 878, f'{width[i]:.1f} px', 25, GOLD, 'b', 'rm')
    label(cg, left, 923, 'Tip tilt', 21, SOFT)
    label(cg, left + 414, 923, f'{angle[i]:+.1f}°' if resolved[i] else 'Too thin', 23, MINT if resolved[i] else SOFT, 'b', 'rm')
cg.line((46, 969, w - 46, 969), RULE, 2)
label(cg, 46, 1012, 'The first two dips repeat during the downstroke. The narrower tail later in the clip may reflect body rotation, feather movement, or both.', 22, WHITE)
label(cg, 46, 1055, 'Times show capture (ms) and playback (s). Heights use original pixels. Tilt is measured relative to the projected bill–tail line, with negative values for a lower tip.', 21, SOFT)
card.save(out / 'Tail-comparison.png')
