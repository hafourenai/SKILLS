#!/usr/bin/env python3
"""timing.json -> source-preserving line or karaoke subtitles, with optional bars/watermark.

  python3 karaoke_ass.py work/timing.json --w 1920 --h 1080 --out work/subs.ass \
      --font "Montserrat" --watermark "@yourhandle" [--mode build|fill] [--bar-ratio 0.05]

mode line (default): complete phrase, suitable for line cues or uncertain word timing.
mode build (optional reference style): the line grows word by word; sung words are
white, the newest word is dim grey until the next word starts.
mode fill: whole line shown, words fill grey->white with \\kf.
"""
import argparse, json, sys
from pathlib import Path
from make_timing import validate_timing

def t(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def esc(x): return x.replace("\\", "").replace("{", "(").replace("}", ")")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timing"); ap.add_argument("--out", default="subs.ass")
    ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--bar-ratio", type=float, default=0)
    ap.add_argument("--font", default="Montserrat"); ap.add_argument("--font-scale", type=float, default=1.0)
    ap.add_argument("--mode", choices=["line", "build", "fill", "none"], default="line")
    ap.add_argument("--allow-approximate", action="store_true", help="draft only")
    ap.add_argument("--watermark", default=""); ap.add_argument("--no-watermark", action="store_true")
    ap.add_argument("--sung", default="FFFFFF"); ap.add_argument("--unsung", default="9A9A9A")
    a = ap.parse_args()
    data = json.load(open(a.timing, encoding="utf-8"))
    validate_timing(data)
    if a.mode in ('build', 'fill') and data.get('word_timing') not in ('aligned', 'reviewed') and not a.allow_approximate:
        sys.exit('word karaoke needs aligned/reviewed timing; use line mode or draft --allow-approximate')
    W, H = a.w, a.h
    bar = round(H * a.bar_ratio); fs = max(12, round(H * 0.021 * a.font_scale))
    mv = max(2, round((bar - fs * 1.2) / 2)) if bar else round(H * .08)
    bgr = lambda hx: hx[4:6] + hx[2:4] + hx[0:2]
    SUNG, DIM = f"&H00{bgr(a.sung)}&", f"&H00{bgr(a.unsung)}&"
    wm_fs = round(H * 0.028)

    out = [f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n",
           "[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            f"Style: Lyric,{a.font},{fs},{SUNG},{DIM},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{max(1, round(H*.0015))},0,2,{round(W*.08)},{round(W*.08)},{mv},1",
           f"Style: Mark,{a.font},{wm_fs},&H66FFFFFF,&H66FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,0,0,3,{round(W*0.02)},{round(W*0.02)},{bar + round(H*0.03)},1",
           "\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for ln in data["lines"]:
        if a.mode == 'none': continue
        if a.mode == 'line':
            out.append(f"Dialogue: 0,{t(ln['start'])},{t(ln['end'])},Lyric,,0,0,0,,{esc(ln['text'])}")
            continue
        ws = ln.get("words", [])
        if not ws: sys.exit('word karaoke cue has no words')
        joiner = '' if data.get('word_join') == 'source' else ' '
        if a.mode == "fill":
            parts = []
            previous = ln['start']
            for w in ws:
                gap = round((w['start'] - previous) * 100)
                if gap > 0: parts.append(f"{{\\k{gap}}}")
                cs = max(1, round((w["end"] - w["start"]) * 100))
                parts.append(f"{{\\kf{cs}}}{esc(w['w'])}")
                previous = w['end']
            txt = joiner.join(parts)
            out.append(f"Dialogue: 0,{t(ln['start'])},{t(ln['end'])},Lyric,,0,0,0,,{{\\fad(60,120)}}{txt}")
        else:
            for i, w in enumerate(ws):
                st = w["start"] if i else ln["start"]
                en = ws[i + 1]["start"] if i + 1 < len(ws) else ln["end"]
                done = joiner.join(esc(x["w"]) for x in ws[:i])
                txt = (f"{{\\c{SUNG}}}{done}{joiner}" if done else "") + f"{{\\c{DIM}}}{esc(w['w'])}"
                fade = "{\\fad(0,120)}" if i + 1 == len(ws) else ""
                out.append(f"Dialogue: 0,{t(st)},{t(en)},Lyric,,0,0,0,,{fade}{txt}")
    if a.watermark and not a.no_watermark:
        out.append(f"Dialogue: 1,{t(0)},{t(data['duration'])},Mark,,0,0,0,,{esc(a.watermark)}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{a.out}: {len(data['lines'])} lines, mode={a.mode}, font={a.font} {fs}px, bar={bar}px")

if __name__ == "__main__":
    main()
