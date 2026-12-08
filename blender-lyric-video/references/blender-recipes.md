# Blender recipes (build the sets with Blender MCP + bl_lib)

**Scope:** the A–D recipes below reproduce an optional neon reference. They are not the default
for the universal lyric skill. Read `creative-direction.md` first; choose palette, number of sets,
props, lighting, camera pacing and text treatment from the song. Letterbox and end cards are opt-in.
The examples assume MCP; the same short build scripts may be run locally when MCP is unavailable.

Contents: 0 boot - 1 layout rule - 2 set recipes A-D - 3 end card - 4 hook anchors - 5 transitions -
6 stills QC - 7 render cost - 8 version notes - 9 troubleshooting

All code runs through `execute_blender_code`. Keep each call short (a few seconds); big scenes = many calls.
`LIB` = absolute path of `scripts/blender/bl_lib.py` on the machine that runs Blender.

## 0. Boot (first call)
```python
LIB = r"/abs/path/blender-lyric-video/scripts/blender/bl_lib.py"
exec(open(LIB).read())
reset_scene()
setup_render(fps=24, width=1920, height=1080, bar_ratio=0.05, duration_s=52.1, samples=48,
             base="#05060d", bloom=True, motion_blur=True)
```
For this example, `bar_ratio=0.05` makes the picture 1920x972 and composition pads the bars.
For the universal full-frame default, pass `bar_ratio=0` and render the full output size.
Save early: `save(r"/abs/project/scene.blend")`, and again after every set.

## 1. One origin per set (important)
Put each set far apart so lights and reflections never leak: A at x=0, B at x=100, C at x=200, D at x=300,
end card at x=400. Give each set its own camera and bind them with `cut_to(cam, frame)`. Build a set by
passing `O = Vector((100,0,0))`-style offsets into every location you pass.

Frame numbers: `frame_of(seconds)` (frame 1 = t 0). Set boundaries come from `work/beats.json`
(`sets[i].start/end`) or storyboard.json.

## 2. Set recipes
Each recipe = what to build -> the bl_lib calls. Swap the hero/props for what fits the user's song.
Hero models: import a user-supplied glb/fbx, or download CC0 models/HDRIs through the Blender MCP Poly Haven tools,
or fall back to primitives (a stack of boxes + emissive strips reads fine under bloom). Respect each asset's licence.

**Optional common start for neon sets**
```python
O = Vector((0,0,0))                      # set origin
floor(size=80, z=0)                      # glossy mirror floor
three_point_neon(center=(O.x, O.y, 1.5)) # cyan + magenta rims + violet fill
orbs(n=45, bounds=((O.x-8,O.x+8),(O.y-6,O.y+6),(0.3,6)), f0=frame_of(0), f1=frame_of(15.5))
shards(n=16, bounds=((O.x-6,O.x+6),(O.y-4,O.y+4),(0.5,5)))
```

**A - hero object in an alley (slow orbit, ring wipe out)**
```python
import_model(r"/abs/hero.glb", height=2.4, loc=(O.x, O.y, 0))     # or boxes
for s in (-1, 1): neon_bar((O.x+s*7, O.y+4, 0), (O.x+s*7, O.y+4, 5), 0.06, "#ff4fd8" if s<0 else "#2fd0ff")
cam, tgt = add_camera("A_cam", lens=30, loc=(O.x-4, O.y-9, 2.2), look_at=(O.x, O.y, 1.6))
camera_move(cam, tgt, orbit_keys((O.x,O.y,0), 9, 2.2, frame_of(0.8), frame_of(15.4), a0=-25, a1=25))
cam.rotation_mode = "XYZ"   # dutch tilt: add a Z-roll empty parent or use the track-to up vector; see 8
cut_to(cam, frame_of(0))
```

**B - vehicle on a road/tunnel (whips + motion blur)**
```python
for i in range(14): neon_ring((O.x, O.y+i*6, 2.2), 4.2, 0.07, "#2fd0ff" if i%2 else "#ff4fd8", 5, name=f"rib{i}")
# vehicle: import_model(...); animate location along +Y with constant speed:
with interpolation("LINEAR"): ...   # keyframe two locations
# camera: several short-lived angles; whip = keys only 5-6 frames apart
camera_move(cam, tgt, [{"f":f0,"loc":(...),"look":(...)}, {"f":f0+6,"loc":(...),"look":(...)}, ...])
```
For an energetic neon edit, consider 1.5–3 s angles on reviewed musical accents via `cut_to`.
This is not a universal pacing rule; maintain enough time to read the lyrics.

**C - neon stage (portal rings + pillars + hero on a plinth)**
```python
for k, r in enumerate((4.5, 3.6, 2.7, 1.8)): neon_ring((O.x, O.y+6, 3), r, 0.06, ("#ff4fd8","#2fd0ff","#ffffff","#7a3cff")[k], 9, name=f"portal{k}")
for s in (-1, 1):
    for j in range(3): neon_bar((O.x+s*(5+j), O.y+3, 0), (O.x+s*(5+j), O.y+3, 7), 0.05, "#ff4fd8" if (j+s)%2 else "#2fd0ff")
```
Camera: low (z~0.6), dolly in along +Y over the chorus, finish tilting up (look-at z rising).

**D - rooftop city (towers, craft, helipad ring)**
```python
# towers: boxes with an emissive 'window band' material (strips) - cheap and reads as a skyline
for i in range(30):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(O.x+(i%10-5)*5, O.y+10+(i//10)*8, 6)); t = bpy.context.active_object
    t.scale = (2.2, 2.2, random.uniform(6, 16)); t.data.materials.append(emission("win", "#bfe9ff", 1.5))
neon_ring((O.x, O.y, 0.05), 5, 0.12, "#2fd0ff", 8)       # helipad ring, flat on floor: set rotation_euler=(0,0,0)
```
Add light haze: `bpy.data.worlds["World"]` volume scatter, or a big low-alpha plane. Push the camera forward slowly.

## 3. End card (x=400)
```python
endcard("MY TITLE", "EDIT NAME", "CREATED BY @USER", "BUILT VIA BLENDER MCP X OPENCODE", loc=(400, 4, 4.2), f_in=frame_of(49.0))
```
Dark skyline: scatter 80 tiny emissive cubes far behind (bokeh windows); hero vehicle + craft near the title; vignette via a dark
plane or compositor. Title chrome uses `chrome("endcard_chrome", rim="#2fd0ff")`.

## 4. Hook text anchors
```python
chrome_text = chrome("hook_chrome", tint="#e6f0ff", roughness=0.06, rim="#2fd0ff", rim_strength=1.2)
def anchors_A(ln, i):
    side = -1 if i % 2 == 0 else 1
    return {"loc": (O.x + side*2.8, O.y+0.4, 2.0 + (i % 3)*0.45), "rot": (90, 0, -side*8), "size": 0.8}
place_hooks(r"/abs/work/timing.json", anchors_A, chrome_text, only_between=(0.0, 15.5))
```
Vertical stack: put `"\n".join(words)` in the text body (one word per line). Mirrored reflection comes free from the
glossy floor with ray-traced reflections; if reflections are weak, duplicate the text, scale Z by -1 and place it below the floor.
Rules: <=1 hook visible at a time per set (stacked pairs allowed); each hook readable >=0.6 s; never closer than
8% of the frame to the edge; hooks > 14 characters -> shrink `size` so the width stays under ~45% of frame.

## 5. Transitions
- **Ring wipe (A -> B)**: one emissive white ring in front of the camera, scale 1 -> 30 over 14 frames, ending on the cut frame.
```python
r = neon_ring(center=(cam.location.x, cam.location.y+3, cam.location.z), radius=0.2, tube=0.03, color="#ffffff", strength=15)
r.scale=(1,1,1); r.keyframe_insert("scale", frame=cut_f-14); r.scale=(30,30,30); r.keyframe_insert("scale", frame=cut_f)
```
- **Whip cut (B/C)**: previous camera sweeps fast for the last 6 frames (large pan), next camera starts already moving; motion blur on.
- **White-out (D -> end card)**: NOT done in Blender - `storyboard.style.flashes` (compose.py overlays the flash). Hard-cut to
  the end-card camera at the flash peak.

## 6. QC stills before the long render
Render 3 stills per set (start, middle, end) at half-res: 
`blender -b scene.blend -P scripts/blender/render_blender.py -- --out /abs/qc/ --stills 20 200 340 ...`
and look at them. Check: subject lit and readable, text not clipped, bloom not blowing out, floor reflections present,
letterbox math (picture is 1920x972), no black frames at set starts, hero not intersecting the floor. Re-render only stills that changed.

## 7. Render cost (rough, measure on the real machine)
frames = duration x fps (52 s x 24 = 1248). Time 3 stills at full res -> seconds/frame -> total. EEVEE at ~1920x972,
48 samples with ray-traced reflections is typically a few seconds per frame on a mid-range GPU (hours in total), Cycles
is much slower. Lower `--samples` or `--scale` for drafts. Run the real render with the CLI in the background, never via MCP.

```
# Linux/macOS
setsid nohup blender -b scene.blend -P scripts/blender/render_blender.py -- --out /abs/frames/f_ > render.log 2>&1 < /dev/null &
# Windows PowerShell
Start-Process blender -ArgumentList '-b','scene.blend','-P','scripts\blender\render_blender.py','--','--out','C:\proj\frames\f_' -RedirectStandardOutput render.log -NoNewWindow
```
Progress: count completed, nonempty frames. Existing frames are reused only with a matching saved-scene/settings
fingerprint. Use a fresh output directory for changed scenes/assets or quality settings; `--overwrite` explicitly
deletes the numbered frames for that prefix. External linked assets must be packed or versioned separately:
the fingerprint hashes the saved .blend and overrides, not external file contents. Avoid concurrent writers to
the same directory; use separate directories for multi-machine ranges and verify them before merging.

## 8. Version notes (Blender 4.0 - 5.x)
- EEVEE engine id: `BLENDER_EEVEE` (<=4.1), `BLENDER_EEVEE_NEXT` (4.2-4.5), `BLENDER_EEVEE` again in 5.0. `setup_render` tries both.
- Bloom: legacy `eevee.use_bloom` (<=4.1); from 4.2 use a compositor Glare (BLOOM). In 5.0 the compositor setup API changed - if
  `add_glow_compositor` prints a failure, add Render Layers -> Glare -> Composite by hand once and resave.
- Glass/transmission input names changed (`Transmission` -> `Transmission Weight`); `_set` tries both.
- Keyframe interpolation: bl_lib uses the `interpolation()` context manager instead of fcurve editing because the action API changed in 4.4/5.0.
- Dutch tilt: Track-To fixes roll. For a tilt, parent the camera to an empty and rotate the empty on Y, or animate the track-to "up" empty.

## 9. Troubleshooting
| symptom | fix |
|---|---|
| MCP call times out | split the call; build objects in loops of <=50; never render animations through MCP |
| black render | no active camera: `cut_to(cam, 1)` sets `scene.camera`; check markers bound to cameras |
| text invisible | scale still 0.001 -> `pop_in` frame is outside the render range, or hook frame mis-computed (`frame_of`) |
| text mirrored/backwards | rot Z by 180 or use rot=(90,0,180) |
| no reflections | EEVEE: enable ray tracing (4.2+) / screen-space reflections (<=4.1); floor roughness <0.1 |
| no glow | emission strength >= 5 and bloom/Glare configured (see 8) |
| fireflies / noise | raise samples, clamp light power, avoid tiny very bright emitters |
| frames named `f_0001.png` vs `f_1.png` | Blender pads to 4 digits when the path ends in `f_`; compose uses `%04d` |
