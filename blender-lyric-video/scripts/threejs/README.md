# three.js fallback engine (no Blender needed)

Legacy neon draft only. Use when the user accepts this specific look and quality; it does not implement
the universal creative-direction or render-cache contract. Use a fresh frame directory after scene changes.
The universal default workflow is described in `../../SKILL.md`.

Used to make the sample "if u could see me cryin' in my room" video when Blender was not available. Same pipeline
(timing.json -> frames -> compose.py), different 3D engine. Looks like a stylised cousin of the Blender version
(primitives, fake glass, mirror floor, bloom), not film-grade.

    cd scripts/threejs && npm install three@0.160.0 && pip install playwright && playwright install chromium
    cp PROJ/work/timing.json PROJ/work/beats.json .          # page reads ./timing.json and ./beats.json
    python3 render.py --out PROJ/frames --w 1280 --h 648     # ~1.2 s/frame on 1 CPU core (software WebGL)
    python3 render.py --out qc --times 1.5 9 16 --tag s      # QC stills first
    python3 ../run_post.py PROJ/storyboard.json              # subtitles + compose + verify

Edit `index.html`: constants `CUT_B/CUT_C/CUT_END/DUR` (set cuts in seconds), the four set builders (`// A`, `// B`, `// C`,
`// END`), hook anchors (`anchors`), and the credit lines in the END block (use the USER's name/tools).
Hooks come from `timing.json` (`hook` field, '/' = line break). Rendering is deterministic: frame = f(t). Re-running skips existing PNGs.
Tuning lesson: bloom threshold 1.0, strength ~0.35, neon colour multipliers 1.5-2.5 - anything brighter washes the picture to pastel haze.
