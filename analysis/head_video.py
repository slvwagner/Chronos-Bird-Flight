"""Render an independent head lock and a reduced, annotated camera view."""
import numpy as np
from PIL import Image, ImageDraw

from extract import frames
from head_motion import folder, head_x, head_y, tracked
from panel import font
from render import bg, levels, encoder
from track import gaps


def framing(values):
    """Only the crop interpolates during occlusion. No extrapolated CSV values."""
    guide = values.copy()
    for a, b in gaps(~tracked):
        if a == 0:
            guide[:b] = guide[b]
        elif b == len(guide):
            guide[a:] = guide[a-1]
        else:
            # Cubic interpolation joins the velocity on each side of an overlap.
            dt = b-a+1
            t = np.arange(1, dt) / dt
            v0 = (guide[a-1] - guide[a-13]) / 12
            v1 = (guide[b+12] - guide[b]) / 12
            guide[a:b] = ((1-3*t*t+2*t**3)*guide[a-1] + (3*t*t-2*t**3)*guide[b]
                          + dt*(t*(1-t)**2*v0 - t*t*(1-t)*v1))
    return guide


# At the right edge, keep the last portion of the bird in the crop.
x_view = np.minimum(framing(head_x), 1280)
y_view = framing(head_y)


def head_crop(i, frame):
    left, top = x_view[i]-256, y_view[i]-216
    x, y = int(np.floor(left)), int(np.floor(top))
    crop = frame.crop((x-3, y-3, x+515, y+435))
    lut = levels.copy()
    lut[0] = int(levels[round(bg[i])])-22
    crop = crop.point(lut.tolist()).transform(
        (512,432), Image.Transform.AFFINE, (1,0,3+left-x,0,1,3+top-y),
        Image.Resampling.BICUBIC,
    )
    if not tracked[i]:
        draw = ImageDraw.Draw(crop)
        msg = "HEAD NOT TRACKED   /   CONTEXT ONLY"
        draw.rounded_rectangle((12,398,273,423), radius=4, fill=35)
        draw.text((22,410), msg, font=font(12,"b"), fill=240, anchor="lm")
    return crop


def camera_frame(i, frame):
    small = frame.resize((640,512),Image.Resampling.BILINEAR).point(levels.tolist())
    view = small.convert("RGB")
    pen = ImageDraw.Draw(view)
    for a,b in gaps(tracked[:i+1]):
        points = list(zip(np.rint(head_x[a:b]/2).astype(int),
                          np.rint(head_y[a:b]/2).astype(int)))
        if len(points) > 1:
            pen.line(points, "#144258", 3)
            pen.line(points, "#52c8bf", 1)
    if tracked[i]:
        u,v = head_x[i]/2,head_y[i]/2
        pen.ellipse((u-6,v-6,u+6,v+6),outline="#192e43",width=3)
        pen.ellipse((u-5,v-5,u+5,v+5),outline="#9affe1",width=2)
    return view


if __name__ == "__main__":
    with encoder(folder/"Head-stabilized.mp4",(512,432),
                 "Bird flight | Head lock | 60 fps",gray=True,crf=18,gop=30) as lock, \
         encoder(folder/"Head-camera.mp4",(640,512),
                 "Bird flight | Head track in camera coordinates",crf=20,gop=30) as camera:
        for i, source in enumerate(frames()):
            original = Image.fromarray(source)
            lock.write(head_crop(i,original).tobytes())
            camera.write(camera_frame(i,original).tobytes())
