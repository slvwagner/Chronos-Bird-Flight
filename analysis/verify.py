"""Verify the offline collection and the timing data using only Python."""

import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

from report import head_study


ROOT = Path(__file__).resolve().parent.parent


def read_table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    checks = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    for row in checks:
        digest, name = row.split("  ", 1)
        with (ROOT / name).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != actual:
            raise ValueError(f"Checksum mismatch for {name}")
    print(f"Verified {len(checks)} study files.")

    viewer = (ROOT / "Wing-motion.html").read_bytes()
    with ZipFile(ROOT / "Flight-viewer.zip") as bundle:
        if bundle.namelist() != ["Wing-motion.html"] or bundle.read("Wing-motion.html") != viewer:
            raise ValueError("Standalone ZIP differs from the viewer.")
    embedded = viewer.split(b'id="measurements">', 1)[1].split(b"</script>", 1)[0]
    data = json.loads(embedded)
    expected = head_study(ROOT)
    if data != expected:
        raise ValueError("Viewer data differ from the frame tables or archived wing measurements.")
    if data["tail"][1500][0] is None or data["v"][1500] is not None:
        raise ValueError("The clipped wing frame should retain its tail height.")
    if data["tail"][2020][0] is not None or data["v"][2020] is None:
        raise ValueError("A missing tail observation must not hide the wings.")
    if any((x is None) != (y is None) for x, y, _ in data["center"]):
        raise ValueError("Incomplete head coordinates")
    if sum(x is not None for x, _, _ in data["center"]) != 1945:
        raise ValueError("Unexpected head coverage")
    for row, position, wing, rear in zip(read_table("05-head/Head-frames.csv"),
                                          data["center"], data["v"], data["rear"]):
        if position[0] is None and (wing is not None or rear is not None):
            raise ValueError("Measurements leaked into a gap in head tracking")
        if row["head_tracking"] in ("frame_edge", "occluded") and position[0] is not None:
            raise ValueError("An interpolated crop was counted as a measured position")
    if [sample[1] for sample in data["lifts"]] != [207, 558, 912]:
        raise ValueError("Unexpected timing of rear motion relative to the head")
    first = data["center"][250]
    if abs(first[0] - 745.869) > 0.01 or abs(first[1] - 519.741) > 0.01:
        raise ValueError("Unexpected head reference in frame 250")
    if abs(data["v"][250][0] - 39.868) > 0.01:
        raise ValueError("Wing trace must use the head reference")
    if [p["complete"] for p in data["phases"]] != [True]*6 + [False]*6:
        raise ValueError("Expected continuous head and wing coverage for cycles 1–3")
    print("Verified synchronized measurements, head tracking and visibility gaps.")

    trajectory = read_table("Trajectory.csv")
    tail = read_table("03-tail/Tail-frames.csv")
    beats = read_table("Wingbeats.csv")
    if len(trajectory) != 2559 or len(tail) != len(trajectory):
        raise ValueError("The two frame tables must cover all 2,559 frames.")
    for i, (bird, profile) in enumerate(zip(trajectory, tail)):
        for row in (bird, profile):
            if int(row["frame_zero_based"]) != i or abs(float(row["playback_s"]) - i/60) > 1e-6:
                raise ValueError(f"Timing mismatch at frame {i}")
        if profile["tail_tilt_deg_tip_up_positive"] and (
            int(profile["bird_edge_clipped"]) or float(profile["tail_profile_px"]) < 6
        ):
            raise ValueError(f"Unreliable tilt at frame {i}")

    peaks = [i for i, row in enumerate(trajectory) if int(row["raised_wing_peak"])]
    intervals = [(int(row["start_frame"]), int(row["end_frame"])) for row in beats]
    if len(intervals) != 6 or intervals != list(zip(peaks, peaks[1:])):
        raise ValueError("Wingbeat intervals disagree with the frame table.")
    print(f"Measured {len(intervals)} cycles across {peaks[-1] - peaks[0]} frame intervals.")
    for rate in (1000, 1069):
        frequency = rate * len(intervals) / (peaks[-1] - peaks[0])
        print(f"{rate:,} fps capture gives {frequency:.2f} Hz.")


if __name__ == "__main__":
    verify()
