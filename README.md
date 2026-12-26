# Primary Ignition · v2

[Director’s contact sheet](previews_v2/directors_contact_sheet.png) · [60-second animatic](previews_v2/animatic_v2.mp4)

The eight panels on the board are native 1920 × 804 crops of the full camera aperture, labeled with frame indices and 24 fps timecode. The MP4 uses the same camera clock at 640 × 268. Both deliverables use Git LFS. The earlier production remains on the work branch.

## Reproduce Stage 1 offline

Run from the repository root with Playwright, Chromium, FFmpeg, Git LFS, NumPy, SciPy, Pillow and DejaVu fonts already available.

```sh
export NODE_PATH="/opt/film-runtime/node_modules:${NODE_PATH}"
export PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
PY=/opt/film-venv/bin/python
test -x "$PY" || PY=python
"$PY" audio/generate_score.py
node scripts/render.mjs sheet
node scripts/render.mjs animatic
"$PY" scripts/verify.py
node scripts/render.mjs benchmark
```

The Cloud image used for the dailies supplies Playwright via the existing NODE_PATH, Chromium at /usr/bin/chromium and Python on PATH. No package retrieval is needed. The renderer binds only to loopback. It creates noise, relief and plate atlases in .cache on first run. Regenerate them with `"$PY" scripts/fields.py` after material edits. Run `node scripts/render.mjs proof 467 468 480 996` to spot-check selected frames in .cache. Use `node scripts/render.mjs mux` after a score revision if .cache/cut.mp4 exists.

## Rendering

A WebGL2 screen triangle covers the viewport. Camera vectors come from src/camera.js at integer frame indices. The scene writes linear radiance to RGBA16F. Separate vertical and horizontal passes filter highlights above 1.2. The final pass applies a time-keyed iris response, chromatic aberration, AgX, grain and the fade. Playwright feeds RGBA to a backpressured FFmpeg pipe. The benchmark warms the chase shader and encodes frames 540 through 563 to a null sink. No command renders a full-resolution master.

The hull and spherical cutter use analytic ray intersections. A recursively subdivided longitude atlas carries panel relief and ports. The optical composite uses a split field for the crane reveal and a separate magnification ramp for the planet on the chase. At 38 units in radius and a distance of 220, the planet would subtend almost 20 degrees even at launch. The optical adjustment keeps it small in the long lens until the approach. The beam follows the negative Z axis. The explosion uses a bounded volume integration and projected layers of rotating rock silhouettes. The ash shot uses depth-dependent edge softness.

## Sound and checks

The synthesizer uses seeded, filtered noise, modulated partials and convolution with stereo impulse responses. Two-pass loudness normalization precedes the sample gate. The AAC overlap compensation is specific to the local FFmpeg encoder. Both WAV and decoded MP4 must have a contiguous digital zero run from sample 936000 inclusive through 960000 exclusive per channel. The verification script checks both edges, level, true peak, duration, codec, frame count, dimensions and size. Recheck these on other FFmpeg releases.

## Stage 1 measurements

The H.264 preview is 12,989,870 bytes including 256 kbps stereo AAC. The 48 kHz mix measured −15.95 LUFS and −5.64 dBTP before compression. The decoded preview measured −16.02 LUFS and −2.15 dBTP. Both have exactly 24,000 silent samples per channel at the ignition gate. Frame 996 is the lens strike and frame 1439 is black.

The 24-frame SwiftShader benchmark took 54.65 seconds to feed the encoder and 55.93 seconds through encoder close, averaging 2.33 seconds per frame. At that rate, 1,440 frames would take about 56 minutes. The estimate samples the beam chase only. The longer atmosphere, debris and explosion shaders can take more time. Stage 2 is on hold.
