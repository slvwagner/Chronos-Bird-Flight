# Analysis scripts

The study files are ready to use from the repository root. No Python packages are required for the offline viewer.

## Verify a download

Run this command from the repository root with Python 3.11 or later.

```sh
python analysis/verify.py
```

The check verifies all 17 original files against their SHA-256 digests, checks frame alignment, and recalculates the mean wingbeat frequency for both capture rates. The checksums cover the preserved collection. Regenerated videos can differ in metadata or encoding even when their decoded pixels agree.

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
3. `render.py` produces a translation-stabilized crop. `scalemetrics.py` derives the pixel reference from the first two clear cycles. `buildmetrics.py` combines the video preview, measurement data and HTML and JavaScript templates into a standalone interactive plot.
4. `panel.py`, `motionvideo.py`, `tailplate.py` and `tailfilm.py` render the three illustrated studies. The driver also creates both natural-speed clips and copies the library and notes into the new collection.

Frame indices start at zero. Time in the stored video is frame index divided by 60. Elapsed time in flight is frame index divided by the assumed recording rate.
