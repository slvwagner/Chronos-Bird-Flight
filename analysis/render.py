"""Stabilize this clip about its tracked body reference using translation only."""
from contextlib import contextmanager
import subprocess as sp

from PIL import Image
import numpy as np

from extract import frames, dest
from timing import PLAYBACK_FPS
from results import x, y, rec, filtersig


W, H = 512, 432
levels = np.interp(
    np.arange(256),
    [0, 20, 32, 48, 75, 111, 142, 195, 255],
    [0, 6, 15, 53, 113, 175, 218, 247, 255],
).round().astype(np.uint8)
bg = filtersig(np.array([r[0] for r in rec]), 10)


def crop_frame(i, im):
    """Sample a centered crop at subpixel precision, retaining its orientation."""
    x0, y0 = x[i] - W / 2, y[i] - H / 2
    u, v = int(np.floor(x0)), int(np.floor(y0))
    block = Image.fromarray(im).crop((u - 3, v - 3, u + W + 3, v + H + 3))
    # Distinguish out-of-frame padding from the sky without a black border.
    lut = levels.copy()
    lut[0] = max(0, int(levels[round(bg[i])]) - 22)
    return block.point(lut.tolist()).transform(
        (W, H), Image.Transform.AFFINE,
        (1, 0, 3 + x0 - u, 0, 1, 3 + y0 - v), Image.Resampling.BICUBIC,
    )


@contextmanager
def encoder(path, size, title, *, gray=False, crf=17, gop=60):
    """Stream Pillow frames to FFmpeg without caching uncompressed video."""
    options = (
        ['-vf', 'scale=1024:864:flags=lanczos:out_range=tv,format=yuv420p']
        if gray else
        ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    )
    args = [
        'ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo',
        '-pixel_format', 'gray' if gray else 'rgb24',
        '-video_size', f'{size[0]}x{size[1]}', '-framerate', str(PLAYBACK_FPS), '-i', 'pipe:0',
        *options, '-c:v', 'libx264', '-threads', '6' if gray else '8',
        '-preset', 'fast' if gray else 'veryfast', '-crf', str(crf), '-g', str(gop),
        '-movflags', '+faststart', '-metadata', 'title=' + title, str(path),
    ]
    with sp.Popen(args, stdin=sp.PIPE) as process:
        yield process.stdin
    if process.returncode:
        raise sp.CalledProcessError(process.returncode, args)


if __name__ == '__main__':
    title = 'Bird flight | Stabilized slow motion | 60 fps playback'
    with encoder(dest / 'Stabilized.mp4', (W, H), title, gray=True, crf=16, gop=30) as stream:
        for i, im in enumerate(frames()):
            stream.write(crop_frame(i, im).tobytes())
