"""Cache original pixels around each predicted tail tip."""

import numpy as np
from PIL import Image

from extract import frames
from results import N, tx, ty


def readtail():
    raw = np.zeros((N, 90, 132), np.uint8)
    for i, frame in enumerate(frames()):
        if np.isfinite(tx[i]):
            # The predicted tip is at column 24, row 45.
            left = int(tx[i] - 24)
            top = round(ty[i]) - 45
            patch = Image.fromarray(frame).crop((left, top, left + 132, top + 90))
            raw[i] = np.asarray(patch)
    np.save("tailraw.npy", raw, allow_pickle=False)


if __name__ == "__main__":
    readtail()
