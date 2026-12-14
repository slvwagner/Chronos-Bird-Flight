# Bird flight on a Chronos 1.4

Hold the bird’s head still to see how its wings, rear and tail move over 2,559 frames. The camera view shows the estimated head position before stabilization.

**[Download the interactive viewer only](https://github.com/slvwagner/Chronos-Bird-Flight/raw/refs/heads/main/Flight-viewer.zip)** · **[Download the complete collection as a ZIP](https://github.com/slvwagner/Chronos-Bird-Flight/archive/refs/heads/main.zip)** · [Wingbeat data](Wingbeats.csv) · [Tail data](03-tail/Tail-frames.csv)

Extract **`Wing-motion.html`** and open it in a browser with H.264 playback. The page includes its own video and data. Drag any plot to compare wing motion, a close-up of the head and rear, the tail and the head’s position in the camera frame at the same instant. Switch between pixels and estimated centimetres or export all 2,559 frames as a CSV.

The complete collection also includes **`Flight-library.html`**. Keep it with the accompanying files. Its **Head-relative plots** link opens the interactive viewer at the current video frame. Earlier versions remain available in the collection.

## What the head lock reveals

The rear of the bird rises relative to its head around the middle of each of the first three downstrokes. Select the **Rise** buttons to inspect the peaks. Heights in the table are changes from the preceding raised-wing position.

| Downstroke | Playback | Frame | Rise | Estimated at 47.5 cm body length |
| --- | ---: | ---: | ---: | ---: |
| 1 | 3.45 s | 207 | 6.5 px | 1.4 cm |
| 2 | 9.30 s | 558 | 8.3 px | 1.7 cm |
| 3 | 15.20 s | 912 | 8.5 px | 1.8 cm |

The green ring marks the estimated head center. The gold point samples the rear outline near the tail base. Their vertical separation removes camera translation. Bird posture, feather movement and changes in perspective can all affect this measurement. The eye is too indistinct to determine gaze. The moving camera cannot establish whether the head was steady relative to the ground.

The tracker uses the bill landmark and local head outline. It provides estimates in 1,945 frames. During the remaining frames, the crop shows context only and the head measurements stay blank. The accompanying [tracking data](05-head/Head-frames.csv) identify each estimate.

![Head-stabilized view and plots for the first downstroke](05-head/Head-study.png)

## Study versions

| Study | What to look for | Files |
| --- | --- | --- |
| 01 · Flight path | Follow the body marker and inspect the wingbeat peaks. The path includes camera motion. | [Video](Flight-analysis.mp4) · [Stabilized clip](Stabilized.mp4) · [Trajectory](Trajectory.csv) · [Notes](Flight-notes.md) |
| 02 · Wing motion | Compare the duration of the downstroke and upstroke. Try the interactive plot with both species presets. | [Video](Motion-measurements.mp4) · [Plot](Motion-measurements.png) · [Stroke data](Stroke-measurements.csv) |
| 03 · Tail motion | Compare the first two tail dips with the much thinner profile in later frames. | [Video](03-tail/Tail-motion.mp4) · [Comparison](03-tail/Tail-comparison.png) · [Downstroke data](03-tail/Downstroke-comparison.csv) |
| 04 · Combined viewer | Inspect the same frame in the three views with a shared scale and timebase. | [Previous viewer ZIP](https://github.com/slvwagner/Chronos-Bird-Flight/raw/refs/heads/main/Flight-viewer-v4.zip) · [Body coordinates](Trajectory.csv) |
| 05 · Head lock | Compare the rear contour with the head and inspect the head trajectory. | [Head-stabilized video](05-head/Head-stabilized.mp4) · [Head track](05-head/Head-camera.mp4) · [Frame measurements](05-head/Head-frames.csv) |

## Six wingbeats in 2,045 frame intervals

At the reported capture rate of **1,000 fps**, the bird averaged **2.93 wingbeats per second**. The file plays at 60 fps and contains no capture-rate metadata. The [Chronos 1.4](https://www.krontech.ca/product/chronos-1-4-high-speed-camera/) supports up to 1,069 fps at 1280 × 1024. That setting would give 3.14 Hz. Compare the [1,000 fps](Real-time-1000fps.mp4) and [1,069 fps](Real-time-1069fps.mp4) natural-speed reconstructions.

The wing plot uses a 228-pixel bill-to-tail reference and an assumed length of 47.5 cm. The species and length are uncertain. The two presets use the Swiss Ornithological Institute’s ranges for the [carrion crow](https://www.vogelwarte.ch/de/voegel-der-schweiz/rabenkraehe/) and [rook](https://www.vogelwarte.ch/de/voegel-der-schweiz/saatkraehe/). Distances and speeds describe the projected silhouette relative to the body. Gaps indicate clipping or uncertain measurements.

![Four downstroke midpoints showing the change in tail profile and wing overlap](03-tail/Tail-comparison.png)

## What the tail shows

At 4.17 and 9.40 seconds of playback, the tip dips about 8° below the projected bill–tail line. The visible tail height then falls from about 30 pixels to 4 pixels between 12.17 and 19.08 seconds. The wings also overlap more in the image. A change in body orientation could explain both observations. This single view cannot separate feather closure from rotation or establish how much steering force the tail produced.

The [checksums](SHA256SUMS.txt) cover the original studies, earlier viewers and the new head study. The camera recording stays separate from the collection.

## Verify the collection

With Python 3.11 or newer, run `python analysis/verify.py` from the repository root to check every study file and recalculate the mean wingbeat frequency from the CSV data. See the [analysis scripts and rebuild guide](analysis/README.md) for the tracking, measurement and rendering steps.
