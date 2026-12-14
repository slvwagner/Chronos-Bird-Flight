"""Build the offline interactive report and export per-stroke estimates."""

import csv
from report import build_report as render_page
from extract import dest
from results import I, clipped, gaps
from scalemetrics import phases, uu, ll, ok, anchor, avgSize


def build_report():
    data = {
        "phases": phases,
        "clip": gaps(clipped).tolist(),
        "ok": gaps(ok).tolist(),
        "reference": anchor,
        "v": [[round(uu[i], 3), -round(ll[i], 3)] if ok[i] else None for i in I],
    }

    render_page(dest, data)


def export_strokes():
    scale = avgSize / anchor
    with (dest / "Stroke-measurements.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "cycle", "phase", "start_frame", "end_frame", "duration_ms_at_1000fps",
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
                    round(sweep * scale * 10 / phase["frames"], 3),
                ]
            writer.writerow([
                phase["cycle"], phase["phase"], phase["start"], phase["end"],
                phase["frames"], *measurements, int(not phase["complete"]),
            ])


if __name__ == "__main__":
    build_report()
    export_strokes()
