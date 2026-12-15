"""Export camera coordinates and timing for the confirmed Chronos recording."""
import csv

from data import state
from extract import dest
from results import I, x, y, L, T, R, B, clipped, upper, lower, pp, ready, visible
from timing import PLAYBACK_FPS, WIDTH, HEIGHT, capture_ms, hz


def export():
    with (dest / "Trajectory.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([
            "frame_zero_based", "playback_s", "time_ms_at_1069fps", "body_x_px", "body_y_px",
            "tracking", "touches_right_edge", "touches_bottom_edge", "silhouette_left_px",
            "silhouette_top_px", "silhouette_right_px", "silhouette_bottom_px",
            "upper_extent_px", "lower_extent_px", "raised_wing_peak",
        ])
        for i in I:
            body = [f"{x[i]:.2f}", f"{y[i]:.2f}"] if ready[i] else ["", ""]
            bounds = [L[i], T[i], R[i] - 1, B[i] - 1] if visible[i] else [""] * 4
            reach = [f"{upper[i]:.2f}", f"{lower[i] - 1:.2f}"] if ready[i] else ["", ""]
            writer.writerow([
                i, f"{i / PLAYBACK_FPS:.6f}", f"{capture_ms(i):.3f}", *body, state(i),
                int(R[i] == WIDTH), int(B[i] == HEIGHT), *bounds, *reach, int(i in pp),
            ])
    with (dest / "Wingbeats.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([
            "cycle", "start_frame", "end_frame", "start_playback_s", "end_playback_s",
            "duration_frames", "duration_ms_at_1069fps", "frequency_hz_at_1069fps",
            "any_edge_clipping", "start_peak_clipped", "end_peak_clipped",
        ])
        for cycle, (a, b) in enumerate(zip(pp, pp[1:]), 1):
            writer.writerow([
                cycle, a, b, f"{a / PLAYBACK_FPS:.6f}", f"{b / PLAYBACK_FPS:.6f}",
                b - a, f"{capture_ms(b - a):.3f}", f"{hz(b - a):.5f}",
                int(any(clipped[a:b + 1])), int(clipped[a]), int(clipped[b]),
            ])


if __name__ == "__main__":
    export()
