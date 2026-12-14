"""Build the offline interactive report and export per-stroke estimates."""
import base64
import csv
import json
from pathlib import Path

from extract import dest
from results import I, clipped, gaps
from scalemetrics import phases, uu, ll, ok, anchor, avgSize


def build_report():
    templates = Path(__file__).resolve().parent
    data = {
        "phases": phases,
        "clip": gaps(clipped).tolist(),
        "ok": gaps(ok).tolist(),
        "reference": anchor,
        "v": [[round(uu[i], 3), -round(ll[i], 3)] if ok[i] else None for i in I],
    }
    preview = base64.b64encode(Path("preview.mp4").read_bytes()).decode("ascii")
    script = (templates / "motion.js").read_text(encoding="utf8")
    page = (templates / "motion.html").read_text(encoding="utf8")
    page = (page.replace("@@MOVIE@@", preview)
                .replace("@@DATA@@", json.dumps(data, separators=(",", ":"), allow_nan=False))
                .replace("@@SCRIPT@@", script))
    (dest / "Wing-motion.html").write_text(page, encoding="utf8")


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
