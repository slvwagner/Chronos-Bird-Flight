"""Rebuild all three studies with the original camera recording."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from timing import CAPTURE_FPS, PLAYBACK_FPS


HERE = Path(__file__).resolve().parent
SOURCE_SHA256 = "9c2208adbf7428f6af4489728c46cd7e9f4cefcacf25b04b92fde71727c553dc"


def rebuild(source, output):
    # Frame selections and template positions are specific to this recording.
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SOURCE_SHA256:
            raise SystemExit("This analysis requires the original Chronos recording.")
    if not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg with the libx264 encoder is required on PATH.")
    output.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, FLIGHT_SOURCE=str(source), FLIGHT_OUTPUT=str(output))

    with TemporaryDirectory(prefix="chronos-") as cache:
        def run(name):
            print(f"Running {name}", flush=True)
            subprocess.run(
                [sys.executable, "-B", HERE / name], cwd=cache, env=env, check=True
            )

        def natural_speed(clip, target):
            filters = f"settb=1/{CAPTURE_FPS},setpts=N,fps={PLAYBACK_FPS}:round=near,format=yuv420p"
            subprocess.run(
                [
                    "ffmpeg", "-nostdin", "-loglevel", "error",
                    "-i", output / clip, "-vf", filters,
                    "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                    "-movflags", "+faststart", "-metadata",
                    f"title=Bird flight | Natural speed | {CAPTURE_FPS} fps capture",
                    output / target,
                ],
                cwd=cache, check=True,
            )

        for script in ("extract.py", "detect.py", "export.py", "tailraw.py", "flighttail.py"):
            run(script)
        run("head_motion.py")
        run("head_video.py")
        run("render.py")
        natural_speed("Stabilized.mp4", f"Real-time-{CAPTURE_FPS}fps.mp4")
        natural_speed("05-head/Head-stabilized.mp4", "05-head/Head-real-time.mp4")
        for script in ("tailplate.py", "panel.py", "motionvideo.py", "tailfilm.py", "buildmetrics.py"):
            run(script)

    for name in ("Flight-notes.md", "Flight-library.html", "Wing-motion-v2.html", "Flight-library-v3.html",
                 "Wing-motion-v4.html", "Flight-library-v4.html", "Flight-viewer-v4.zip"):
        shutil.copyfile(HERE.parent / name, output / name)
    print("Open", output / "Flight-library.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original camera MP4")
    parser.add_argument("--output", type=Path, default=Path("rebuilt"),
                        help="New directory for the results (default: rebuilt)")
    args = parser.parse_args()
    rebuild(args.source.resolve(), args.output.resolve())
