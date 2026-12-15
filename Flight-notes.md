# Bird flight | Chronos 1.4

The Chronos 1.4 captured `vid_2019-10-09_17-04-17.mp4` at **1,069 fps and 1280 × 1024**. This is the confirmed setting for the recording. The MP4 stores 2,559 frames for 60 fps playback. At one exported frame per exposure this gives 2.394 seconds of flight and 42.65 seconds of playback, a 17.82× slowdown.

For zero-based frame number *n*, capture time is *n* × 1,000 / 1,069 milliseconds. Playback time is *n* / 60 seconds. Frame 250 is 233.863 ms into the recording and 4.167 seconds into playback.

## Wingbeats

The bird made six complete wingbeats over 2,045 frame intervals, or 340.8 frames per beat. The seven raised-wing peaks occurred at playback times 2.07, 7.67, 13.42, 19.08, 25.00, 30.67 and 36.15 seconds. I measured the highest visible point of the silhouette above the tracked body position and smoothed the trace with a Gaussian filter (sigma 6 frames). Apparent reach changes with viewing angle.

| Wingbeats | Elapsed capture time | Mean period | Mean frequency |
| ---: | ---: | ---: | ---: |
| 6 | 1.913 s | 318.8 ms | 3.14 Hz |

The mean frequency equals six times the recording rate divided by 2,045. The fifth peak is approximate because the right edge cuts off part of the bird. This affects the split between cycles 4 and 5. Both endpoints of the six-cycle measurement are fully visible. I excluded the last partial rise as the bird leaves the frame.

Kron Technologies lists a maximum of 1,069 fps at this resolution in the [Chronos 1.4 specifications](https://www.krontech.ca/product/chronos-1-4-high-speed-camera/). The [record settings](https://www.krontech.ca/wp-content/uploads/2026/05/Chronos-1-4-and-2-1-HD-User-Manual-Rev-1-3.pdf#page=69) allow a lower capture rate. The [save settings](https://www.krontech.ca/wp-content/uploads/2026/05/Chronos-1-4-and-2-1-HD-User-Manual-Rev-1-3.pdf#page=88) set the MP4 playback rate separately.

## Viewing the results

- Flight-analysis.mp4 pairs the camera view with a stabilized crop. Green and blue traces show the upper and lower edges of the silhouette relative to the body. Amber marks partial views. Overview.png shows the complete path with the seven peaks numbered in order.
- Stabilized.mp4 retains all 2,559 frames at the original playback rate. The crop follows the body without rotating the bird. I increased contrast and enlarged a 512 × 432 crop to 1024 × 864. Gray margins show areas beyond the original image. No missing features have been reconstructed.
- `05-head/Head-real-time.mp4` and `Real-time-1069fps.mp4` show the head and body views at natural speed. Both contain 144 frames on a 60 fps timeline. Their 2.400 s length is the recording duration rounded to the nearest playback frame.
- Wingbeats.csv gives the timing and frequency of each cycle at 1,069 fps. Frame numbering starts at zero.
- Trajectory.csv has one row per source frame. The body reference is approximately 56% of the distance from the tail toward the bill, smoothed to reduce jitter. When the bill is hidden, the track uses the tail and nearby estimates of body length and angle. A short tail-position gap in frames 2302–2326 uses horizontal interpolation. The center is in view for 2,464 frames. Blank coordinates indicate insufficient visibility or a center outside the image. Edge flags use 1 for yes and 0 for no.

Coordinates are in original image pixels from the upper left, increasing right and down. Camera motion contributes to the path. The footage alone does not establish distance flown or speed over the ground.
