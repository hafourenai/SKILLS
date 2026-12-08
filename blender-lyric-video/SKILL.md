---
name: blender-lyric-video
description: Create polished, song-adaptive lyric videos from just lyrics and an audio file. The agent develops the visual concept, aligns lyrics to vocals, builds cinematic scenes and typography in Blender, reviews motion previews, and delivers a verified MP4. Use for lyric videos, video lirik, animated lyrics, 3D music edits, and song visualizers across genres and languages. Neon is an optional style, not the default. Supports plain lyrics, LRC and SRT; landscape or portrait composition.
compatibility: Blender 5.x recommended for live MCP creation, official MCP for Blender add-on/server, ffmpeg/ffprobe with subtitle rendering, Python with numpy/Pillow/librosa/soundfile. Plain lyric alignment additionally needs stable-ts and a compatible model environment. Discover and verify available Blender MCP tools before production.
metadata:
  audience: video-creators
  workflow: song-adaptive-lyric-production
---

# Song-adaptive lyric video

Turn **lyrics + music audio** into a visually directed lyric video. The user need not supply timestamps,
a theme, a storyboard, props, or credits. Choose these production decisions from the song and lyrics.
The objective is emotional fit, readable typography, accurate timing and polished motion—not maximal effects.

## Non-negotiable rules

- Preserve the user's lyrics, language, case and repeated lines. Do not invent, translate or censor words.
  Treat bracketed section labels separately from sung text; preserve the original input unchanged.
- Do not claim to have listened when audio audition is unavailable. Measured energy and lyric interpretation
  are provisional evidence; disclose missing listening/sync review in the delivery report.
- Use supplied assets or appropriately licensed assets; never copy reference watermarks or creator credits.
- Do not silently substitute another song, truncate missing lyrics, or label estimated timing as vocal alignment.
- Neon, uppercase, chrome, cars, four sets, letterbox, flashes, watermark and end cards are optional.
- Preserve reviewed timing JSON. Never recreate it during post-production unless explicitly requested.
- The user's Blender process is the **authoritative live scene**. When MCP is connected, implement the visual design directly in that Blender instance; do not stop at a written plan or a script on disk. Headless Blender is for final frame rendering or an explicitly requested offline build, not a silent substitute for live design iteration.
- Never call `bpy.ops.wm.read_factory_settings`; use `reset_scene()` only when the user explicitly approves clearing the current scene. Otherwise inspect the scene first and add/use a clearly named collection; preserve unrelated user objects and unsaved work.
- Long animation renders run outside MCP after saving a confirmed `.blend`; use MCP for scene construction, look-development and short visual checks. Do not block MCP with animation renders.
- A technical PASS is not a creative or sync approval. Follow `references/quality-gates.md`.
- Real Blender rendering, model inference and multilingual shaping require target-machine validation;
  automated pipeline tests alone cannot prove them.

## 0. Intake and preflight

Ask **once, only for missing required inputs**: an audio file and the lyrics (plain text, TXT, LRC or SRT).
When both are supplied, proceed. Optional requests about format, reference style or credits override defaults.
Do not require a questionnaire or approval between routine stages.

Defaults: full audio duration, 1920×1080, 24 fps, no watermark/credits, full-frame picture,
line subtitles until word timing is trustworthy. Use 1080×1920 when the requested destination is vertical.
Choose a language from the supplied lyrics; ask only if genuinely ambiguous and needed for alignment.
For multilingual songs, inspect alignment per language/section; do not claim every script/model is supported.

Read `references/style-guide.md` and `references/quality-gates.md` before creative decisions.
Check audio readability/duration, output disk space, installed fonts/glyphs, rendering access and Python dependencies.
Use an isolated Python environment where needed. Consult current dependency docs before changing library calls.
### Blender MCP is the primary scene authoring route

Use the OpenCode MCP server named `blender` and tools exposed by the actual current server. Tool names vary by upstream version; discover them instead of guessing. The live Blender API is available through `execute_blender_code`, so the agent can design and create meshes, curves, text, materials, lights, collections, cameras, animation, compositor nodes, render settings and save files with `bpy`.

Connection preflight, in order:
1. Call `get_addon_status`; require a reachable add-on and record Blender/add-on versions and capabilities.
2. Call `get_scene_info` with `settings` and inspect objects, active file, camera, render state and current frame. If status calls fail, do not proceed as if Blender is connected.
3. Locate scene helper code and assets on the **Blender machine**. MCP executes Python inside Blender; OpenCode paths and machine-local filesystem paths may differ. Check absolute paths exist from Blender Python before `exec(open(...).read())` or importing assets.
4. Select the available visual inspection tool (`look` on current upstream, or the version's screenshot tool). Test it on the existing scene before depending on screenshots.
5. Save a recovery `.blend` before structural edits. Work non-destructively in a new named collection by default; never clear, factory-reset, delete unrelated objects, or overwrite a user's file without explicit consent.

Implementation loop: **inspect → create a small coherent block directly with Blender MCP → inspect scene info → visualize → adjust → save**. Keep individual tool calls short; split large builds into repeatable, named operations. After each scene/look-development iteration, actually inspect the Blender result; do not rely on intended code output. Keep Blender interaction, scene saving and frame rendering as separate tasks. Build procedural geometry yourself when there is no suitable licensed asset; query asset tools only if they are present and enabled. Never assume optional image/video/3D generation services are available or free.

Use the live Blender API for scene design and saving. Use the installed local Blender CLI only for offline frame batches from a saved scene; external scripts, font/audio files and output directories must exist on the same machine as that CLI. If the MCP is unavailable, explain that live Blender editing is blocked and give the user the concrete connection step needed; use headless Blender only as a clearly disclosed fallback, never claim it was edited live.

Create `PROJ/{audio,work,frames,out,qc,assets}` and copy `assets/storyboard.example.json` to `PROJ/storyboard.json`.
`SK` is this skill directory. Resolve all external paths absolutely and quote paths with spaces.
The example is a schema-shaped planning aid, not a ready-to-render scene.
Prepare any requested audio excerpt **before** alignment/analysis; audio, lyrics, hooks and frames share time zero.
Frame 1 = 0 seconds. Do not apply a second audio offset during assembly.

## 1. Establish the lyric timeline

For plain lyrics, use forced alignment as the primary path:

```text
python SK/scripts/align_lyrics.py PROJ/audio/song.mp3 PROJ/audio/lyrics.txt --lang LANGUAGE --fps 24 --out PROJ/work/timing.json
```

This writes source-preserving lines and aligned words directly to JSON. Check all lines and repetitions survived.
Zero-length words, mismatched text, missing lines or overlapping cues require correction; never zip away a mismatch.
Review intro silence, fast phrases, sustained notes, chorus repeats and outro. Model timestamps are estimates until audited.
For difficult mixes, consider a vocal stem for alignment, but retain the original audio for the final soundtrack.
If alignment fails, retry only the affected section with reviewed segmentation or use supplied timestamps.
Ask for timing only when this cannot be resolved autonomously. Even spacing is a draft, not a final substitute.

For supplied LRC/SRT:

```text
python SK/scripts/make_timing.py --lrc PROJ/audio/song.lrc --duration SECONDS --fps 24 --out PROJ/work/timing.json
```

Use `--srt` instead for SRT. These provide line cues; generated word timings are explicitly approximate.
Use `line` subtitle mode unless actual word timings have been aligned or reviewed. Do not infer word accuracy from LRC.
Instrumental backing plus lyrics has no vocal reference: compose phrase timing as a clearly described artistic draft,
then review it as authored timing. No fabricated claim of vocal synchronization.

Hooks are optional, short exact phrases from the lyrics. Set `hook_start`/`hook_end` to their actual sung interval.
Do not populate every line automatically. Use `--auto-hook` only for candidate selection, then review the candidates.
Keep non-space-delimited scripts intact; preserve source case. If segmentation is uncertain, display complete phrases.

## 2. Develop the creative direction and shot plan

Analyze musical accents and energy with `scripts/analyze_audio.py`; choose the scene count from song structure.
Use `--sets N`, reviewed `--beats-per-bar N`, or `--free-time` for phrase-led music.
Beat groups and proposed boundaries are heuristics, not detected verse/chorus labels or guaranteed downbeats.
One scene is valid. Slow music may need a long hold; dense music may need restrained cameras so lyrics remain readable.

Write a concise brief in the reply and storyboard:
1. Meaning and emotional arc of the lyrics.
2. One coherent visual concept and a recurring motif.
3. Palette, lighting, materials, texture and typography.
4. Scenes and the musical/lyrical reason for each change.
5. How chorus repetitions evolve rather than simply repeat.
6. Text placement, camera pacing and transition language.
7. Imported versus procedural assets, and render budget.

Read `references/creative-direction.md` for executable direction choices and anti-template checks.
Write timed shots with camera intent, lyric-safe area, motif evolution and transition—not just scene names.
Avoid arbitrary props and decorative filler. Use simple, carefully composed geometry when good assets are unavailable.

## 3. Look development, then animation

Read `references/blender-recipes.md`. Its A–D sets are **neon examples only**; use them only for a matching brief.
Use helpers in `scripts/blender/bl_lib.py` for text, cameras and scene construction; override stylistic defaults.
Pass explicit duration, output size and `bar_ratio` to `setup_render`. Make picture height agree with composition.
No unconditional glowing floor, particles, tilted camera or camera change every two seconds.

Build a representative scene and render stills before expanding the world. In the live Blender instance use MCP to create named collections, geometry, materials, lights, cameras and text; after each coherent block query scene info and use `look`/the available viewport tool. Inspect lighting, hierarchy, materials, silhouette, scene scale and actual glyph rendering. Text should be a designed part of the composition, not an afterthought. Isolate collections/worlds/lighting between sets; check cross-scene reflection contamination. Save a recovery `.blend` before edits and the working project after look-development/each completed set. Inspect 2–3 frames per scene, all new text treatments and transition boundaries through the live Blender tools.

Animate with intention: easing, motivated push/orbit/hold, depth and controlled secondary motion.
Do not blur the lyric layer or let a fast transition consume the time needed to read a phrase.
Check text bounds throughout camera motion. Hooks follow their phrase times and should remain readable;
omit a short hook instead of extending it into the next lyric/scene.
Use a separate glyph-tested text overlay when the desired 3D text treatment cannot render a script correctly.

## 4. Motion preview and production render

Render a low-resolution preview of a representative quiet passage, dense passage, chorus and transition
(usually 8–15 seconds each; shorter when the song is short). Review moving footage, not only screenshots.
Apply the quality gates, make targeted fixes and re-render changed previews. Document unresolved limits honestly.
If inspection/playback tools are unavailable, mark motion and sync review as incomplete.

Benchmark several representative full-resolution frames. Estimate remaining time and disk needs from measured values.
Tell the user the estimate before the long render; do not promise a fixed render speed.
Use separate frame directories for draft/final and new scene revisions. The render helper checks a scene/settings
fingerprint before reusing frames. A saved scene change requires a fresh frame directory or explicit overwrite.
Run the final render as a background CLI process; do not block MCP with animation rendering.

## 5. Post-production

```text
python SK/scripts/run_post.py PROJ/storyboard.json --draft
python SK/scripts/run_post.py PROJ/storyboard.json
```

`run_post.py` preserves existing timing, otherwise selects lyrics/LRC/SRT from the storyboard.
It exports subtitles, assembles frames/audio, verifies the MP4 and writes a contact sheet.
Draft output is separate (`video.draft.mp4`) and still receives technical QC.
Configure `style.subtitle_mode` as `line`, `build`, `fill`, or `none`; word modes require aligned/reviewed words.
Use `paths.fonts` for a font directory. Test actual glyph shaping, line length and contrast in rendered frames.
Subtitle exporter does not automatically solve typography: rephrase line breaks without changing words and review timing.
No-bar and letterboxed compositions are both valid. Letterbox, fades and flashes must be explicitly chosen.
Frame gaps and audio/frame duration mismatch block composition rather than silently shortening the music.

## 6. Final gates and handoff

Require technical PASS, complete lyric coverage, reviewed motion samples, readable text and inspected sync.
Record observations in `qc/review.json` following `references/quality-gates.md`. Never invent approvals or metrics.
If only technical checks ran, report a technical draft/unreviewed export, not a finished polished video.
Deliver the MP4, contact sheet and editable scene/storyboard/timing paths. Summarize concept, specs, timing method,
what was actually verified, and any remaining limitations. Do not claim universal quality or perfect alignment.

## Optional fast fallback

`scripts/threejs/` is a legacy stylized neon draft renderer, not a universal final-quality replacement.
Use it only when the user accepts that look/quality or requests a quick draft; inspect its README and output.
Otherwise resolve Blender access or report the blocker instead of silently downgrading the result.

## References and implementation

- `references/style-guide.md`, `creative-direction.md`, `quality-gates.md`: direction and acceptance criteria.
- `references/blender-recipes.md`: helpers, optional neon scenes, render and troubleshooting.
- `references/reference-analysis.md`: optional neon reference analysis, not the universal brief.
- `references/mcp-setup.md`: official Blender MCP installation, connection and security setup; `references/live-blender.md`: direct Blender authoring protocol.
- `assets/storyboard.example.json`: neutral starting contract; `storyboard.neon.json`: optional legacy neon example.
- `scripts/make_timing.py`, `align_lyrics.py`, `analyze_audio.py`: timing and analysis.
- `scripts/karaoke_ass.py`, `compose.py`, `verify_video.py`, `run_post.py`: output pipeline.
- `tests/README.md`: tested scope and known validation limits.
