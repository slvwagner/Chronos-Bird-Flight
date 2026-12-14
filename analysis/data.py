"""Describe the region and landmarks supporting each body position."""
from results import visible, ready, clipped, both


def state(i):
    if not visible[i]:
        return 'no_detection'
    if not ready[i]:
        return 'partial_no_center'
    if clipped[i]:
        return 'edge_clipped'
    if 2302 <= i <= 2326:
        return 'tail_x_interpolated'
    if both[i]:
        return 'bill_and_tail'
    return 'tail_estimate'
