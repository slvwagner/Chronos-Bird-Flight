"""Build the portable report from the public studies, without the raw footage."""
import base64
import csv
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from timing import CAPTURE_FPS, PLAYBACK_FPS, WIDTH, HEIGHT


HERE = Path(__file__).resolve().parent


def make_preview(root, output):
    """Tile the original study panels so one decoder keeps all views in sync."""
    layout = (
        "[0:v]scale=512:432:flags=lanczos,setsar=1[a];"
        "[1:v]scale=540:432:flags=lanczos,setsar=1[b];"
        "[2:v]crop=848:400:712:134,scale=512:242:flags=lanczos,setsar=1[c];"
        "[a][b][c]xstack=inputs=3:layout=0_0|512_0|0_432:fill=black:shortest=1[out]"
    )
    subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin",
        "-i", root / "05-head/Head-stabilized.mp4", "-i", root / "05-head/Head-camera.mp4",
        "-i", root / "03-tail/Tail-motion.mp4", "-filter_complex", layout,
        "-map", "[out]", "-an", "-c:v", "libx264", "-crf", "22",
        "-preset", "veryfast", "-g", "30", "-movflags", "+faststart", output,
    ], check=True)


def rows(path):
    with path.open(newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def optional(value):
    return float(value) if value else None


def intervals(mask):
    start = None
    for i, keep in enumerate([*mask, False]):
        if keep and start is None:
            start = i
        if not keep and start is not None:
            yield [start, i]
            start = None


def head_study(root):
    """Use independent landmarks. Only the timing markers carry over from v1."""
    profiles = rows(root / "03-tail/Tail-frames.csv")
    positions = rows(root / "05-head/Head-frames.csv")
    beats = rows(root / "03-tail/Downstroke-comparison.csv")
    if len(profiles) != len(positions) or len(positions) != 2559:
        raise ValueError("Different frame counts in the source studies")
    data = {"captureFps": CAPTURE_FPS, "playbackFps": PLAYBACK_FPS,
            "width": WIDTH, "height": HEIGHT, "reference": 228, "tail": [], "center": [], "rear": [], "rearX": [], "v": [],
            "phases": [], "lifts": [], "midpoints": [int(b["midpoint_frame"]) for b in beats]}
    for i, (profile, pos) in enumerate(zip(profiles, positions)):
        if any(int(r["frame_zero_based"]) != i for r in (profile, pos)):
            raise ValueError(f"Out-of-order samples at frame {i}")
        data["tail"].append([optional(profile["tail_profile_px"]),
                             optional(profile["tail_tilt_deg_tip_up_positive"])])
        data["center"].append([optional(pos["head_x_px"]), optional(pos["head_y_px"]),
                               pos["head_tracking"]])
        data["rear"].append(optional(pos["rear_above_head_px"]))
        data["rearX"].append(optional(pos["rear_dx_px"]))
        hi = optional(pos["upper_edge_above_head_px"])
        lo = optional(pos["lower_edge_above_head_px"])
        data["v"].append([hi, lo] if hi is not None and lo is not None else None)
    data["clip"] = list(intervals([r["bird_edge_clipped"] == "1" for r in profiles]))
    data["ok"] = list(intervals([v is not None for v in data["v"]]))
    for j, (beat, nxt) in enumerate(zip(beats, beats[1:]), 1):
        a, b = int(beat["raised_frame"]), int(beat["lowered_frame"])
        end = int(nxt["raised_frame"])
        complete = all(v is not None for v in data["v"][a:end+1])
        for start, stop, which, name in [(a,b,0,"down"), (b,end,1,"up")]:
            sweep = None
            if complete:
                sweep = abs(data["v"][stop][1-which] - data["v"][start][which])
            data["phases"].append(dict(cycle=j, phase=name, start=start, end=stop,
                                       frames=stop-start, sweep=sweep, complete=complete))
        section = data["rear"][a:b+1]
        if all(value is not None for value in section):
            peak = max(section)
            data["lifts"].append([a, a + section.index(peak), round(peak-section[0], 3)])
    return data


def build_page(root, data, preview):
    template = (HERE / "motion.html").read_text(encoding="utf8")
    script = (HERE / "motion.js").read_text(encoding="utf8")
    movie = base64.b64encode(preview.read_bytes()).decode("ascii")
    page = (template.replace("@@MOVIE@@", movie)
            .replace("@@DATA@@", json.dumps(data, allow_nan=False, separators=(",", ":")))
            .replace("@@SCRIPT@@", script))
    return page.encode("utf8")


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
    build_report(project, head_study(project))
