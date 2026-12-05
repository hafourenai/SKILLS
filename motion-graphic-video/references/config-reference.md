# config.js reference

## Timing model
- `video.duration` = total length; the last 0.5 s fades the whole frame to black, first 0.5 s fades in.
- Each scene has absolute `start`/`end`. Everything *inside* a scene (device `keys[].t`, `callouts[].in/out`, `taps[].at`) is **local** to that scene's start (`lt = t - start`).
- Overlap neighbouring scenes by ~0.4-0.7 s: the earlier one has an exit animation (scale up + blur + fade) in its last 0.65-0.8 s, the next fades in. Longer overlap = ghosting; none = a dead beat.
- Defaults baked into the builders (local seconds): intro logo 0.25-1.15, rings from 1.0, title words from 1.15 (+0.17 each), sub 2.0, button 2.6, cursor 3.05-3.7, click 3.72-3.95, ripple 3.8-4.7, exit last 0.8. Kinetic: lines at 0.15 (+0.75 per line), lines exit after, orb, hero (+0.5), underline draw ~0.6 s, exit last 0.65. End: logo 0.1-0.9, wordmark letters from 0.55 (+0.08), tagline 1.2, url 1.6. If you shorten a scene, shorten `end` so the exit still happens; if the content needs more time than the scene gives, extend `end` (scene content never speeds up).

## Keys
`theme`: `bgTop,bgBottom, accent, text, muted, panel, btnText, serif, sans, serifStyle ('italic'|'normal'), fonts[], blobs[{x,y,r,c:'r,g,b',a}], particles{n,colors[]}, vignette, grain`.
- `blobs`: 2-3 big soft glows (fractions of frame). Use the accent colour + one complementary colour at alpha 0.06-0.10. Higher alpha looks muddy.
- `grain` (0.03-0.04) is deliberate: it dithers dark gradients so H.264 does not band.

`intro`: `logo, logoSize, logoRadius, title[{t,accent?}], titleSize, sub, button|null`.
`kinetic`: `lines[[words]]` (0-2 lines, `{t,accent?}`), `lineSize, orb, orbSize, hero[words], heroSize`. Omit `orb`/`hero`/`lines` individually to drop that part.
`device`: `src, width, keys[], callouts[], taps[]`.
- `keys`: `{t,s,cx,cy,rx,ry}`; camera eases (ease-in-out cubic) between consecutive keys; repeat a key to hold. `s` ~0.55-0.7 shows the whole device; 0.95-1.1 reads callout text comfortably (card text is 36/25 px in device space, i.e. ~equal screen px at s=1).
- `callouts`: `{in,out,x,y,side,gap,cardX?,icon,title,sub}`; icons: shield, chat, mic, heart, spark, clock, bolt, lock. The card is centred `gap` px above/below the anchor (x,y); a line + pulsing dot connect it.
- `taps`: `{at,x,y,w,h,from:{x,y}}` - cursor travels from `from` to the rect (centred x,y, size w x h) arriving at `at`, press animation, ripple, highlight outline. Use for one hero interaction (tapping a suggestion chip), not for everything.
`end`: `logo, logoSize, wordmark (string, revealed letter by letter), wordmarkSize, tagline, url`.

## Coordinates
Device px = original-image px x (`device.width` / original width). Use `prepare_assets.py grid` rather than computing by hand. The device image is placed at (0,0) in stage space; the camera centre `cx,cy` is a point in that same space.

## Adding a scene type
In `engine.js` write `function buildX(cfg){ const el = mk(root,'scene'); ...; return (t, lt, dur) => {...} }`.
Rules: create all DOM up front; in the returned function set styles only from `lt` (clamped to `[0,dur]`: at 0 the scene must be invisible, at `dur` fully exited or intentionally visible if it is the last scene); use `seg`, `eOut3/eOut5/eIO/eBack`, `put`, `wordIn`, `sceneFx`; register with `if (C.x) add(C.x, buildX(C.x))` in the assemble block and list any image in `srcs` so it is preloaded.
