# Verification

Run `python -B -m unittest discover -s blender-lyric-video/tests -v` from the parent skills directory.
Requires ffmpeg/ffprobe on PATH and numpy, Pillow, librosa in the selected Python environment.

Twelve regression/integration tests cover:
- repeated LRC timestamps, offsets and case preservation;
- rejection of overlapping subtitle cues;
- Unicode line subtitle export without word timings;
- real MP4 composition/QC with and without bars, SRT input, instrumental mode and separate draft output;
- missing-frame rejection;
- silent-audio fallback and a single set;
- three-beat grouping and scene-boundary limits on a synthetic pulse track, plus free-time fallback.
- alignment-result conversion retains word times and rejects dropped lines, changed text and zero-length words;
- word karaoke rejects approximate timings and preserves pauses between aligned words;
- render-cache identity rejects stale frames and removes interrupted empty placeholders;
- real portrait MP4 composition with apostrophes, brackets, spaces and commas in subtitle/font paths;
- instrumental post-production and rejection of a contiguous but incomplete render.

Run in a Python environment with the dependencies above; the system Python may not contain them.
Tests use temporary fixtures and tiny real MP4 files, not downloaded songs or model weights.
The alignment test exercises conversion/validation with synthetic model results, not model inference.
The render-cache test exercises file identity, not Blender rendering.

Real Blender rendering, forced alignment model inference, multilingual font shaping, perceived visual quality
and vocal sync are not validated by these tests. Test those on the target machine and song before final delivery.
See `../references/quality-gates.md` for required creative/motion evidence.
