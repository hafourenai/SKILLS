#!/usr/bin/env python3
"""Align supplied lyrics to vocals, preserving lines and real word timestamps.

python align_lyrics.py song.mp3 lyrics.txt --lang id --out work/timing.json
Requires stable-ts. Model inference and vocal sync must be verified on target audio.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from make_timing import validate_timing


def compact(text):
    return ''.join(text.split())


def aligned_data(raw, result, duration, fps):
    if result is None: raise ValueError('alignment failed')
    segments = [s for s in result.segments if s.text.strip()]
    if len(segments) != len(raw):
        raise ValueError('alignment changed line count; no output written; review segmentation')
    lines = []
    for i, (source, segment) in enumerate(zip(raw, segments)):
        text, _, hook = source.partition('|')
        text, hook = text.strip(), hook.strip()
        if compact(segment.text) != compact(text):
            raise ValueError(f'alignment changed source text on line {i + 1}')
        words = [{'w': w.word, 'start': float(w.start), 'end': float(w.end)} for w in segment.words]
        if not words or compact(''.join(w['w'] for w in words)) != compact(text):
            raise ValueError(f'incomplete words on line {i + 1}')
        lines.append({'i': i, 'text': text, 'hook': hook, 'start': words[0]['start'],
                      'end': words[-1]['end'], 'words': words,
                      'frame': round(words[0]['start'] * fps) + 1})
    return validate_timing({'fps': fps, 'duration': duration, 'lines': lines,
                           'word_timing': 'aligned', 'word_join': 'source',
                           'review_status': 'unreviewed', 'timing_source': 'forced-alignment'})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio'); ap.add_argument('lyrics')
    ap.add_argument('--lang', required=True, help='language inferred from supplied lyrics; do not default to Indonesian')
    ap.add_argument('--model', default='small'); ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--out', default='timing.json')
    a = ap.parse_args()
    try: import stable_whisper
    except ImportError: sys.exit('Plain lyric alignment requires stable-ts in this Python environment')
    raw = [x.strip() for x in Path(a.lyrics).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
    if not raw: sys.exit('empty lyrics')
    duration = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                     'format=duration', '-of', 'csv=p=0', a.audio]))
    model = stable_whisper.load_model(a.model)
    result = model.align(a.audio, '\n'.join(x.partition('|')[0].strip() for x in raw),
                         language=a.lang, original_split=True, remove_instant_words=False)
    try: data = aligned_data(raw, result, duration, a.fps)
    except ValueError as e: sys.exit(str(e))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Aligned timing written; review vocal sync before final:', a.out)


if __name__ == '__main__': main()
