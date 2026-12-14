"""Locate the bill with a clip-specific normalized correlation template."""

import numpy as np

from extract import WIDTH
from look import rec


def filtersig(a, sig=4):
    """Gaussian smoothing with repeated endpoints."""
    n = int(3.5 * sig)
    t = np.arange(-n, n + 1)
    g = np.exp(-0.5 * (t / sig) ** 2)
    return np.convolve(np.pad(a, n, mode="edge"), g / g.sum(), mode="valid")


def window_sums(a):
    """Sum over each 36 × 44 template-sized window."""
    z = np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return z[36:, 44:] - z[:-36, 44:] - z[36:, :-44] + z[:-36, :-44]


def match_holes():
    # The bright opening by the bill is recognizable in these eight views.
    examples = []
    for i in [120, 300, 560, 980, 1700, 1840, 2100, 2430]:
        bg, cut, _, _, _, _, patch = rec[i]
        rows = np.flatnonzero(patch[:, -14] < cut)
        v = (rows[-1] + rows[0]) // 2
        sample = np.full((36, 44), bg)
        top, bottom = max(0, v - 18), min(patch.shape[0], v + 18)
        sample[top - v + 18:bottom - v + 18, :40] = patch[top:bottom, -40:]
        examples.append(np.clip((bg - sample) / (bg - 44), 0, 1))

    template = np.mean(examples, axis=0)
    template -= template.mean()
    shape = (256, 160)
    spectrum = np.fft.rfft2(template, s=shape, axes=(-2, -1)).conj()
    rows = []
    for bg, _, left, top, right, _, patch in rec:
        span = right - left
        if patch is None or span < 110 or (right == WIDTH and span < 180):
            rows.append([np.nan, np.nan, 0])
            continue
        data = np.clip((bg - patch[:, -107:].astype(float)) / (bg - 44), 0., 1.)
        a = np.pad(data, ((20, 20), (0, 14)))
        variance = window_sums(a * a) - window_sums(a) ** 2 / template.size
        norm = np.sqrt(np.maximum(1., variance) * np.sum(template * template))
        product = np.fft.rfft2(a, s=shape, axes=(-2, -1)) * spectrum
        values = np.fft.irfft2(product, s=shape, axes=(-2, -1))
        cc = values[:norm.shape[0], :norm.shape[1]] / norm
        v, u = np.unravel_index(np.argmax(cc), cc.shape)
        rows.append([right - 107 + u + 40, top + v - 20 + 18, cc[v, u]])
    return np.array(rows)


if __name__ == "__main__":
    np.save("head.npy", match_holes(), allow_pickle=False)
