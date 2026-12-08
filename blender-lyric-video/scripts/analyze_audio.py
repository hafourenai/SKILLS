#!/usr/bin/env python3
"""Beat grid, bar grid and set boundaries for a song.

  python3 analyze_audio.py song.mp3 --sets 4 --out work/beats.json [--bpm 129]

Output JSON: bpm, duration, beats[], downbeats[], bar_seconds, sets[{index,start,end}],
energy_lift_at, energy_1s[]. Set cuts = suggestions (see strategy in the code). Downbeat phase is a heuristic (strongest onset
every 4th beat) - confirm by ear if the cuts feel off by one beat.
Needs: pip install librosa numpy soundfile ; ffmpeg on PATH.
"""
import argparse, json, os, subprocess, sys, tempfile

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--sets", type=int, default=4, help="number of visual sets (cuts = sets-1)")
    ap.add_argument("--beats-per-bar", type=int, default=4, help="reviewed grouping, not automatic meter detection")
    ap.add_argument("--free-time", action="store_true", help="phrase-led timing without a beat grid")
    ap.add_argument("--bpm", type=float, default=None, help="force tempo if detection is wrong (half/double)")
    ap.add_argument("--min-set", type=float, default=5.0, help="minimum seconds per set")
    ap.add_argument("--timing", help="timing.json: snap cuts to lyric-line starts")
    ap.add_argument("--out", default="beats.json")
    a = ap.parse_args()
    if a.sets < 1 or a.min_set <= 0 or a.beats_per_bar < 1 or (a.bpm is not None and a.bpm <= 0):
        sys.exit('sets, min-set, beats-per-bar and bpm must be positive')
    try:
        import librosa, numpy as np
    except ImportError:
        sys.exit("Missing deps. Run: pip install librosa numpy soundfile")

    fd, tmp = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.audio, "-vn", "-ac", "1", "-ar", "22050", tmp], check=True)
    y, sr = librosa.load(tmp, sr=22050); os.remove(tmp)
    dur = len(y) / sr

    kw = {"bpm": a.bpm} if a.bpm else {}
    tempo, bf = librosa.beat.beat_track(y=y, sr=sr, **kw)
    bpm = float(np.atleast_1d(tempo)[0])
    beats = librosa.frames_to_time(bf, sr=sr)
    n = min(a.sets, max(1, int(dur / a.min_set)))
    if a.free_time or len(beats) < max(8, a.beats_per_bar * 2) or float(np.max(np.abs(y))) < 1e-6:
        edges = np.linspace(0, dur, n + 1)
        out = {'bpm': None, 'duration': round(dur, 3), 'beats': [], 'downbeats': [],
               'bar_seconds': None, 'energy_lift_at': None, 'energy_1s': [],
               'sets': [{'index': i, 'start': round(float(edges[i]), 3), 'end': round(float(edges[i+1]), 3)} for i in range(n)],
               'note': 'No reliable beat grid; provisional equal sections, review lyric phrases before rendering'}
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, 'w', encoding='utf-8') as f: json.dump(out, f, indent=2)
        print('Phrase-led fallback ->', a.out)
        return

    onset = librosa.onset.onset_strength(y=y, sr=sr)
    meter = a.beats_per_bar
    phase = int(np.argmax([onset[bf[p::meter][bf[p::meter] < len(onset)]].mean() for p in range(meter)]))
    down = beats[phase::meter]
    bar = meter * 60.0 / bpm

    # --- set boundaries -------------------------------------------------------
    # Music is often homogeneous, so cuts are not always visible in the audio. Strategy:
    # 1) ideal cuts = even split; 2) pull each to the strongest beat-synced novelty peak inside
    # +-8% of the song (keeps sets balanced); 3) snap to a downbeat; 4) if timing.json is given, snap to the nearest
    # lyric-line start within 2 bars (the reference video cuts on lyric phrases).
    def z(x): return (x - x.mean(1, keepdims=True)) / (x.std(1, keepdims=True) + 1e-9)
    mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13); ch = librosa.feature.chroma_cqt(y=y, sr=sr)
    rm = librosa.feature.rms(y=y); ce = librosa.feature.spectral_centroid(y=y, sr=sr)
    F = np.vstack([z(np.vstack([mf, ch])), 3 * z(rm), 3 * z(ce)])
    S = librosa.util.sync(F, bf, aggregate=np.mean)          # col j starts at beats[j-1]
    Wn = 12; nov = np.zeros(S.shape[1])
    for j in range(Wn, S.shape[1] - Wn):
        nov[j] = np.linalg.norm(S[:, j - Wn:j].mean(1) - S[:, j:j + Wn].mean(1))
    col_t = np.concatenate([[0.0], beats])[: S.shape[1]]
    lyric_starts = []
    if a.timing:
        lyric_starts = [l["start"] for l in json.load(open(a.timing, encoding="utf-8"))["lines"]]
    cuts = []
    for i in range(1, n):
        ideal = dur * i / n; win = 0.08 * dur
        sel = [j for j in range(len(col_t)) if abs(col_t[j] - ideal) <= win and nov[j] > 0]
        t0 = float(col_t[max(sel, key=lambda j: nov[j])]) if sel else ideal
        t0 = float(down[np.argmin(np.abs(down - t0))])
        if lyric_starts:
            near = min(lyric_starts, key=lambda ls: abs(ls - t0))
            if abs(near - t0) <= 2 * bar: t0 = float(near)
        low = (cuts[-1] if cuts else 0) + a.min_set
        high = dur - (n - i) * a.min_set
        cuts.append(min(high, max(low, t0)))
    edges = [0.0] + cuts + [dur]
    sets = [{"index": i, "start": round(edges[i], 3), "end": round(edges[i + 1], 3)} for i in range(n)]
    energy_lift = None
    e = librosa.util.sync(rm, bf[::meter], aggregate=np.mean)[0]
    if len(e) > 3:
        k = int(np.argmax(np.diff(e))); energy_lift = round(float(beats[::meter][min(k + 1, len(beats[::meter]) - 1)]), 2)

    rms = librosa.feature.rms(y=y)[0]; t = librosa.times_like(rms, sr=sr)
    energy = [round(float(rms[(t >= s) & (t < s + 1)].mean()), 4) for s in range(int(dur))]

    out = {"bpm": round(bpm, 2), "duration": round(dur, 3), "bar_seconds": round(bar, 3),
           "beats": [round(float(b), 3) for b in beats], "downbeats": [round(float(b), 3) for b in down],
           "sets": sets, "energy_lift_at": energy_lift, "energy_1s": energy,
           "note": "set cuts are SUGGESTIONS - override in storyboard.json if the edit needs it"}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1)
    print(f"bpm={bpm:.1f} duration={dur:.1f}s bar={bar:.2f}s")
    for s in sets: print(f"  set {s['index']+1}: {s['start']:.2f} -> {s['end']:.2f}")
    if energy_lift: print(f"  energy lift (verse -> full) at ~{energy_lift}s - good place for a cut")
    print("wrote", a.out)

if __name__ == "__main__":
    main()
