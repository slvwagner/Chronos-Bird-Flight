"""Build the portable report from the public studies, without the raw footage."""
import base64
import csv
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent


def make_preview(root, output):
    """Tile the original study panels so one decoder keeps all views in sync."""
    layout = (
        "[0:v]scale=512:432:flags=lanczos,setsar=1[a];"
        "[1:v]crop=768:614:40:152,scale=540:432:flags=lanczos,setsar=1[b];"
        "[2:v]crop=848:400:712:134,scale=512:242:flags=lanczos,setsar=1[c];"
        "[a][b][c]xstack=inputs=3:layout=0_0|512_0|0_432:fill=black:shortest=1[out]"
    )
    subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin",
        "-i", root / "Stabilized.mp4", "-i", root / "Flight-analysis.mp4",
        "-i", root / "03-tail/Tail-motion.mp4", "-filter_complex", layout,
        "-map", "[out]", "-an", "-c:v", "libx264", "-crf", "22",
        "-preset", "veryfast", "-g", "30", "-movflags", "+faststart", output,
    ], check=True)


def rows(path):
    with path.open(newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def optional(value):
    return float(value) if value else None


def add_measurements(root, data):
    """Keep independent gaps for wings, center position, tail height and tilt."""
    profiles = rows(root / "03-tail/Tail-frames.csv")
    positions = rows(root / "Trajectory.csv")
    if len(profiles) != len(positions) or len(profiles) != len(data["v"]):
        raise ValueError("Different frame counts in the source studies")
    data["tail"], data["center"] = [], []
    for i, (profile, pos) in enumerate(zip(profiles, positions)):
        if any(int(r["frame_zero_based"]) != i for r in (profile, pos)):
            raise ValueError(f"Out-of-order samples at frame {i}")
        data["tail"].append([
            optional(profile["tail_profile_px"]),
            optional(profile["tail_tilt_deg_tip_up_positive"]),
        ])
        data["center"].append([
            optional(pos["body_x_px"]), optional(pos["body_y_px"]), pos["tracking"],
        ])
    data["midpoints"] = [
        int(row["midpoint_frame"])
        for row in rows(root / "03-tail/Downstroke-comparison.csv")
    ]


def build_page(root, data, preview):
    add_measurements(root, data)
    template = (HERE / "motion.html").read_text(encoding="utf8")
    script = (HERE / "motion.js").read_text(encoding="utf8")
    movie = base64.b64encode(preview.read_bytes()).decode("ascii")
    page = (template.replace("@@MOVIE@@", movie)
            .replace("@@DATA@@", json.dumps(data, allow_nan=False, separators=(",", ":")))
            .replace("@@SCRIPT@@", script))
    return page.encode("utf8")


def archived_wings(root):
    """Read the measured curves stored in the v2 report without executing JS."""
    archive = (root / "Wing-motion-v2.html").read_text(encoding="utf8")
    data, _ = json.JSONDecoder().raw_decode(archive.split(",D=", 1)[1])
    data["reference"] = 228  # bill-to-tail scale in the v2 study
    return data


def save_viewer(root, page):
    """Keep the shareable download identical to the standalone page."""
    (root / "Wing-motion.html").write_bytes(page)
    with ZipFile(root / "Flight-viewer.zip", "w") as bundle:
        bundle.writestr(ZipInfo("Wing-motion.html"), page, compress_type=ZIP_DEFLATED)


def build_report(root, data):
    with TemporaryDirectory(prefix="bird-report-") as folder:
        preview = Path(folder) / "preview.mp4"
        make_preview(root, preview)
        save_viewer(root, build_page(root, data, preview))


if __name__ == "__main__":
    project = HERE.parent
    build_report(project, archived_wings(project))
