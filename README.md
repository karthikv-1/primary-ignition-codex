# Primary Ignition

Stage 1 dailies at 24 fps. The ten shots span 3,360 frames with three cuts in Shot 06. The active master aperture is 1920 × 804. The viewing copy is 640 × 268.

- [Director’s board](previews/directors_contact_sheet.png)
- [Animatic with stereo mix](previews/animatic_preview.mp4)

## Local pipeline

Run the following from the repository root with Node, Playwright, Chromium, FFmpeg, Python, NumPy, SciPy, and Pillow available. Pull the two preview binaries with Git LFS on a new checkout.

```sh
python audio/generate_score.py
node scripts/render.mjs --mode=contact-sheet
node scripts/render.mjs --mode=animatic
python scripts/verify.py
node scripts/render.mjs --mode=benchmark
```

The renderer prefers the configured /opt/film-runtime modules, /opt/pw-browsers, and /opt/film-venv. The build machine instead supplied Playwright via NODE_PATH, Chromium at /usr/bin/chromium, and the Python environment on PATH. The MIT-licensed Three.js r170 module and license from the upstream three 0.170.0 distribution are included in shared/vendor for that environment. The server binds to loopback. All runtime resources are local.

## Timing and revisions

- shared/timeline.js defines exclusive out points and hero frames. Shot 07 begins at 76 seconds. Its turbine cuts out at 78.500 and discharge begins at 79.000. The sound master contains 24,000 zero samples per channel in that interval. The AAC mux uses short fades outside the vacuum and a 320-sample timing correction to compensate for the encoder window. The verification script checks both boundaries after decoding. Check the gate again if changing FFmpeg versions.
- Each frame uses the integer clock in window.renderFrame. Raw RGBA passes through a backpressured localhost request to FFmpeg. Only the twelve board stills use individual PNG files. The images, per-shot encodes, synthesized intermediates and inspection strips live in .cache.
- To revise a few shots, append `--only=06b,07` to the sheet or animatic command while the cache exists. Missing animatic segments render automatically. Regenerate the board in full after a cache clean.
- The preview uses fewer horizontal bloom taps. The shock front combines volumetric color fields, 85,000 luminous ejecta points and 2,150 individual spinning fragments. The camera sees a separate population of larger cooling bodies in the aftermath.
- The benchmark warms the renderer and encodes Shot 07 frames 1940–1963 with the master settings. An extrapolation across all shots assumes a uniform per-frame cost.

## Stage 1 measurements

The 16,610,503-byte H.264 viewing copy has 3,360 frames. Both tracks are 140.000 seconds long. The WAV measured −16.00 LUFS and −5.87 dBTP. The decoded AAC measured −16.08 LUFS and −3.60 dBTP. Both passed the sample-accurate silence test.

The 24-frame Shot 07 run took 285.12 seconds to feed the encoder and 300.07 seconds through encoder close. The latter averages 12.50 seconds per frame and projects to about 11 hours 40 minutes for 3,360 frames. This is a single-shot estimate on SwiftShader with three visible CPUs, a two-CPU quota and an 8 GiB memory limit. Shot complexity and encoder flush costs vary.

## Stage 2 is on hold

After dailies approval only, the renderer's master mode produces resumable shot files and a letterboxed 1920 × 1080 export. Each complete shot is renamed atomically. Use the same shot selection flag to replace finished shots after changes. The Stage 1 commands above do not trigger the master render.
