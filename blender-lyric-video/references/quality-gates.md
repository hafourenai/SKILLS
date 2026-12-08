# Evidence-based quality gates

No script can certify beauty or musical fit. The agent must inspect actual rendered evidence and report what
was checked. Never substitute a mock rendering test for Blender output or a contact sheet for motion review.

## Gate 1 — Input and timeline
- Original inputs retained; prepared excerpt and all timelines share zero.
- All lyric lines and repetitions accounted for; no silent truncation or substituted words.
- Positive, ordered cue/word intervals inside audio duration; simultaneous vocals reviewed deliberately.
- Timing provenance recorded: supplied cues, approximate, aligned or manually reviewed.
- Inspect intro, chorus repeats, dense phrases, sustained vowels and outro against vocals.
- Hooks sampled at their actual phrase, not just line start. Aim for ±2 frames on clear onsets;
  do not claim this tolerance unless measured. Ambiguous sustained onsets need documented judgement.

## Gate 2 — Look development
- A real render at the intended aspect ratio with actual lyric characters.
- Clear subject hierarchy, intentional palette/materials, no unintended clipping or intersections.
- Text legible at delivery size, sufficient contrast, no missing glyphs or reversed/incorrect shaping.
- Relevant safe areas and intended ending reviewed. No placeholder credits.
- No excessive blur, bloom or effects hiding the main content.

## Gate 3 — Motion
Review representative quiet/dense/chorus/transition clips (typically 8–15 seconds each), with audio if possible.
Check camera acceleration, flicker, motion blur, temporal noise, text reading time, cuts, lip/word onset relation,
and development between repeated sections. A static contact sheet cannot pass this gate.
Fix problems, render affected clips again, and record changed evidence. If a limitation remains after focused
iterations, simplify the treatment or report the blocker rather than endlessly spending render time.

## Gate 4 — Delivery
Technical verifier passes: dimensions/fps, audio, duration agreement, full decode and configured bars.
Composer has already checked frame sequence and expected duration. Check contact sheet plus full-size frames
at longest lyric, difficult glyphs, hook entrances and all transitions. Review first and final seconds explicitly.
Watch the complete final video when playback is available; otherwise state precisely which clips were reviewed.

## Review record
Write `qc/review.json` with this structure, using real observations and artifact paths:

```json
{
  "status": "unreviewed",
  "technical": {"status": "pending", "evidence": []},
  "lyric_coverage": {"status": "pending", "evidence": []},
  "visual": {"status": "pending", "evidence": []},
  "motion": {"status": "pending", "evidence": []},
  "vocal_sync": {"status": "pending", "evidence": []},
  "issues": [],
  "fixes": [],
  "limitations": []
}
```

Allowed stage statuses: `pending`, `pass`, `fail`, `unavailable`, `not-applicable` (with reason).
Evidence should identify file, timestamp/frame, observation and review method. For authored instrumental
timing, vocal sync is not applicable; musical phrase timing still needs review.
Set overall `status` to `final` only after all applicable gates pass. Otherwise use `draft` or `blocked`.
These review records are agent-authored evidence, not an automatically generated aesthetic score.
