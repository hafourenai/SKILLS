# Motion principles and pre-render checklist

## Why each choice
- **Easing, not linear.** Entrances: `eOut5` (fast start, long soft landing) for text, `eBack` (overshoot) for logos/buttons/cards so they feel physical, `eIO` for camera moves. Linear motion looks like a bug.
- **Stagger.** Words/letters start 0.08-0.17 s apart; simultaneous entrances read as a cut, staggered ones as rhythm.
- **Mask reveals for big type.** Text sliding up out of an `overflow:hidden` mask looks editorial; fade-only looks like a slideshow. Keep mask padding (already in `.mask`) or descenders get clipped.
- **Blur on entry/exit** (10-16 px, gone by the time motion settles) hides the pop of elements appearing and reads as depth of field.
- **Something always moves.** Background glows drift, particles rise, logos/orbs float +-6-8 px, camera sways ~2 deg. Truly static frames feel frozen in video even when the viewer is reading.
- **Hold time for reading.** A word needs ~0.25-0.3 s on screen; a callout card (title + subline) needs >=1.2 s fully visible; the hero line >=1 s. If cards flash by, extend `out` and the matching key hold, do not speed other things up.
- **One idea per beat.** Intro = who, kinetic = feeling, device = what/how, end = where. Do not cram a fifth feature into the device scene; cut instead (a 15 s video that lands beats a 25 s one that blurs).
- **Camera follows the callout.** Move *between* callouts, hold *during*. Keep the same framing at scene boundaries (start the next scene's camera where the last ended) so crossfades align instead of ghosting.

## Visual checklist (apply to the stills before the full render)
1. Every word legible and unclipped at its fully-landed moment; no glyph cut by a mask.
2. Logo-to-title and title-to-subtitle gaps at least ~1/3 of the title size; nothing touching.
3. Callout cards sit on empty UI, never over other text; connector dot not covering the thing it annotates (nudge anchor to the element's edge).
4. Camera zoom while a callout is up makes the annotated UI readable at 1080p.
5. Crossfade frames: browser chrome / device edges coincide (no double window). If they do not, align the camera keys.
6. Fonts are the intended ones (a generic fallback serif/sans means a font was not loaded).
7. Colours come from the product; accent used sparingly (button, one word per line, rings, callout borders).
8. Dark gradients show no banding (grain on), no visible dark ring around cropped icons (increase `--inset`).
9. Final frame is a clean branded card and the fade-out completes.

## Typical durations
Teaser 8-10 s: intro (3.5) + device with 1-2 callouts (4.5) + end (2). Standard 15-20 s: all four scenes (default). Social vertical: 9:16, <=15 s, bigger type, 1-2 callouts.
