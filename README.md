# Primary Ignition — Planetary Rupture

Stage 1 dailies for a 15-second, 24 fps Cycles shot. The camera uses square pixels and a 1920 × 804 scope frame. The preview is 640 × 268. The saved scene contains the materials, meshes, compositor, camera and baked animation. It has no external asset dependencies or frame-change handlers.

- [Director’s contact sheet](previews_v3/directors_contact_sheet.png) includes six 1920 × 804 images with labels outside the picture.
- [Sound animatic](previews_v3/animatic_v3.mp4) contains 360 frames and 48 kHz stereo AAC.
- [Benchmark](previews_v3/benchmark.json) records elapsed seconds per 40-sample render for frames 205–210, including OIDN, compositing and PNG writes. The estimate extrapolates that six-frame mean across 360 frames.
- [Scene](scene/primary_ignition.blend) opens directly in Blender 4.5 LTS.

## Reproduce the dailies

Use Blender 4.5 LTS with NumPy, SciPy and Pillow importable in its Python, plus FFmpeg, ffprobe, Git LFS and DejaVu Sans Mono. This build used portable Blender 4.5.18, its bundled Python 3.11 and NumPy 1.26.4, SciPy 1.15.3 and Pillow 11.3.0. Set BLENDER to the executable on your system. Run the following from the repository root.

```bash
export BLENDER="${BLENDER:-/opt/blender/blender}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
git lfs pull
# Optional rebuild. Skip when resuming an existing render.
"$BLENDER" -b -t 3 --python-exit-code 1 -P src/build_scene.py
"$BLENDER" -b -t 2 --python-exit-code 1 -P audio/generate_score.py
"$BLENDER" -b scene/primary_ignition.blend -t 3 --python-exit-code 1 -P src/render_pipeline.py -- heroes
"$BLENDER" -b scene/primary_ignition.blend -t 3 --python-exit-code 1 -P src/render_pipeline.py -- animatic
"$BLENDER" -b -t 2 --python-exit-code 1 -P src/audit.py
```

Each pass uses /tmp/blender_frames exclusively. If interrupted, rerun the same render command with the same blend file and Blender version. A manifest identifies the scene and completed frames. The render script checks the delivery file before removing its own scratch frames. There is no full-length master pass in the script.

## Shot construction

The jittered spherical Fibonacci distribution favors the negative X hemisphere. Each Voronoi region uses a subdivided geodesic fan, a bevel below its shared rim and a closed inner wall. The builder checks spherical area and manifold edges, integrates signed tetrahedra for the pivot, and stores the original position on each vertex. Animated pressure heave precedes a finite acceleration impulse and free drift with a separate spin axis for each plate. The closest three trajectories have an additional tangential component to pass by the lens. Eleven ash volumes trail nearby fragments.

The shock front is a corrugated annulus. Its plane contains the camera position at frame 240 and its bright lip reaches the lens on that frame. The iris and streak gain are keyed in the compositor. Film frame numbers are one-based. The soundtrack places the two impacts at exactly 3.500 and 10.000 seconds, on the closing boundaries of frames 84 and 240.

The audio script builds the score from filtered noise, resonators, FM and original stereo convolution responses. It runs measured two-pass loudness normalization with extra headroom for AAC. The audit decodes all frames, flags repeated frames before the fade, reports the largest brightness changes, and checks loudness and true peak on decoded audio.
