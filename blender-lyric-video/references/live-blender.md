# Direct live Blender authoring over MCP

This workflow is the operational contract for designing and implementing scenes in the user's running Blender.
Current setup notes live in `mcp-setup.md`; the upstream API can change, so inspect the current MCP tool catalog and add-on status every session.

## 1. Check the connection and preserve user work

1. Discover MCP tools from the configured `blender` server. Do not assume older names such as `execute_blender_code`, `get_viewport_screenshot`, or asset generators exist; inspect signatures first. Recent upstream versions provide `execute_blender_code`, `get_addon_status`, `get_scene_info`, and `look`.
2. Call `get_addon_status`. Confirm add-on protocol is current enough for the available toolset and record Blender version/capabilities. An MCP stdio connection alone does not prove that a Blender GUI is reachable.
3. Call `get_scene_info(fields=["settings", "location", "size", "materials", "animation"], limit=...)`. Identify whether the file is unsaved, existing objects/collections, camera, render configuration and animation before editing.
4. If the current file is unsaved, pause before any destructive/large edit. Save a recovery copy under a new project path. Do not overwrite a named existing `.blend` without consent.
5. Never call `bpy.ops.wm.read_factory_settings`. Never clear the scene with custom deletion loops or `reset_scene()` unless the user explicitly requested a fresh/cleared scene. Add a uniquely named project collection and preserve objects outside it.
6. Use `execute_blender_code` for `bpy` edits. Code runs with the user's full Blender permissions. Review each code payload; never use it for shell/network access, secret reading, or unrelated file changes. Save user work first.

## 2. Check machine/path boundaries

The MCP server runs locally over stdio, then communicates with the Blender add-on at localhost (normally TCP 9876). `execute_blender_code` runs inside Blender's Python process. A local CLI render and an OpenCode shell can have different Python environments and visible paths, especially if Blender is on another host/container.

Before using helper libraries or assets:
- Query `bpy.app.version_string`, `bpy.data.filepath`, `bpy.context.scene.render.engine`, `bpy.context.scene.render.resolution_x/y` and `fps` through a brief, read-only code query.
- Check `os.path.exists(absolute_path)` *inside Blender* for helper scripts, assets and output directories. Create only project-owned output folders. A file present to OpenCode may not be readable from Blender or the Blender CLI host.
- If helper code can be read within Blender, load it without resetting the scene, e.g. `exec(compile(open(absolute_path, encoding="utf-8").read(), absolute_path, "exec"))`, then inspect the functions and side effects before calling them. The helper `reset_scene()` is destructive and forbidden unless user-approved.
- Prefer packable, project-relative or linked-asset paths for a scene meant to reopen elsewhere. Record fonts, external assets and licenses in the project.
- Confirm the output parent exists and is writable by the process that saves/renders.

## 3. Build a scene non-destructively

Implement the creative brief *in Blender*, not merely as storyboard text or code left on disk:

1. Create a named root collection for the project and subcollections for sets, shared assets and cameras. Link new objects to those collections explicitly. Leave startup cube/camera/light and unrelated project objects untouched unless the user wants them repurposed.
2. Make a camera/composition blockout first: subject proxies, camera, ground/background as needed and safe areas for lyric text. Set render dimensions/aspect ratio and frame range to the actual song. Portrait scenes need portrait framing, not a cropped landscape camera.
3. Develop one representative look: materials/shader nodes, lighting hierarchy, world, color management and typographic treatment. Select Principled nodes by `node.type`, never localized node name. Discover enum identifiers from RNA rather than hardcoding engine/output enum values; read the engine-setting error for valid values where needed.
4. Inspect live result with `look` (`mode="camera"`, `mode="viewport"`, `mode="angles"`, or `mode="frames"`) when present. Use modest `max_size` initially. If unavailable, ask for the user to enable the add-on's screenshot/inspection capability; do not claim visual review.
5. Iterate against actual images. Fix camera framing, scale, missing glyphs, clipping, material errors and compositional conflicts before building every set. Then add animation and type from timing data, query scene info, inspect multiple representative frames and save.
6. Keep each `execute_blender_code` call a small, idempotent operation. Repeated calls should update/find objects by stable project names rather than create duplicates. Avoid blocking loops, long renders, large asset downloads or repeated huge outputs in an MCP call.
7. Use `get_scene_info` to verify actual object/material/camera/timing state after each operation. `look` verifies appearance. A successful Python call is not visual verification.

A robust code-call pattern:

```python
import bpy
collection = bpy.data.collections.get("LyricProject_Sets")
if collection is None:
    collection = bpy.data.collections.new("LyricProject_Sets")
    bpy.context.scene.collection.children.link(collection)
# Create/update named objects deliberately; link new objects to project collections.
# Do not delete scene objects not owned by this project.
```

For geometry creation with operators, ensure a valid 3D View context when required; use direct `bpy.data` construction where safe. Read properties from the current Blender version before mutation. Run a short operation, inspect its result and recover from traceback before proceeding.

## 4. Save and transition to final rendering

- Save a new `.blend` in the user's project folder; if the working file has no path, use Save As to a new project-owned path. Keep a pre-edit recovery copy.
- Verify the saved path through `bpy.data.filepath`, and that file exists and has plausible size from Blender's host.
- Use live MCP for look-development and brief visual verification. Do not render the full song through MCP.
- For long animation, close or pause live work only after saving. Run the actual Blender binary in a background CLI process against the saved scene and the same asset environment. The CLI host must be able to read every external asset/font/script and write frames.
- If the final render CLI is on another machine, transfer/pack the scene and assets or run the frame render in the Blender host's own CLI. Do not assume Windows paths from the OpenCode workspace map to another host.
- Keep the background process separate; check its return code, logs, frame sequence, actual output files and available disk space. Render settings changes, scene saves or asset changes invalidate old frames: use a fresh output directory or explicit overwrite.

## 5. Visual review and honest handoff

After each major design operation use `get_scene_info` and `look`. For animation use `look(mode="frames", frames=[...], view="camera")` where available; evaluate pacing, clipping, flashes and readable time, not just the viewport's current frame. Follow `quality-gates.md`.

Tell the user which `.blend` was actually changed/saved, the live Blender version, what visual evidence was inspected, which project collections/objects were added, whether final rendering ran, and any remaining limitations. If a tool/capability is absent, identify the exact action needed to enable it. Never report a headless-only build as live Blender authoring or a mock as a Blender render.
