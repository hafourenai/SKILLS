#!/usr/bin/env python3
"""Render a deterministic HTML motion project (window.render(t)) to frames or MP4.

  python render.py PROJECT_DIR frames 1.8 5.6 9.0 [--out DIR]      # still frames for review
  python render.py PROJECT_DIR video --out out.mp4 [--draft] [--workers 4] [--fps 30]

PROJECT_DIR must contain index.html that defines window.CONFIG.video {w,h,duration},
window.render(t) and sets window.READY=true once assets/fonts are loaded.

Full renders take minutes. Run them detached so the tool call can return, then poll the log:
  setsid nohup python3 render.py DIR video --out o.mp4 > render.log 2>&1 < /dev/null &
"""
import argparse, multiprocessing as mp, os, shutil, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright

def open_page(p, project, scale):
    b = p.chromium.launch(args=["--force-color-profile=srgb", "--hide-scrollbars"])
    pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=scale)
    pg.on("pageerror", lambda e: print("PAGE ERROR:", e, flush=True))
    pg.on("console", lambda m: m.type == "error" and print("console error:", m.text, flush=True))
    pg.goto("file://" + os.path.abspath(os.path.join(project, "index.html")))
    pg.wait_for_function("window.CONFIG !== undefined", timeout=15000)
    v = pg.evaluate("window.CONFIG.video")
    pg.set_viewport_size({"width": v["w"], "height": v["h"]})
    try:
        pg.wait_for_function("window.READY===true || window.READY_ERROR", timeout=60000)
    except Exception:
        pass
    err = pg.evaluate("window.READY_ERROR || null")
    if err:
        sys.exit("Project failed to load: " + err)
    return b, pg, v

def shot(pg, t, path, scale, v):
    pg.evaluate(f"window.render({t})")
    pg.screenshot(path=path, type="png", scale="device",
                  clip={"x": 0, "y": 0, "width": v["w"], "height": v["h"]})

def worker(args):
    project, idxs, fps, tmp, scale = args
    with sync_playwright() as p:
        b, pg, v = open_page(p, project, scale)
        for n, i in enumerate(idxs):
            shot(pg, i / fps, os.path.join(tmp, f"{i:05d}.png"), scale, v)
            if n % 30 == 0:
                print(f"  worker {idxs[0]%1000}: {n}/{len(idxs)}", flush=True)
        b.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("mode", choices=["frames", "video"]); ap.add_argument("times", nargs="*", type=float)
    ap.add_argument("--out", default=None); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--draft", action="store_true", help="12 fps, half resolution: fast motion check")
    ap.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 2))
    a = ap.parse_args()

    if a.mode == "frames":
        out = a.out or os.path.join(a.project, "frames"); os.makedirs(out, exist_ok=True)
        with sync_playwright() as p:
            b, pg, v = open_page(p, a.project, 1)
            for t in a.times:
                f = os.path.join(out, f"f_{t:06.2f}.png"); shot(pg, t, f, 1, v); print(f)
            b.close()
        return

    out = a.out or "output.mp4"
    with sync_playwright() as p:
        b, pg, v = open_page(p, a.project, 1); b.close()
    fps = 12 if a.draft else a.fps
    n = int(v["duration"] * fps)
    tmp = tempfile.mkdtemp(prefix="mg_frames_")
    t0 = time.time(); print(f"rendering {n} frames @ {fps}fps, {v['w']}x{v['h']}, {a.workers} workers", flush=True)
    chunks = [list(range(w, n, a.workers)) for w in range(a.workers)]
    with mp.get_context("spawn").Pool(a.workers) as pool:
        pool.map(worker, [(a.project, c, fps, tmp, 0.5 if a.draft else 1) for c in chunks])
    vf = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "%05d.png"),
                    *vf, "-c:v", "libx264", "-crf", "20" if a.draft else "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"DONE {out} in {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
