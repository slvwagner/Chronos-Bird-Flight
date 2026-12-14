"""Verify the offline collection and the timing data using only Python."""

import csv
import hashlib
from pathlib import Path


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
