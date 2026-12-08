"""Regression and small real post-production tests. Run with unittest discover.

Integration cases need ffmpeg/ffprobe, numpy, Pillow and librosa; no Blender/model download.
"""
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zlib
from types import SimpleNamespace

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / 'blender'))
from align_lyrics import aligned_data
from render_cache import prepare_cache


class PipelineTests(unittest.TestCase):
    def setUp(self):
        base = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir())) / "Temp" / "opencode"
        base.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=base)
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def run_script(self, name, *args, success=True):
        p = subprocess.run([sys.executable, '-B', str(SCRIPTS / name), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if success: self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        else: self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        return p

    def test_lrc_repeats_offset_and_source_case(self):
        p = self.root / "song.lrc"
        p.write_text("[offset:100]\n[00:00.00][00:02.00]Tetap di sini | di sini\n", encoding="utf-8")
        out = self.root / "timing.json"
        self.run_script("make_timing.py", "--lrc", p, "--duration", 4, "--out", out)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual([x["start"] for x in data["lines"]], [0.1, 2.1])
        self.assertEqual(data["lines"][0]["hook"], "di sini")
        self.assertEqual(data["word_timing"], "approximate")

    def test_overlapping_srt_rejected(self):
        p = self.root / "song.srt"
        p.write_text("1\n00:00:00,000 --> 00:00:03,000\nOne\n\n2\n00:00:02,000 --> 00:00:04,000\nTwo\n", encoding="utf-8")
        self.run_script("make_timing.py", "--srt", p, "--duration", 4, "--out", self.root / "bad.json", success=False)

    def test_alignment_preserves_word_times_and_rejects_loss(self):
        word = lambda text, start, end: SimpleNamespace(word=text, start=start, end=end)
        segment = SimpleNamespace(text='Stay here', words=[word('Stay', .2, .7), word(' here', 1.2, 2)])
        result = SimpleNamespace(segments=[segment])
        data = aligned_data(['Stay here | here'], result, 3, 24)
        self.assertEqual(data['lines'][0]['words'][1]['start'], 1.2)
        self.assertEqual(data['lines'][0]['text'], 'Stay here')
        with self.assertRaises(ValueError): aligned_data(['Stay here', 'Again'], result, 3, 24)
        with self.assertRaises(ValueError): aligned_data(['Different words'], result, 3, 24)
        segment.words[1].end = segment.words[1].start
        with self.assertRaises(ValueError): aligned_data(['Stay here'], result, 3, 24)

    def test_word_mode_rejects_approximation_and_preserves_gaps(self):
        p = self.root / 'timing.json'
        data = {'duration': 3, 'word_timing': 'approximate', 'lines': [
            {'text': 'Stay here', 'start': 0, 'end': 3, 'words': [
                {'w': 'Stay', 'start': .2, 'end': .7}, {'w': 'here', 'start': 1.2, 'end': 2}]}]}
        p.write_text(json.dumps(data), encoding='utf-8')
        out = self.root / 'subs.ass'
        self.run_script('karaoke_ass.py', p, '--mode', 'fill', '--out', out, success=False)
        data['word_timing'] = 'aligned'; p.write_text(json.dumps(data), encoding='utf-8')
        self.run_script('karaoke_ass.py', p, '--mode', 'fill', '--out', out)
        text = out.read_text(encoding='utf-8')
        self.assertIn(r'{\k20}', text)
        self.assertIn(r'{\k50}', text)

    def test_render_cache_rejects_stale_frames_and_removes_placeholders(self):
        scene = self.root / 'scene.blend'; scene.write_bytes(b'first scene')
        prefix = self.root / 'frames' / 'f_'
        prepare_cache(scene, prefix, {'scale': 100})
        frame = prefix.parent / 'f_0001.png'; frame.write_bytes(b'completed frame')
        placeholder = prefix.parent / 'f_0002.png'; placeholder.touch()
        prepare_cache(scene, prefix, {'scale': 100})
        self.assertFalse(placeholder.exists())
        self.assertTrue(frame.exists())
        scene.write_bytes(b'revised scene')
        with self.assertRaises(ValueError): prepare_cache(scene, prefix, {'scale': 100})
        self.assertTrue(frame.exists())
        prepare_cache(scene, prefix, {'scale': 100}, overwrite=True)
        self.assertFalse(frame.exists())

    def test_line_subtitle_without_words_preserves_unicode(self):
        p = self.root / "timing.json"
        p.write_text(json.dumps({"duration": 2, "lines": [{"start": 0, "end": 2, "text": "夜の歌 — kembali"}]}), encoding="utf-8")
        out = self.root / "subs.ass"
        self.run_script("karaoke_ass.py", p, "--mode", "line", "--bar-ratio", 0, "--out", out)
        self.assertIn("夜の歌 — kembali", out.read_text(encoding="utf-8"))

    def fixtures(self):
        frames = self.root / "frames"
        frames.mkdir()
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 160, 90, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress((b"\0" + bytes([40, 80, 120]) * 160) * 90)) + chunk(b"IEND", b"")
        for i in range(1, 49): (frames / f"f_{i:04d}.png").write_bytes(png)
        audio = self.root / "song.wav"
        with wave.open(str(audio), "wb") as f:
            f.setparams((1, 2, 22050, 0, "NONE", "not compressed")); f.writeframes(b"\0\0" * 44100)
        return audio

    def storyboard(self, mode="none", bars=0):
        return {"paths": {"audio": "song.wav", "timing": "work/timing.json", "ass": "work/subs.ass", "frames": "frames/f_%04d.png", "out": "out/video.mp4", "srt": "song.srt"},
                "video": {"w": 160, "h": 90, "fps": 24, "bar_ratio": bars},
                "style": {"subtitle_mode": mode, "font": "Arial", "fade_in": 0, "fade_out": 0}}

    def test_real_post_no_bars_and_srt_with_bars(self):
        self.fixtures()
        (self.root / "song.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nA small song\n", encoding="utf-8")
        sb = self.root / "storyboard.json"
        for mode, bars in [("none", 0), ("line", .1)]:
            sb.write_text(json.dumps(self.storyboard(mode, bars)), encoding="utf-8")
            result = self.run_script("run_post.py", sb)
            self.assertIn("PASS", result.stdout)
        self.run_script("run_post.py", sb, "--draft")
        self.assertTrue((self.root / "out/video.draft.mp4").exists())
        self.assertTrue((self.root / "out/video.mp4").exists())

    def test_real_post_special_character_paths_and_portrait(self):
        self.fixtures()
        (self.root / 'song.srt').write_text('1\n00:00:00,000 --> 00:00:02,000\nStay here\n', encoding='utf-8')
        sb = self.storyboard('line')
        sb['video'].update(w=90, h=160)
        sb['paths']['ass'] = "work/sub's [lyric], final.ass"
        sb['paths']['fonts'] = "font's [local], dir"
        (self.root / sb['paths']['fonts']).mkdir()
        path = self.root / 'storyboard.json'; path.write_text(json.dumps(sb), encoding='utf-8')
        self.assertIn('PASS', self.run_script('run_post.py', path).stdout)

    def test_real_instrumental_and_short_render_rejected(self):
        self.fixtures()
        sb = self.storyboard('none'); del sb['paths']['srt']
        path = self.root / 'storyboard.json'; path.write_text(json.dumps(sb), encoding='utf-8')
        self.assertIn('PASS', self.run_script('run_post.py', path).stdout)
        for i in range(40, 49): (self.root / 'frames' / f'f_{i:04d}.png').unlink()
        failure = self.run_script('run_post.py', path, success=False)
        self.assertIn('frame duration differs', failure.stderr)

    def test_missing_frame_rejected_before_encode(self):
        audio = self.fixtures()
        (self.root / "frames/f_0020.png").unlink()
        p = self.run_script("compose.py", "--frames", self.root / "frames/f_%04d.png", "--audio", audio,
                            "--out", self.root / "bad.mp4", success=False)
        self.assertIn("contiguous", p.stderr)

    def test_silent_track_fallback_and_single_set(self):
        audio = self.fixtures()
        out = self.root / "beats.json"
        self.run_script("analyze_audio.py", audio, "--sets", 1, "--beats-per-bar", 3, "--out", out)
        data = json.loads(out.read_text())
        self.assertEqual(len(data["sets"]), 1)
        self.assertEqual(data["sets"][0]["end"], 2)
        self.assertIsNone(data["bpm"])

    def test_meter_and_dense_scene_boundaries_stay_inside_song(self):
        audio = self.root / "pulse.wav"
        rate, duration = 22050, 18
        samples = bytearray()
        for i in range(rate * duration):
            phase = (i / rate) % .5
            amplitude = 22000 if int(i / rate / .5) % 3 == 0 else 12000
            value = int(amplitude * math.exp(-phase * 70) * math.sin(2*math.pi*220*i/rate))
            samples.extend(struct.pack("<h", value))
        with wave.open(str(audio), "wb") as f:
            f.setparams((1, 2, rate, 0, "NONE", "not compressed")); f.writeframes(samples)
        for extra in [[], ["--free-time"]]:
            out = self.root / "beats.json"
            self.run_script("analyze_audio.py", audio, "--sets", 20, "--beats-per-bar", 3, "--bpm", 120, "--out", out, *extra)
            data = json.loads(out.read_text())
            self.assertEqual(len(data["sets"]), 3)
            self.assertEqual(data["sets"][0]["start"], 0)
            self.assertEqual(data["sets"][-1]["end"], duration)
            for s in data["sets"]: self.assertGreaterEqual(s["end"]-s["start"], 4.999)


if __name__ == "__main__": unittest.main()
