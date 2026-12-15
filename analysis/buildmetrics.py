"""Build the offline interactive report and export per-stroke estimates."""

import csv
from report import build_report as render_page, head_study
from extract import dest
from timing import capture_ms, speed_m_s
from scalemetrics import phases, anchor, avgSize


def build_report():
    render_page(dest, head_study(dest))


def export_strokes():
    scale = avgSize / anchor
    with (dest / "Stroke-measurements.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([
            "cycle", "phase", "start_frame", "end_frame", "duration_ms_at_1069fps",
            "vertical_sweep_px", "estimated_cm_at_47.5cm_body_length",
            "estimated_mean_vertical_m_per_s", "clipped_cycle",
        ])
        for phase in phases:
            sweep = phase["sweep"]
            measurements = ["", "", ""]
            if sweep is not None:
                measurements = [
                    round(sweep, 2),
                    round(sweep * scale, 2),
                    round(speed_m_s(sweep * scale, phase["frames"]), 3),
                ]
            writer.writerow([
                phase["cycle"], phase["phase"], phase["start"], phase["end"],
                f'{capture_ms(phase["frames"]):.3f}', *measurements, int(not phase["complete"]),
            ])


if __name__ == "__main__":
    build_report()
    export_strokes()
