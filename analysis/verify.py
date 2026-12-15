"""Verify the offline collection and the timing data using only Python."""

import csv
import hashlib
import json
from math import isclose
from pathlib import Path
from zipfile import ZipFile

from report import head_study
from timing import CAPTURE_FPS, PLAYBACK_FPS, WIDTH, HEIGHT, capture_ms, hz, speed_m_s


ROOT = Path(__file__).resolve().parent.parent


def read_table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        for key in reader.fieldnames or []:
            if key.endswith("fps") and not key.endswith(f"_at_{CAPTURE_FPS}fps"):
                raise ValueError(f"Unexpected capture rate in {name} column {key}")
        return list(reader)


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
    if (data["captureFps"], data["playbackFps"], data["width"], data["height"]) != (
            CAPTURE_FPS, PLAYBACK_FPS, WIDTH, HEIGHT):
        raise ValueError("Viewer timing or resolution disagrees with camera settings.")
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

    verify_timing()


def check_number(row, key, expected, tolerance=0.0005):
    """Match the precision stored by the CSV writer, including rounding."""
    if not isclose(float(row[key]), expected, abs_tol=tolerance, rel_tol=0):
        raise ValueError(f"{key} expected {expected}, found {row[key]}")


def verify_timing():
    if (CAPTURE_FPS, PLAYBACK_FPS, WIDTH, HEIGHT) != (1069, 60, 1280, 1024):
        raise ValueError("Unexpected camera configuration for the Chronos recording.")
    if (capture_ms(CAPTURE_FPS), hz(CAPTURE_FPS), speed_m_s(100, CAPTURE_FPS)) != (1000, 1, 1):
        raise ValueError("Timing conversions do not match one second of capture.")

    trajectory = read_table("Trajectory.csv")
    tail = read_table("03-tail/Tail-frames.csv")
    head = read_table("05-head/Head-frames.csv")
    beats = read_table("Wingbeats.csv")
    strokes = read_table("Stroke-measurements.csv")
    mids = read_table("03-tail/Downstroke-comparison.csv")
    if any(len(rows) != 2559 for rows in (trajectory, tail, head)):
        raise ValueError("Every frame table must cover all 2,559 frames.")
    for i, (bird, profile, position) in enumerate(zip(trajectory, tail, head)):
        for row in (bird, profile, position):
            if int(row["frame_zero_based"]) != i:
                raise ValueError(f"Out-of-order measurement at frame {i}")
            check_number(row, "playback_s", i / PLAYBACK_FPS, 0.0000005)
            key = "time_ms_at_1069fps" if row is bird else "ms_at_1069fps"
            check_number(row, key, capture_ms(i))
        if profile["tail_tilt_deg_tip_up_positive"] and (
            int(profile["bird_edge_clipped"]) or float(profile["tail_profile_px"]) < 6
        ):
            raise ValueError(f"Unreliable tilt at frame {i}")

    peaks = [i for i, row in enumerate(trajectory) if int(row["raised_wing_peak"])]
    if peaks != [124, 460, 805, 1145, 1500, 1840, 2169]:
        raise ValueError("Unexpected raised-wing frames.")
    if (len(beats), len(strokes), len(mids)) != (6, 12, 7):
        raise ValueError("Incomplete beat, stroke or midpoint table.")
    for row, start in zip(mids, peaks):
        stop = int(row["lowered_frame"])
        mid = (start + stop + 1) // 2
        if int(row["raised_frame"]) != start or int(row["midpoint_frame"]) != mid:
            raise ValueError(f"Unexpected downstroke midpoint after frame {start}")
        check_number(row, "playback_s", mid / PLAYBACK_FPS, 0.000005)
        check_number(row, "ms_at_1069fps", capture_ms(mid))

    for j, (row, start, end) in enumerate(zip(beats, peaks, peaks[1:])):
        period = end - start
        if (int(row["start_frame"]), int(row["end_frame"]), int(row["duration_frames"])) != (
                start, end, period):
            raise ValueError(f"Unexpected frame interval in cycle {j + 1}")
        check_number(row, "start_playback_s", start / PLAYBACK_FPS, 0.0000005)
        check_number(row, "end_playback_s", end / PLAYBACK_FPS, 0.0000005)
        check_number(row, "duration_ms_at_1069fps", capture_ms(period))
        check_number(row, "frequency_hz_at_1069fps", hz(period), 0.000005)

        low = int(mids[j]["lowered_frame"])
        for stroke, a, b in zip(strokes[2*j:2*j+2], (start, low), (low, end)):
            if (int(stroke["start_frame"]), int(stroke["end_frame"])) != (a, b):
                raise ValueError(f"Unexpected stroke interval in cycle {j + 1}")
            check_number(stroke, "duration_ms_at_1069fps", capture_ms(b - a))
            speed_key = "estimated_mean_vertical_m_per_s"
            if int(row["any_edge_clipping"]):
                if stroke[speed_key]:
                    raise ValueError(f"Unreliable speed in clipped cycle {j + 1}")
            else:
                # Stored sweep has already been rounded to 0.01 px.
                cm = float(stroke["vertical_sweep_px"]) * 47.5 / 228
                check_number(stroke, speed_key, speed_m_s(cm, b - a), 0.0006)
    frames = peaks[-1] - peaks[0]
    print(f"Verified {len(beats)} cycles across {frames} frame intervals.")
    print(f"{CAPTURE_FPS:,} fps capture gives {hz(frames / len(beats)):.2f} Hz.")


if __name__ == "__main__":
    verify()
