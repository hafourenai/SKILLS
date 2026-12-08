#!/usr/bin/env python3
"""Storyboard -> timing (when missing), subtitles, MP4 and technical QC.

Plain lyrics are aligned automatically. Existing reviewed timing is preserved.
--draft writes a separate video.draft.mp4; --redo-timing explicitly rebuilds timing.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from make_timing import validate_timing

HERE = Path(__file__).resolve().parent


def run(name, *args):
    subprocess.run([sys.executable, '-B', str(HERE / name), *map(str, args)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('storyboard'); ap.add_argument('--draft', action='store_true')
    ap.add_argument('--redo-timing', action='store_true')
    a = ap.parse_args()
    base = Path(a.storyboard).resolve().parent
    sb = json.loads(Path(a.storyboard).read_text(encoding='utf-8'))
    paths, v, st = sb['paths'], sb['video'], sb.get('style', {})
    p = lambda k: str((base / paths[k]).resolve())
    duration = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                     'format=duration', '-of', 'csv=p=0', p('audio')]))
    mode = st.get('subtitle_mode', 'line')
    timing = Path(p('timing')); timing.parent.mkdir(parents=True, exist_ok=True)
    if a.redo_timing or not timing.exists():
        if mode == 'none' and not any(paths.get(k) for k in ('lrc', 'srt', 'lyrics')):
            timing.write_text(json.dumps({'duration': duration, 'fps': v['fps'], 'lines': []}), encoding='utf-8')
        elif paths.get('lrc') or paths.get('srt'):
            kind = 'lrc' if paths.get('lrc') else 'srt'
            run('make_timing.py', '--' + kind, p(kind), '--duration', duration, '--fps', v['fps'], '--out', timing)
        elif paths.get('lyrics'):
            language = sb.get('language')
            if not language: sys.exit('Set storyboard.language from the supplied lyrics before alignment')
            run('align_lyrics.py', p('audio'), p('lyrics'), '--lang', language, '--fps', v['fps'], '--out', timing)
        else: sys.exit('Provide lyrics, LRC, SRT, or an existing timing.json')
    data = validate_timing(json.loads(timing.read_text(encoding='utf-8')))
    if abs(data['duration'] - duration) > 1 / v['fps']:
        sys.exit('Timing and prepared audio duration differ; rebase the timeline first')
    if data.get('fps', v['fps']) != v['fps']: sys.exit('Timing fps differs from storyboard fps')
    if not a.draft and data.get('timing_source') == 'even-draft':
        sys.exit('Even timing is draft only; align or supply reviewed cues')
    if mode != 'none' and not data['lines']: sys.exit('No lyrics for requested subtitle mode')
    bar = v.get('bar_ratio', 0)
    subargs = ['--w', v['w'], '--h', v['h'], '--bar-ratio', bar, '--font', st.get('font', 'Arial'),
               '--font-scale', st.get('font_scale', 1), '--mode', mode, '--watermark', st.get('watermark', ''), '--out', p('ass')]
    if a.draft: subargs.append('--allow-approximate')
    run('karaoke_ass.py', timing, *subargs)
    out = Path(p('out'))
    if a.draft: out = out.with_name(out.stem + '.draft' + out.suffix)
    args = ['--frames', p('frames'), '--audio', p('audio'), '--ass', p('ass'), '--out', out,
            '--w', v['w'], '--h', v['h'], '--fps', v['fps'], '--bar-ratio', bar,
            '--fade-in', st.get('fade_in', 0), '--fade-out', st.get('fade_out', 0)]
    for t in st.get('flashes', []): args += ['--flash', t]
    if paths.get('fonts'): args += ['--fontsdir', p('fonts')]
    if a.draft: args.append('--draft')
    run('compose.py', *args)
    w, h = v['w'], v['h']
    if a.draft: w, h = (w // 2) // 2 * 2, (h // 2) // 2 * 2
    run('verify_video.py', out, '--w', w, '--h', h, '--fps', v['fps'], '--duration', duration,
        '--bar-ratio', bar, '--sheet', out.with_suffix('.contact_sheet.png'))
    print('Technical checks complete. Visual quality and vocal sync require preview review.')


if __name__ == '__main__': main()
