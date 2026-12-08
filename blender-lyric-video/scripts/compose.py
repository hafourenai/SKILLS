#!/usr/bin/env python3
"""Rendered frames + song + subtitles -> final MP4 (letterbox, white flashes, fades, ASS text).

  python3 compose.py --frames work/frames/f_%04d.png --audio song.mp3 --ass work/subs.ass \
      --out out/video.mp4 --w 1920 --h 1080 --fps 24 --flash 47.6 --bar-ratio 0.05

Frames are rendered at W x (H - 2*bar) (see bl_lib.setup_render). Bars default to zero;
subtitles overlay the picture, or sit in the bottom bar when bars are configured.
--flash T       white-out peaking at T seconds (repeatable). 0.3 s ramp in, 0.5 s ramp out.
--draft         half-res fast encode for review.
"""
import argparse, os, subprocess, sys, re, math
from pathlib import Path

def frame_count(pattern, start):
    path = Path(pattern)
    match = re.search(r'%0?(\d*)d', path.name)
    if not match: raise ValueError('frames must contain a numbered %d or %04d placeholder')
    regex = re.compile(re.escape(path.name[:match.start()]) + r'(\d+)' + re.escape(path.name[match.end():]))
    numbers = sorted(int(m.group(1)) for f in path.parent.iterdir()
                     if (m := regex.fullmatch(f.name)) and f.name == path.name % int(m.group(1)))
    if not numbers or numbers != list(range(start, start + len(numbers))):
        raise ValueError('frame sequence must be contiguous from start-number')
    if any((path.parent / (path.name % n)).stat().st_size == 0 for n in numbers):
        raise ValueError('empty render placeholder in frame sequence')
    return len(numbers)

def filter_path(path):
    # Filter-level escaping, not shell quoting; subprocess receives an argv list.
    value = str(path).replace('\\', '/')
    value = ''.join('\\' + c if c in "\\':" else c for c in value)
    return ''.join('\\' + c if c in "\\'[],; " else c for c in value)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True); ap.add_argument("--audio", required=True)
    ap.add_argument("--ass"); ap.add_argument("--out", required=True)
    ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=24); ap.add_argument("--bar-ratio", type=float, default=0)
    ap.add_argument("--flash", type=float, action="append", default=[])
    ap.add_argument("--fade-in", type=float, default=0); ap.add_argument("--fade-out", type=float, default=0)
    ap.add_argument("--audio-offset", type=float, default=0.0, help="seconds of song to skip")
    ap.add_argument("--start-number", type=int, default=1)
    ap.add_argument("--crf", type=int, default=17); ap.add_argument("--draft", action="store_true")
    ap.add_argument("--fontsdir")
    a = ap.parse_args()
    if a.w < 4 or a.h < 4 or a.w % 2 or a.h % 2 or a.fps <= 0 or not 0 <= a.bar_ratio < .45:
        sys.exit('invalid dimensions, fps or bar ratio')
    if a.fade_in < 0 or a.fade_out < 0: sys.exit('fade durations must be nonnegative')

    W, H = a.w, a.h
    if a.draft: W, H = (W // 2) // 2 * 2, (H // 2) // 2 * 2
    bar = round(H * a.bar_ratio); ah = H - 2 * bar; ah -= ah % 2
    bar = (H - ah) // 2
    frames, audio, out = map(os.path.abspath, (a.frames, a.audio, a.out))
    os.makedirs(os.path.dirname(out), exist_ok=True)

    # probe duration of audio
    dur_a = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                            "-of", "csv=p=0", audio]).decode().strip())
    try: nframes = frame_count(frames, a.start_number)
    except (ValueError, OSError) as e: sys.exit(str(e))
    dur = dur_a - a.audio_offset
    if not 0 <= a.audio_offset < dur_a: sys.exit('audio offset outside source')
    if abs(nframes / a.fps - dur) > 1 / a.fps + .001:
        sys.exit('frame duration differs from prepared audio; render the complete timeline')
    if any(not math.isfinite(t) or not 0 < t < dur for t in a.flash): sys.exit('flash outside timeline')
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-start_number", str(a.start_number), "-i", frames]
    if a.audio_offset: cmd += ["-ss", str(a.audio_offset)]
    cmd += ["-i", audio]
    fc = [f"[0:v]scale={W}:{ah}:flags=lanczos,format=rgba[v0]"]
    last = "v0"
    for k, T in enumerate(a.flash):
        a0, a1, b1 = max(0, T - 0.3), T, T + 0.5
        cmd += ["-f", "lavfi", "-i", f"color=c=white:s={W}x{ah}:r={a.fps}:d={dur_a + 1}"]
        n = 2 + k
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st={a0:.3f}:d={a1 - a0:.3f}:alpha=1,fade=t=out:st={a1:.3f}:d={b1 - a1:.3f}:alpha=1[fl{k}]")
        fc.append(f"[{last}][fl{k}]overlay=shortest=0:format=auto[o{k}]"); last = f"o{k}"
    fc.append(f"[{last}]format=yuv420p,pad={W}:{H}:0:{bar}:black[p]")
    cwd = None
    vf = "p"
    if a.ass:
        cwd = os.path.dirname(os.path.abspath(a.ass)); base = os.path.basename(a.ass)
        fd = f":fontsdir={filter_path(os.path.abspath(a.fontsdir))}" if a.fontsdir else ""
        fc.append(f"[p]ass=filename={filter_path(base)}{fd}[s]"); vf = "s"
    if a.fade_in:
        fc.append(f"[{vf}]fade=t=in:st=0:d={a.fade_in}[fi]"); vf = 'fi'
    if a.fade_out:
        fc.append(f"[{vf}]fade=t=out:st={max(0, dur - a.fade_out):.3f}:d={a.fade_out}[fo]"); vf = 'fo'
    cmd += ["-filter_complex", ";".join(fc), "-map", f"[{vf}]", "-map", "1:a"]
    if a.fade_out: cmd += ["-af", f"afade=t=out:st={max(0, dur - a.fade_out):.3f}:d={a.fade_out}"]
    cmd += [
            "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "veryfast" if a.draft else "slow",
            "-crf", str(30 if a.draft else a.crf), "-pix_fmt", "yuv420p", "-r", str(a.fps),
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    print("duration %.2fs, active %dx%d, bars %dpx" % (dur, W, ah, bar))
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode: sys.exit(r.returncode)
    print("wrote", out)

if __name__ == "__main__":
    main()
