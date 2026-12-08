"""Headless render: blender -b scene.blend -P render_blender.py -- --out /abs/frames/f_ [options]

  --start N --end M        frame range (default: scene range)
  --stills F1 F2 ...       render only these frames (QC stills), implies --scale 50 unless given
  --samples S              override samples (EEVEE taa / Cycles)
  --scale P                resolution percentage (50 = half-res draft)
Files are written as <out>0001.png ... A matching saved-scene/settings fingerprint
allows resuming. Use a fresh prefix/directory for changed work or --overwrite.
"""
import sys, bpy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_cache import prepare_cache

def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {"out": None, "start": None, "end": None, "stills": [], "samples": None, "scale": None, "overwrite": False}
    i = 0
    while i < len(argv):
        k = argv[i]
        if k == "--out": o["out"] = argv[i + 1]; i += 2
        elif k == '--overwrite': o['overwrite'] = True; i += 1
        elif k in ("--start", "--end", "--samples", "--scale"): o[k[2:]] = int(argv[i + 1]); i += 2
        elif k == "--stills":
            i += 1
            while i < len(argv) and not argv[i].startswith("--"): o["stills"].append(int(argv[i])); i += 1
        else: i += 1
    return o

o = parse(); sc = bpy.context.scene
if not o["out"]: sys.exit("need --out /abs/path/f_")
sc.render.filepath = o["out"]; sc.render.image_settings.file_format = "PNG"
scale = o["scale"] or (50 if o["stills"] else None)
if scale: sc.render.resolution_percentage = scale
if o["samples"]:
    try: sc.eevee.taa_render_samples = o["samples"]
    except Exception: pass
    try: sc.cycles.samples = o["samples"]
    except Exception: pass
if o["stills"]:
    for f in o["stills"]:
        sc.frame_set(f); sc.render.filepath = f"{o['out']}still_{f:05d}.png"
        bpy.ops.render.render(write_still=True); print("STILL", f)
else:
    if '-b' not in sys.argv: sys.exit('render requires -b saved-scene.blend')
    scene_path = sys.argv[sys.argv.index('-b') + 1]
    try:
        prepare_cache(scene_path, o['out'], {'scale': sc.render.resolution_percentage,
                      'samples_override': o['samples']}, o['overwrite'])
    except (ValueError, OSError) as e: sys.exit(str(e))
    if o["start"]: sc.frame_start = o["start"]
    if o["end"]: sc.frame_end = o["end"]
    sc.render.use_overwrite = False; sc.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
print("RENDER_DONE")
