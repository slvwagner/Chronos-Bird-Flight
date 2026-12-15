"""Extract luma and cache silhouette bounds for the 2,559-frame recording."""

import os
from pathlib import Path
import subprocess as sp

import numpy as np

from timing import WIDTH, HEIGHT


source = os.environ["FLIGHT_SOURCE"]
dest = Path(os.environ["FLIGHT_OUTPUT"])
dest.mkdir(parents=True, exist_ok=True)
FRAME_COUNT = 2559


def frames():
    """Decode each original luma plane once, with no colour-range conversion."""
    command = [
        "ffmpeg", "-v", "error", "-nostdin", "-i", source,
        "-vf", "extractplanes=y", "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
    ]
    with sp.Popen(command, stdout=sp.PIPE) as process:
        for i in range(FRAME_COUNT):
            data = process.stdout.read(WIDTH * HEIGHT)
            if len(data) != WIDTH * HEIGHT:
                raise ValueError(f"Incomplete luma frame {i}. Check the source clip.")
            yield np.frombuffer(data, np.uint8).reshape(HEIGHT, WIDTH)
        if process.stdout.read(1):
            raise ValueError("Source contains more than 2,559 frames.")
        if process.wait() != 0:
            raise RuntimeError("FFmpeg could not finish decoding the source clip.")


def extract():
    # Store the variable-sized patches as consecutive bytes and fixed-width
    # metadata in NumPy format. No Python object deserialization is needed.
    records = []
    with open("patches.bin", "wb") as patches:
        for image in frames():
            background = np.median(image[::22, ::22])
            cut = round(0.685 * background)
            mask = image < cut
            cols = np.flatnonzero(mask.any(axis=0))
            rows = np.flatnonzero(mask.any(axis=1))
            if cols.size:
                left, right = cols[0], cols[-1] + 1
                top, bottom = rows[0], rows[-1] + 1
                patches.write(image[top:bottom, left:right].tobytes())
            else:
                left = right = top = bottom = 0
            records.append((background, cut, left, top, right, bottom))
    np.save("bounds.npy", records, allow_pickle=False)


if __name__ == "__main__":
    extract()
