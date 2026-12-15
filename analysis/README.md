# Analysis scripts

The study files are ready to use from the repository root. No Python packages are required for the offline viewer.

## Verify a download

Run this command from the repository root with Python 3.11 or later.

```sh
python analysis/verify.py
```

The check verifies all preserved and current study files against their SHA-256 digests, checks frame alignment, and recalculates the mean wingbeat frequency at 1,069 fps. The checksums cover the preserved collection. Regenerated videos can differ in metadata or encoding even when their decoded pixels agree.

## Rebuild just the combined viewer

Run `python analysis/report.py` from the repository root with Python 3.11 or newer and FFmpeg on PATH. This regenerates `Wing-motion.html` and `Flight-viewer.zip` from the published files. It uses the head and tail tables, original phase markers, and the head, camera and tail MP4s. The camera recording and Python packages are unnecessary for this step.

The three video sources are tiled into one 60 fps stream. The head detail magnifies the head-locked video. The report reads the stabilized crop, annotated tail close-up and full camera view from the same decoded frame. Projected lengths share a 228-pixel reference. Position offsets are measured from (640, 512), positive right and up. The CSV retains raw image coordinates, with Y increasing downward. Height, tilt, wing and body measurements have independent visibility flags.

## Head reference

`head_motion.py` uses the bill template from `detect.py`. The file `head.npy` is the bill match, including the object in the bill. The estimated head center lies about 39 original pixels behind that landmark. Its vertical position follows local crown-to-jaw midpoints across six nearby sections. When the contour is unclear but the bill remains reliable, the estimate uses a 10-pixel upward offset. The CSV labels those frames `bill_estimate`. The tracker rejects weak matches and right-edge clipping. It smooths coordinates within each valid run.

`head_video.py` translates frames to put that point at the center. At tracking gaps it interpolates the crop for visual continuity or holds the nearest position at the ends. Only the video uses this fallback. The head position, head-relative wing traces and rear separation are blank for these frames.

The rear reference is the median-mask midpoint of a five-pixel-wide section 64 pixels forward of the tail tip. Positive `rear_above_head_px` values put this point above the head. A Gaussian filter with σ = 8 frames smooths each valid segment. The viewer compares the first sample with the highest point of each uninterrupted downstroke. The horizontal coordinate `rear_dx_px` is relative to the head, positive right.

The wingbeat timings are shared across versions for direct comparison. Version 05 recalculates sweep and speed from head-relative heights and requires complete coverage. Historical videos, `Stroke-measurements.csv` and `Trajectory.csv` retain the earlier body reference. Use the new viewer’s export buttons for head-relative data.

## Rebuild from the camera recording

This workflow requires the original `vid_2019-10-09_17-04-17.mp4`, which is kept separately. The program checks its SHA-256 digest because the tracking templates, overlap exclusions and frame numbers are specific to this shot. The stabilized export has already been cropped and cannot supply the original camera coordinates.

The reference environment used Python 3.11, the packages listed in [requirements.txt](requirements.txt) and FFmpeg 8.1.2 with libx264 on Windows. Put `ffmpeg` on PATH. The annotations use Segoe UI and Consolas, with DejaVu fonts as a fallback.

After activating a Python environment, run these commands from the repository root. Replace the input path with the location of the original recording.

```sh
python -m pip install -r analysis/requirements.txt
python analysis/rebuild.py input/vid_2019-10-09_17-04-17.mp4 --output rebuilt
```

The output directory must be new to prevent overwriting existing studies. Intermediate arrays and the preview clip live in a temporary directory. Open `rebuilt/Flight-library.html` once the build finishes.

## Processing stages

1. `extract.py` decodes the original luma plane. Each frame gets a brightness threshold relative to the sky. `detect.py` and `track.py` locate the bill and tail, and `results.py` estimates the body position and wing peaks.
2. `export.py` writes the trajectory and cycle measurements. `tailraw.py` extracts the original pixels around the tail. `tailmeasure.py` and `flighttail.py` fit the local tail axis and withhold uncertain angles.
3. `head_motion.py` and `head_video.py` generate the current study. `render.py` produces the earlier body-referenced crop. `scalemetrics.py` derives the pixel reference from the first two clear cycles. The calibrated wing data feed the final report.
4. `panel.py`, `motionvideo.py`, `tailplate.py` and `tailfilm.py` render the three illustrated studies. After rendering, `buildmetrics.py` and `report.py` combine the panels and data into the viewer. The driver also creates head- and body-referenced natural-speed clips and copies the library and notes into the new collection.

Frame indices start at zero. Time in the stored video is frame index divided by 60. Elapsed time in flight is frame index divided by 1,069. The shared camera configuration and conversion functions live in `analysis/timing.py`. The source image size is 1280 × 1024. The same recording clock applies to the head, wings, tail and body.
