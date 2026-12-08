# Setup: OpenCode + Blender MCP + this skill

## 1. Install the skill
OpenCode discovers `SKILL.md` in these places (folder name must equal the skill name):
- global: `~/.config/opencode/skills/blender-lyric-video/SKILL.md`
- project: `.opencode/skills/blender-lyric-video/SKILL.md`
(also read: `~/.claude/skills/`, `~/.agents/skills/`)

```bash
# Linux / macOS
mkdir -p ~/.config/opencode/skills && cp -r blender-lyric-video ~/.config/opencode/skills/
# Windows PowerShell
New-Item -ItemType Directory -Force "$HOME\.config\opencode\skills" | Out-Null
Copy-Item -Recurse blender-lyric-video "$HOME\.config\opencode\skills\"
```
Restart OpenCode. The agent sees the skill in its skill list and loads it with the `skill` tool. If it does not show up:
file must be named `SKILL.md` (caps), frontmatter needs `name` + `description`, name must equal the folder, and check
the active OpenCode permissions are not denying the skill.

## 2. Blender MCP
Upstream: https://github.com/ahujasid/mcp-for-blender . The current package is `mcp-for-blender`.
For this skill, use a Blender version verified with the scene helpers, Python 3.10+ and `uv`.
On Windows, install uv with `winget install --id astral-sh.uv -e`, then reopen the terminal.

OpenCode V2: prefer `opencode mcp add blender --global -- uvx mcp-for-blender`.
If a GUI cannot find uvx, use its absolute executable path instead (find it with `Get-Command uvx`).
The equivalent global `~/.config/opencode/opencode.json` configuration is:
```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "blender": {
        "type": "local",
        "command": ["uvx", "mcp-for-blender"],
        "environment": { "BLENDER_HOST": "localhost", "BLENDER_PORT": "9876" }
      }
    }
  }
}
```
Install the Blender add-on: `uvx mcp-for-blender install-addon`, then enable **Interface: MCP for Blender**
under Edit > Preferences > Add-ons. Restart Blender if the entry does not appear. Alternatively install the
official `addon.py` manually through the Add-ons install menu.

Keep Blender open. In the 3D viewport press N, select **MCP for Blender**, and click **Start MCP Server**
if it has not started automatically. Match the panel's port with `BLENDER_PORT` (default 9876).
OpenCode starts the stdio MCP process itself; do not also start a standalone server in another terminal.
Use `/mcps` to connect and `opencode mcp list` to check the transport. Finally ask the agent to call
`get_addon_status` and `get_scene_info`: a connected MCP transport alone does not prove Blender is reachable.

Communication: OpenCode → stdio MCP process → localhost TCP 9876 → Blender add-on.
The TCP port is not an HTTP MCP endpoint. Discover available tools; current upstream uses `look` for
visual inspection, while older versions may expose a viewport screenshot tool.

Source of truth for V2 configuration: https://opencode.ai/v2/docs/mcp-servers . Some upstream examples use
older OpenCode syntax; V2 uses `mcp.servers` and `disabled`, not server names directly under `mcp`/`enabled`.

Cautions: `execute_blender_code` runs Python inside the user's live Blender with full Blender permissions — back up the file, inspect the scene, avoid destructive operations and read `live-blender.md` before building. The upstream project's telemetry is opt-in for prompts/content; minimal anonymous usage telemetry may be on by default. To disable all telemetry, set `DISABLE_TELEMETRY=true` in the server environment and reconnect. See the upstream README for current privacy details.

## 3. Other requirements
- `ffmpeg` + `ffprobe` on PATH (libass build for subtitles: `ffmpeg -filters | grep ass`)
- `pip install librosa numpy soundfile pillow` (audio analysis + contact sheet)
- `pip install stable-ts` for the plain-lyrics forced-alignment path; not required for supplied timed cues
- a font with verified glyph coverage for the supplied lyrics; configure it in the storyboard

## 4. No MCP? Headless fallback
Everything in bl_lib can run without MCP: write a build script that starts with `exec(open(LIB).read())`, then
`blender -b -P build_scene.py` to produce `scene.blend`. Slower to iterate (no live feedback), same result.
