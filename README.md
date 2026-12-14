# Bird flight on a Chronos 1.4

One high-speed recording, three synchronized views and 2,559 frames. Follow the bird across the camera frame, measure its wingbeats, then see what happens to the tail during each downstroke.

**[Download the interactive viewer only](https://github.com/slvwagner/Chronos-Bird-Flight/raw/refs/heads/main/Flight-viewer.zip)** · **[Download the complete collection as a ZIP](https://github.com/slvwagner/Chronos-Bird-Flight/archive/refs/heads/main.zip)** · [Wingbeat data](Wingbeats.csv) · [Tail data](03-tail/Tail-frames.csv)

Extract **`Wing-motion.html`** and open it in a browser with H.264 playback. The page includes its own video and data. Drag any plot to compare wing motion, a magnified tail view and the tracked body position at the same instant. Switch between pixels and estimated centimetres or export all 2,559 frames as a CSV.

The complete collection also includes **`Flight-library.html`**. Keep it with the accompanying files. Its **Combined plots** link opens the interactive viewer at the current video frame. Earlier versions remain available as `Wing-motion-v2.html` and `Flight-library-v3.html`.

![The camera-frame track, stabilized bird and six measured wingbeats](Overview.png)

## Study versions

| Study | What to look for | Files |
| --- | --- | --- |
| 01 · Flight path | Follow the body marker and inspect the wingbeat peaks. The path includes camera motion. | [Video](Flight-analysis.mp4) · [Stabilized clip](Stabilized.mp4) · [Trajectory](Trajectory.csv) · [Notes](Flight-notes.md) |
| 02 · Wing motion | Compare the duration of the downstroke and upstroke. Try the interactive plot with both species presets. | [Video](Motion-measurements.mp4) · [Plot](Motion-measurements.png) · [Stroke data](Stroke-measurements.csv) |
| 03 · Tail motion | Compare the first two tail dips with the much thinner profile in later frames. | [Video](03-tail/Tail-motion.mp4) · [Comparison](03-tail/Tail-comparison.png) · [Downstroke data](03-tail/Downstroke-comparison.csv) |
| 04 · Combined viewer | Inspect the same frame in the three views with a shared scale and timebase. | [Standalone viewer ZIP](https://github.com/slvwagner/Chronos-Bird-Flight/raw/refs/heads/main/Flight-viewer.zip) · [Camera coordinates](Trajectory.csv) |

At frame 250 the bird’s tracked body point is at (685.04, 523.75) pixels. With the default scale that puts it about **9.4 cm right and 2.4 cm below** image center. The projected tail height is **5.9 cm**. The camera follows the bird, so these offsets cannot tell us how far it flew.

## Six wingbeats in 2,045 frame intervals

At the reported capture rate of **1,000 fps**, the bird averaged **2.93 wingbeats per second**. The file plays at 60 fps and contains no capture-rate metadata. The [Chronos 1.4](https://www.krontech.ca/product/chronos-1-4-high-speed-camera/) supports up to 1,069 fps at 1280 × 1024. That setting would give 3.14 Hz. Compare the [1,000 fps](Real-time-1000fps.mp4) and [1,069 fps](Real-time-1069fps.mp4) natural-speed reconstructions.

The wing plot uses a 228-pixel bill-to-tail reference and an assumed length of 47.5 cm. The species and length are uncertain. The two presets use the Swiss Ornithological Institute’s ranges for the [carrion crow](https://www.vogelwarte.ch/de/voegel-der-schweiz/rabenkraehe/) and [rook](https://www.vogelwarte.ch/de/voegel-der-schweiz/saatkraehe/). Distances and speeds describe the projected silhouette relative to the body. Gaps indicate clipping or uncertain measurements.

![Four downstroke midpoints showing the change in tail profile and wing overlap](03-tail/Tail-comparison.png)

## What the tail shows

At 4.17 and 9.40 seconds of playback, the tip dips about 8° below the projected bill–tail line. The visible tail height then falls from about 30 pixels to 4 pixels between 12.17 and 19.08 seconds. The wings also overlap more in the image. A change in body orientation could explain both observations. This single view cannot separate feather closure from rotation or establish how much steering force the tail produced.

The [checksums](SHA256SUMS.txt) cover the original 17 files, both updated pages and the standalone ZIP. The camera recording stays separate from the collection.

## Verify the collection

With Python 3.11 or newer, run `python analysis/verify.py` from the repository root to check every study file and recalculate the mean wingbeat frequency from the CSV data. See the [analysis scripts and rebuild guide](analysis/README.md) for the tracking, measurement and rendering steps.
