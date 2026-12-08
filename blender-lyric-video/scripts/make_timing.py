#!/usr/bin/env python3
"""Lyrics + line times -> timing.json (line + per-word times + 3D 'hook' text).

Line format (LRC or plain lines):   [mm:ss.xx]Full lyric line | HOOK TEXT
  - text after '|' is an optional short source-case phrase for 3D emphasis
  - with --auto-hook a missing hook = last 2 words of the line (a draft; review it)
Inputs (pick one):
  --lrc song.lrc          line starts from [mm:ss.xx] tags (best)
  --srt song.srt          line start/end from SRT cues; '|' hook syntax allowed in cue text
  --lyrics l.txt --even START END   rough even spread (draft only)
Word times are spread by character count inside each line (use align_lyrics.py for real word times).

  python3 make_timing.py --lrc song.lrc --duration 52.1 --auto-hook --out work/timing.json
"""
import argparse, json, re, sys, math
from pathlib import Path

def validate_timing(data):
    """Reject incomplete or ambiguous timelines before rendering."""
    duration = data['duration']
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError('duration must be positive and finite')
    previous = 0
    for ln in data['lines']:
        st, en = ln['start'], ln['end']
        if not all(math.isfinite(t) for t in (st, en)) or not 0 <= st < en <= duration:
            raise ValueError('lyric cue outside timeline or empty')
        if st < previous - 0.001:
            raise ValueError('overlapping lyric cues; review or merge simultaneous vocals')
        if not ln['text'].strip(): raise ValueError('empty lyric text')
        previous = en
        tail = st
        for w in ln.get('words', []):
            if not all(math.isfinite(w[k]) for k in ('start', 'end')) or not st <= w['start'] < w['end'] <= en + .001 or w['start'] < tail - .001:
                raise ValueError('invalid or overlapping word timing')
            tail = w['end']
        if ln.get('hook'):
            hs, he = ln.get('hook_start', st), ln.get('hook_end', en)
            if not st <= hs < he <= en: raise ValueError('hook outside lyric cue')
    return data

def ts(s):  # 01:23.45 or 00:01:23,450
    s = s.replace(",", ".")
    p = [float(x) for x in s.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]

def parse_lrc(path):
    rows = []
    content = Path(path).read_text(encoding='utf-8-sig')
    offset = re.search(r'\[offset:([+-]?\d+)\]', content, re.I)
    offset = int(offset.group(1)) / 1000 if offset else 0
    for ln in content.splitlines():
        tags = list(re.finditer(r'\[(\d+:\d+(?:\.\d+)?)\]', ln))
        if not tags: continue
        text = ln[tags[-1].end():].strip()
        if text:
            rows.extend([ts(m.group(1)) + offset, None, text] for m in tags)
    return rows

def parse_srt(path):
    rows = []
    for blk in re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip()):
        L = [x for x in blk.splitlines() if x.strip()]
        for i, x in enumerate(L):
            m = re.match(r"(\S+)\s*-->\s*(\S+)", x)
            if m:
                rows.append([ts(m.group(1)), ts(m.group(2)), " ".join(L[i + 1:]).strip()]); break
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lrc"); ap.add_argument("--srt")
    ap.add_argument("--lyrics"); ap.add_argument("--even", nargs=2, type=float)
    ap.add_argument("--duration", type=float, required=True, help="song/video length in seconds")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--auto-hook", action="store_true")
    ap.add_argument("--max-line", type=float, default=float('inf'), help="optional display cap (seconds)")
    ap.add_argument("--out", default="timing.json")
    a = ap.parse_args()

    if a.lrc: rows = parse_lrc(a.lrc)
    elif a.srt: rows = parse_srt(a.srt)
    elif a.lyrics and a.even:
        L = [x.strip() for x in open(a.lyrics, encoding="utf-8") if x.strip()]
        s0, s1 = a.even; step = (s1 - s0) / max(1, len(L))
        rows = [[s0 + i * step, s0 + (i + 1) * step, t] for i, t in enumerate(L)]
        print("WARNING: --even is a rough draft; real timing needs LRC/SRT or align_lyrics.py", file=sys.stderr)
    else:
        sys.exit("give --lrc, --srt, or --lyrics with --even START END")

    rows.sort(key=lambda r: r[0])
    if not rows: sys.exit('no lyric cues found')
    lines = []
    for i, (st, en, raw) in enumerate(rows):
        text, _, hook = raw.partition("|"); text, hook = text.strip(), hook.strip()
        nxt = rows[i + 1][0] if i + 1 < len(rows) else a.duration
        if en is None: en = min(nxt, st + a.max_line)
        words = text.split()
        if not hook and a.auto_hook and words:
            hook = " ".join(words[-2:]).strip(" ,.!?-")
        wts = [len(w) + 1 for w in words]; tot = float(sum(wts)) or 1.0
        span = (en - st) * 0.92  # leave a tail so the last word is not cut at the next cue
        t = st; wl = []
        for w, k in zip(words, wts):
            d = span * k / tot; wl.append({"w": w, "start": round(t, 3), "end": round(t + d, 3)}); t += d
        lines.append({"i": i, "start": round(st, 3), "end": round(en, 3), "text": text,
                      "hook": hook, "words": wl, "frame": int(round(st * a.fps)) + 1})
    gaps = [{"start": lines[k]["end"], "end": lines[k + 1]["start"]} for k in range(len(lines) - 1)
            if lines[k + 1]["start"] - lines[k]["end"] > 2.5]
    data = {"fps": a.fps, "duration": a.duration, "lines": lines, "instrumental_gaps": gaps,
            "word_timing": "approximate", "review_status": "unreviewed", "timing_source": "even-draft" if a.even else "supplied-cues"}
    try: validate_timing(data)
    except ValueError as e: sys.exit(str(e))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"{len(lines)} lines, {sum(1 for l in lines if l['hook'])} with 3D hook, {len(gaps)} instrumental gaps -> {a.out}")

if __name__ == "__main__":
    main()
