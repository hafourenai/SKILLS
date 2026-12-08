# Direct the song, not the template

## Derive a concept
Read the complete lyric. Identify speaker, setting, central tension, recurring images and emotional change.
Interpret ambiguity gently; a metaphor does not automatically require a literal prop. Do not impose cultural
imagery from a genre, language or presumed identity. Listen when available, then compare measured energy with
the meaning: loud can be grieving, slow can be joyful. Note uncertain interpretations.

Choose one visual thesis, e.g. “a room slowly opens to daylight as the lyric accepts loss.” Carry it through
lighting, composition, type, motion and transitions. Establish two plausible internal directions, then select
the better fit and explain the choice briefly; do not require the user to art-direct the project.

## Direction recipes

| Direction | Buildable scene foundation | Light/material | Motion and type |
|---|---|---|---|
| Intimate cinematic | Window planes, curtains, a table, one meaningful object | Broad side light, warm/cool contrast, matte surfaces | Slow push, negative space, stable phrase text |
| Natural expansive | Layered terrain silhouettes, sky, sparse vegetation | Atmospheric depth, restrained sun, tactile roughness | Gentle parallax, horizon-aware titles, long holds |
| Atmospheric minimal | One sculptural form, large background planes | Soft gradients from lighting, subtle shadows | Carefully eased drift or deliberate stillness, strong typography |
| Graphic playful | Bold cutout shapes, a small family of stylized props | Limited saturated palette, clear silhouettes | Musical accents, squash/settle used sparingly, readable short phrases |
| Abstract rhythmic | Repeated geometry with controlled spacing | Two dominant colors and one accent | Pattern changes on structural accents, stable text against movement |
| Neon cinematic | Architectural silhouettes, optional vehicle/portal | Dark base, selective colored rims and reflection | Motivated tracking, occasional whip, chrome only when readable |

These are starting vocabularies, not mandatory presets. Do not use the same objects, palette or four-set structure
for every track. If realistic assets are unavailable, choose intentional stylization rather than crude fake realism.

## Shot contract
For each shot record: `id`, `set_id`, `start`, `end`, `musical_reason`, `subject`, `composition`,
`camera`, `text_region`, `motion`, `transition`, and `motif_change`. These fields guide the agent;
they are not automatically interpreted by the current Blender helpers.
Shots must cover the timeline without holes. Scene changes should not bisect readable phrases accidentally.
For repeated choruses, evolve scale, camera distance, illumination, motif state or arrangement while retaining identity.
Instrumental passages can breathe; they do not require invented lyrics or constant text.

## Typography is the lead performer
- Preserve exact words and original case unless the user explicitly requests a treatment.
- Select fonts by glyph coverage, character and weight; test the actual lyric, not a Latin placeholder.
- Reserve an uncluttered area before placing the camera. Compose for the requested aspect ratio.
- Keep core lyric text within roughly 8% safe margins, with extra space for destination UI in portrait.
- Set type by projected screen size and readable phrase length. World-space size alone is insufficient.
- Split dense text at meaningful phrase boundaries with corresponding timing; do not arbitrarily chop characters.
- Use line mode for uncertain segmentation, sustained phrases or scripts needing shaping not yet validated.
- 3D hooks are emphasis; they must not compete with the full lyric or overwrite its meaning.

## Polish pass
Remove elements that do not support the concept. Check lighting hierarchy, tangencies, intersections, aliasing,
harsh shadow artifacts, camera acceleration, text occlusion and reflections. Inspect first/last frames of camera moves.
Prefer a smaller coherent world with excellent typography over many unfinished sets.
Do not introduce effects solely because a helper exists. Stillness and empty space are valid creative decisions.
