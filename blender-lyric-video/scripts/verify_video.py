#!/usr/bin/env python3
"""Technical MP4 checks and contact sheet; does not certify beauty or vocal sync."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--w', type=int); ap.add_argument('--h', type=int)
    ap.add_argument('--fps', type=float); ap.add_argument('--duration', type=float)
    ap.add_argument('--sheet', default='sheet.png'); ap.add_argument('--n', type=int, default=12)
    ap.add_argument('--bar-ratio', type=float, default=0)
    a = ap.parse_args()
    if a.n < 1 or not 0 <= a.bar_ratio < .45: sys.exit('invalid sample count or bars')
    import numpy as np
    from PIL import Image
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', a.video]))
    v = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    au = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    if not v: sys.exit('FAIL no video stream')
    w, h = int(v['width']), int(v['height'])
    num, den = map(int, v['r_frame_rate'].split('/')); fps = num / den
    duration = float(info['format']['duration']); failures = []
    if (a.w and w != a.w) or (a.h and h != a.h): failures.append('resolution mismatch')
    if a.fps and abs(fps - a.fps) > .01: failures.append('fps mismatch')
    if not au: failures.append('no audio stream')
    elif abs(float(au.get('duration', duration)) - float(v.get('duration', duration))) > max(.1, 2/fps):
        failures.append('audio/video duration mismatch')
    if a.duration and abs(duration - a.duration) > max(.1, 2/fps): failures.append('output duration mismatch')
    # Decode the entire file: evenly sampled stills alone can miss corrupt frames.
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', a.video, '-f', 'null', '-'], check=True)
    with tempfile.TemporaryDirectory() as directory:
        images = []
        for i in range(a.n):
            t = duration * (i + .5) / a.n
            path = str(Path(directory) / f'{i:03d}.png')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', a.video, '-frames:v', '1', path], check=True)
            with Image.open(path) as image: images.append(image.convert('RGB'))
        bar = round(h * a.bar_ratio)
        if bar >= 3:
            # Bottom bar may legitimately contain lyrics; top bar should remain black.
            if max(np.asarray(im.convert('L'))[:bar-2].mean() for im in images) > 12:
                failures.append('configured top letterbox is not black')
        thumb_w = 480; thumb_h = round(thumb_w * h / w)
        sheet = Image.new('RGB', (thumb_w * 4, thumb_h * ((len(images)+3)//4)), 'black')
        for i, image in enumerate(images): sheet.paste(image.resize((thumb_w, thumb_h)), ((i%4)*thumb_w, (i//4)*thumb_h))
        Path(a.sheet).parent.mkdir(parents=True, exist_ok=True); sheet.save(a.sheet)
    for failure in failures: print('FAIL', failure)
    print('FAILED' if failures else 'PASS (technical only; inspect motion, typography and vocal sync)')
    print('Contact sheet:', a.sheet)
    sys.exit(1 if failures else 0)


if __name__ == '__main__': main()
