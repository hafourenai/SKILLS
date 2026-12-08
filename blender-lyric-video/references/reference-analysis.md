# Reference video anatomy (measured from the sample the user supplied)

Source: a 52 s Indonesian "3D lyric edit" built in Blender through Blender MCP. Numbers below were
measured with ffprobe / frame sampling / librosa on that file. Use it as a *style target*; never
reuse its song, lyrics, 3D assets or its creator's watermark.

## Technical spec
| item | value |
|---|---|
| container | MP4, HEVC video + AAC audio |
| size / fps | 1280x720, 24 fps (1250 frames) |
| duration | 52.1 s |
| letterbox | black bars ~36 px top and bottom (5% of height); picture area ~1280x648 (about 1.98:1) |
| tempo | ~129 BPM, bar = 1.86 s |
| audio shape | softer first ~16 s, full energy 16 -> 48 s, quiet tail from ~48 s |
| watermark | creator handle, small bold caps, bottom-right inside the picture, ~60% opacity |

## Timeline
| time (s) | block | notes |
|---|---|---|
| 0.0 - ~1 | black -> fade-in | |
| ~1 - 15.5 | **Set A: glass payphone in a dark alley** | cut is masked by a glowing ring growing to fill the frame |
| 15.5 - 30.2 | **Set B: night drive** | starts exactly at the energy lift (~16 s) |
| 30.2 - 41.1 | **Set C: neon stage** | cut lands on a lyric phrase, not on a musical section change |
| 41.1 - ~47.8 | **Set D: rooftop city** | helicopter + helipad ring |
| ~47.8 - 49 | white-out (overexposed haze) | hides the jump to the end card |
| ~49 - 52.1 | **End card** | 3D title + 3 credit lines over a skyline with the hero vehicle and craft |

Cut logic observed: the first cut sits on the energy lift; the others sit on lyric phrase starts.
The audio itself is homogeneous after ~16 s, so DO NOT expect to find cuts by audio analysis alone -
`analyze_audio.py --timing` snaps suggestions to lyric-line starts for this reason.

## Visual language
**Palette.** Near-black blue base (#03060d), deep navy (#1e3253 - #233c69), violet (#53307e - #654d87),
wine-magenta (#682951), ice white-blue highlights (#bbcbe0 - #c3d0e6), plus saturated neon accents:
electric cyan (~#2fd0ff) and hot pink/magenta (~#ff4fd8). The accents are visual estimates; the rest were sampled.

**Lighting.** Always two coloured rims in opposition (cyan one side, magenta/violet the other), a dim
cool fill, glossy near-black floor that mirrors everything. Emissive tubes/rings supply most of the light.
Strong bloom. Atmospheric haze in set D and the white-out.

**Camera.** The view changes at least every ~2 s. Slow orbits with a dutch tilt (-6 to -10 deg) in A,
tracking + whip pans in B/C with heavy motion blur and radial streaks, forward push in D. Depth of
field is shallow; foreground bokeh orbs and blurred debris sell scale. Letterboxed.

**Sets.**
- A: hero = glass payphone booth centred on a pedestal; brick/grit alley walls, pink-lit roller shutters,
  wall-mounted AC units, floating glass shards, glowing white/pink orbs, wet reflective floor.
- B: dark sports coupe (blue body, cyan wheel glow, red tail lights) in a ribbed tunnel/road; text flies past
  and is mirrored in the asphalt.
- C: 3-4 concentric neon rings as a portal, tall pink and cyan light pillars, chrome bust on a lit round
  plinth, two cute rounded robot pods + a boombox, car parked at the side, blurred cloth/debris in the
  foreground, camera low and rising.
- D: glass towers with horizontal bands of lit windows (cyan / white / amber), chrome helicopter hovering,
  big glowing helipad ring at the bottom of frame, text laid on the building faces in perspective.
- End: dark skyline with small bokeh windows, car + helicopter, chrome title with small credit lines.

## Text system (two layers)
1. **3D hook text** inside the scene: UPPERCASE, 1-4 words per lyric line, chrome/ice-blue metal with a
   cyan or pink rim, extruded + bevelled, reflected in the floor. It pops in exactly on the vocal start,
   holds with a slow drift, leaves when the line ends. Placement alternates: vertical stack beside the hero,
   a line above it, or flying past the lens.
2. **Karaoke subtitle** in the bottom letterbox bar: small sentence-case sans (~2% of frame height), white for
   sung words, grey (#9a9a9a) for the newest word; the line builds word by word and clears when the next line starts.

## End card
Chrome title (largest), then three small caps lines: edit name, "created by <handle>", "built via <tools>".
The sample credits its own handle and tools; yours must credit the user's handle and tools.

## What makes it feel like this (priorities, in order)
1. Hooks land on the vocal within +-2 frames. 2. Cuts hidden by motion (ring, whip, flash), never plain
dissolves. 3. Strong coloured rim light + reflective floor. 4. Constant slow camera motion. 5. Small
decorative motion (orbs, shards) everywhere. 6. Clean, quiet subtitle bar that never competes with the picture.
