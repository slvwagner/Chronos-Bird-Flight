"""Load cached silhouette bounds and cropped luma planes."""

import numpy as np


def read_patches():
    with open("patches.bin", "rb") as stream:
        for row in np.load("bounds.npy", allow_pickle=False):
            cut, left, top, right, bottom = map(int, row[1:])
            size = (right - left) * (bottom - top)
            patch = None
            if size:
                patch = np.frombuffer(stream.read(size), np.uint8)
                patch = patch.reshape(bottom - top, right - left)
            yield row[0], cut, left, top, right, bottom, patch


rec = list(read_patches())
