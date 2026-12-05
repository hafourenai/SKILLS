---
name: motion-graphic-video
description: Turn app/website screenshots, UI mockups, a logo and a few brand lines into a polished motion-graphic promo video (MP4) - kinetic typography, spring-in logo, floating 3D device with camera moves, callouts, a cursor click and an end card. Use this whenever the user wants a "motion graphic", "promo / preview / teaser / demo / launch video", an "animated video from these screenshots/images", an app-store or landing-page preview, a Reels/TikTok/Shorts product clip, or says a plain slideshow or zoom-pan video "looks boring / kurang bagus". Triggers in any language, including Indonesian ("bikin video preview", "buatkan motion graphic dari gambar ini"). Prefer this over ffmpeg slideshows (Ken Burns, crossfades) for anything that should feel designed. Not for AI-generated/photoreal video or editing real footage.
---

# Motion-graphic video from screenshots

Builds a deterministic HTML animation (one `render(t)` function that draws any instant), screenshots every frame with Playwright, and encodes with ffmpeg. Because each frame is computed from `t`, the result is repeatable, you can inspect any moment as a still before spending minutes on the full render, and edits are cheap.

A slideshow (zoom + crossfade) reads as amateur because nothing *moves with intent*. What makes this feel designed: elements enter with easing and overshoot, text is revealed through masks word by word, the camera travels to the thing being described, UI is annotated with callouts, there is always something drifting in the background, and the video ends on a branded card. The template already does all of this; your job is to feed it the right content and verify it visually.

## Files in this skill

- `assets/template/` - working project: `index.html` (shell + CSS), `config.js` (ALL content - edit this), `engine.js` (scene builders; edit only to add a new scene type), `assets/` (placeholders).
- `scripts/prepare_assets.py` - `info`, `palette`, `device`, `grid`, `crop` helpers for inputs.
- `scripts/render.py` - `frames` (stills) and `video` (MP4, `--draft` for a fast half-res pass).
- `scripts/contact_sheet.py` - tile many stills into one image for a single review.
- `references/config-reference.md` - every config key, scene timing model, how to add a scene.
- `references/motion-principles.md` - timing/easing rules and the pre-render visual checklist. Read it before tuning anything.

Paths below use `SKILL=<directory containing this SKILL.md>` and a working copy `PROJ=/home/claude/mg` (any writable dir).

## Workflow

### 1. Understand inputs and ask at most one thing
Look at every uploaded image (`view` them). Run `python3 $SKILL/scripts/prepare_assets.py info <imgs>`. Work out: what is the product, what language its UI uses (write all on-screen copy in that language), which image is which screen, and whether mockup PNGs are transparent (they usually are; the template composites on its own background, so that is fine).
Default to 16:9, 1920x1080, ~15-20 s, no audio. Only ask if the request gives no usable material at all. Do not ask about style: derive it from the product.

### 2. Extract brand tokens and assets
- Colours: `prepare_assets.py palette <screenshot>` then pick `bgTop`/`bgBottom` (the app's own dark/light backgrounds), `accent` (its primary button/highlight colour), `text`, `muted`. Match the product rather than inventing a palette; a video that looks like the product feels trustworthy.
- Fonts: identify the look (serif italic headline? geometric sans?) and choose installed fonts that match (`fc-list | grep -i <name>`). If the font is not installed system-wide, copy the TTF into `assets/` and declare it in `theme.fonts`; otherwise the browser silently falls back and the whole video looks off.
- Logo / orb / icon: crop it out of the screenshot with `prepare_assets.py crop <img> assets/logo.png x0,y0,x1,y1 --shape rounded --inset 3` (use `--shape circle` for round icons). Always keep `--inset` 3-5: screenshots leave a dark antialiased edge that shows as an ugly ring on the video background. View the crop to confirm.
- Device images: `prepare_assets.py device <img> assets/device.png --width 2200`. Use the screen that best shows the product for the 3D scene (usually the main/chat/home screen). A screen used only for its title/button (e.g. a welcome screen) is better recreated with the intro scene than shown as a device.

### 3. Plan the storyboard (write it down in 5-8 lines before coding)
Default four scenes (drop any that do not fit; see `config-reference.md` for the timing model):

| Scene | Seconds | What happens |
|---|---|---|
| intro | 0-4.8 | logo springs in, rings pulse, title words rise, subtitle, button, cursor clicks -> ripple wipe |
| kinetic | 4.4-7.9 | 1-2 short lines slide up through masks, then orb + hero line with underline |
| device | 7.3-15.4 | screenshot rises in 3D, camera visits 2-3 features with callouts, optional tap on a UI element |
| end | 14.8-18.3 | logo, wordmark, tagline, URL pill, fade out |

Copy comes from the product's own UI text wherever possible (taglines, badges, empty-state lines) because it is accurate and on-brand. Callout titles/subtitles are the only copy you normally have to write; keep them to 2-4 words + a short subline, and only claim things the screenshot visibly supports (a mic icon supports "text or voice"; it does not support "end-to-end encrypted"). Tell the user which lines you wrote.

### 4. Build from the template
```bash
cp -r $SKILL/assets/template $PROJ && cd $PROJ
# put your assets in $PROJ/assets/, then edit config.js
```
To place callouts and taps you need coordinates in *device px* (the image scaled to `device.width`): run `prepare_assets.py grid assets/device.png /tmp/grid.png`, `view` it, and read the anchor positions off the labelled grid. Anchors are the UI element itself (a badge, a row of chips, an icon). Put the card on the side with free space (`side: 'above' | 'below'`) so it never covers other text; `cardX` shifts it sideways.
Camera `keys` (zoom `s`, centre `cx,cy`, tilt `rx,ry`) should hold still while a callout is on screen and move between callouts; keep tilt small (|ry| <= 10, rx <= 12 once settled) or text gets hard to read.

### 5. Review stills first (cheap), then draft, then full render
```bash
python3 $SKILL/scripts/render.py $PROJ frames 1.8 3.0 5.6 6.9 9.0 12.9 14.2 16.9 --out /tmp/f
python3 $SKILL/scripts/contact_sheet.py /tmp/sheet.png /tmp/f/*.png --cols 2 --w 800   # then `view` it
```
Pick times that land mid-animation and at each hold. Fix everything on the checklist in `references/motion-principles.md` (text clipped, card over UI text, ghosting during crossfades, dot on top of important text, tight vertical spacing, font fallback). Re-render only the stills that changed.
Then, optionally, a `--draft` pass (12 fps, half-res) if timing is in doubt.

### 6. Full render (detached) and verify
A full render takes minutes (about 0.5-1 s/frame on one core; 18 s x 30 fps = 540 frames) and a tool call that stays open may be killed, taking its child process with it. Detach and poll:
```bash
cd $PROJ && setsid nohup python3 $SKILL/scripts/render.py $PROJ video --out /mnt/user-data/outputs/<name>.mp4 > render.log 2>&1 < /dev/null &
sleep 60; tail -2 render.log      # repeat until the last line says DONE
```
Check the log shows no `PAGE ERROR`; confirm with `ffprobe` (size, fps, duration) and extract 2-3 frames with `ffmpeg -ss T -i out.mp4 -frames:v 1 f.png` to check them. Then present the file with `present_files`.

### 7. Report briefly
Say what the video contains scene by scene in a few lines, which copy you wrote yourself (so they can correct it), the specs (resolution/fps/duration/no audio), and 2-4 concrete follow-ups (change copy, 9:16 version, shorter cut, different colours or tempo).

## Rules that prevent the common failures
- **Never skip the stills review.** Every defect we have hit (caption over UI, ghosted crossfade, clipped words, text too close to a logo) was visible in a still and would have cost a full re-render.
- **Edit config, not engine,** unless you are adding a scene type. The engine is generic and tested.
- **Do not use CSS transitions/animations or `setTimeout`/`requestAnimationFrame` for motion.** Frames are captured by calling `render(t)` directly; anything time-driven outside it will not appear in the video.
- **Match the product, do not invent.** Use its colours, fonts, wording. Do not add logos, music, stock imagery or claims that are not in the user's material.
- **One long call is fragile:** brace expansion (`mkdir -p a/{b,c}`) does not work in this `sh`, `time` is not available, background jobs started without `setsid nohup ... < /dev/null &` die when the tool call returns.
- **Vertical / other sizes:** set `video.w/h` (e.g. 1080x1920), reduce `titleSize/lineSize/heroSize`, and re-aim `device.keys` (a landscape device needs lower zoom or a rotated hero crop). Scene y-positions are fractions of the frame height, so layouts mostly carry over; still review stills.
- **Custom scene needed** (e.g. a stat counter, feature grid, testimonial)? Add a `buildX(cfg)` to `engine.js` that returns `(t, lt, dur) => {...}` and register it in the assemble block; follow the existing builders and `references/config-reference.md`.
