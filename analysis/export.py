"""Export image coordinates and timing at both candidate acquisition rates."""
import csv
from data import state
from extract import dest
from results import I, x, y, L, T, R, B, clipped, upper, lower, pp, ready, visible


def export():
    with (dest / 'Trajectory.csv').open('w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['frame_zero_based', 'playback_s', 'time_ms_at_1000fps', 'time_ms_at_1069fps', 'body_x_px', 'body_y_px', 'tracking', 'touches_right_edge', 'touches_bottom_edge', 'silhouette_left_px', 'silhouette_top_px', 'silhouette_right_px', 'silhouette_bottom_px', 'upper_extent_px', 'lower_extent_px', 'raised_wing_peak'])
        for i in I:
            w.writerow([i, f'{i / 60:.6f}', i, f'{i / 1.069:.3f}'] + ([f'{x[i]:.2f}', f'{y[i]:.2f}'] if ready[i] else ['', '']) + [state(i), int(R[i] == 1280), int(B[i] == 1024)] + ([L[i], T[i], R[i] - 1, B[i] - 1] if visible[i] else [''] * 4) + ([f'{upper[i]:.2f}', f'{lower[i] - 1:.2f}'] if ready[i] else ['', '']) + [int(i in pp)])
    with (dest / 'Wingbeats.csv').open('w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['cycle', 'start_frame', 'end_frame', 'start_playback_s', 'end_playback_s', 'duration_frames', 'duration_ms_at_1000fps', 'frequency_hz_at_1000fps', 'duration_ms_at_1069fps', 'frequency_hz_at_1069fps', 'any_edge_clipping', 'start_peak_clipped', 'end_peak_clipped'])
        for j, (a, b) in enumerate(zip(pp, pp[1:]), 1):
            w.writerow([j, a, b, f'{a / 60:.6f}', f'{b / 60:.6f}', b - a, b - a, f'{1000 / (b - a):.5f}', f'{(b - a) / 1.069:.3f}', f'{1069 / (b - a):.5f}', int(any(clipped[a:b + 1])), int(clipped[a]), int(clipped[b])])
if __name__ == '__main__':
    export()
