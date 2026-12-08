"""bl_lib.py - helpers for the neon 3D lyric video. Runs INSIDE Blender (4.0 - 5.x).

Load it through Blender MCP (execute_blender_code):
    exec(open(r"/abs/path/to/scripts/blender/bl_lib.py").read())
Then call the helpers below in later execute_blender_code calls (names stay defined).
Everything is written defensively: Blender's API moved between versions (EEVEE rename in 4.2,
compositor/action changes in 4.4-5.0). Functions print what they could not set instead of
crashing - read the output, then fix the script FILE so the fix persists.
NOTE: written without access to a real Blender; first run is the real test.
"""
import bpy, math, random, json, os
from mathutils import Vector

# ----------------------------------------------------------------- utils
def hx(h, a=1.0):
    """'#rrggbb' (sRGB) -> linear RGBA tuple for Blender."""
    h = h.lstrip("#"); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [(c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return (lin[0], lin[1], lin[2], a)

def _set(node, names, value):
    for n in names if isinstance(names, (list, tuple)) else [names]:
        if n in node.inputs:
            try: node.inputs[n].default_value = value; return True
            except Exception: pass
    return False

def _try(label, fn):
    try: fn(); return True
    except Exception as e:
        print(f"[bl_lib] could not {label}: {e}"); return False

def frame_of(seconds, fps=None):
    return int(round(seconds * (fps or bpy.context.scene.render.fps))) + 1

def reset_scene():
    """Empty the scene WITHOUT read_factory_settings (that would kill the MCP add-on server)."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras,
                 bpy.data.lights, bpy.data.images, bpy.data.fonts):
        for b in list(coll):
            if b.users == 0: _try("purge", lambda: coll.remove(b))
    sc = bpy.context.scene
    for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)

# ----------------------------------------------------------------- render setup
def setup_render(fps=24, width=1920, height=1080, bar_ratio=0, duration_s=52.0,
                 samples=48, engine="EEVEE", base="#181818", bloom=False, motion_blur=False, look=None):
    """Picture is rendered at width x (height - 2*bar); compose.py pads the letterbox."""
    sc = bpy.context.scene; r = sc.render
    bar = round(height * bar_ratio); ah = height - 2 * bar; ah -= ah % 2
    r.resolution_x = width; r.resolution_y = ah; r.resolution_percentage = 100
    r.fps = fps; sc.frame_start = 1; sc.frame_end = int(round(duration_s * fps))
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"
    if engine.upper() == "CYCLES":
        sc.render.engine = "CYCLES"; _try("cycles samples", lambda: setattr(sc.cycles, "samples", samples))
        _try("denoise", lambda: setattr(sc.cycles, "use_denoising", True))
    else:
        ok = False
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):      # 4.2-4.5 / 5.0+ and <=4.1
            try: sc.render.engine = name; ok = True; break
            except Exception: continue
        if not ok: print("[bl_lib] no EEVEE engine name accepted")
        e = sc.eevee
        _try("taa samples", lambda: setattr(e, "taa_render_samples", samples))
        _try("raytracing (reflections)", lambda: setattr(e, "use_raytracing", True))
        _try("legacy SSR", lambda: setattr(e, "use_ssr", True))
        if bloom: _try("legacy bloom", lambda: (setattr(e, "use_bloom", True), setattr(e, "bloom_intensity", 0.08)))
    if motion_blur:
        if not _try("scene motion blur", lambda: setattr(r, "use_motion_blur", True)):
            _try("eevee motion blur", lambda: setattr(sc.eevee, "use_motion_blur", True))
        _try("shutter", lambda: setattr(r, "motion_blur_shutter", 0.6))
    for vt in ("AgX", "Filmic", "Standard"):
        if _try("view transform " + vt, lambda: setattr(sc.view_settings, "view_transform", vt)): break
    if look: _try("look", lambda: setattr(sc.view_settings, "look", look))
    set_world(base, 0.03)
    if bloom: add_glow_compositor()
    print(f"[bl_lib] {width}x{ah} (bars {bar}px) @ {fps}fps, frames 1-{sc.frame_end}, engine={sc.render.engine}")
    return {"width": width, "height": ah, "bar": bar}

def set_world(color="#05060d", strength=0.03):
    sc = bpy.context.scene
    if sc.world is None: sc.world = bpy.data.worlds.new("World")
    w = sc.world; _try("world nodes", lambda: setattr(w, "use_nodes", True))
    def f():
        bg = w.node_tree.nodes.get("Background")
        _set(bg, "Color", hx(color)); _set(bg, "Strength", strength)
    _try("world colour", f)

def add_glow_compositor(threshold=0.9, mix=0.0, size=7):
    """Bloom for EEVEE Next (4.2+) via the compositor Glare node. API differs in 5.0 - best effort."""
    sc = bpy.context.scene
    def f():
        sc.use_nodes = True; nt = sc.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare")
        out = nt.nodes.new("CompositorNodeComposite")
        try: gl.glare_type = "BLOOM"            # Blender 4.2+
        except Exception: gl.glare_type = "FOG_GLOW"
        gl.threshold = threshold; gl.mix = mix; gl.size = size
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], out.inputs["Image"])
    if not _try("compositor glow (add a Glare/Bloom node by hand if missing)", f): pass

# ----------------------------------------------------------------- materials
def _mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; return m

def emission(name, color="#2fd0ff", strength=6.0):
    m = _mat(name); nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    _set(em, "Color", hx(color)); _set(em, "Strength", strength)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"]); return m

def chrome(name, tint="#dfe9ff", roughness=0.08, rim=None, rim_strength=1.5):
    """Liquid-metal / ice-chrome look used for the 3D lyric text. rim adds faint emission."""
    m = _mat(name); b = m.node_tree.nodes.get("Principled BSDF")
    _set(b, "Base Color", hx(tint)); _set(b, "Metallic", 1.0); _set(b, "Roughness", roughness)
    if rim:
        _set(b, ["Emission Color", "Emission"], hx(rim)); _set(b, "Emission Strength", rim_strength)
    return m

def glass(name, tint="#cfe8ff", roughness=0.03, ior=1.45):
    m = _mat(name); b = m.node_tree.nodes.get("Principled BSDF")
    _set(b, "Base Color", hx(tint)); _set(b, "Roughness", roughness); _set(b, "IOR", ior)
    _set(b, ["Transmission Weight", "Transmission"], 1.0)
    _try("blend", lambda: setattr(m, "blend_method", "BLEND"))
    return m

def glossy_floor(name="floor", color="#070914", roughness=0.04):
    m = _mat(name); b = m.node_tree.nodes.get("Principled BSDF")
    _set(b, "Base Color", hx(color)); _set(b, "Metallic", 0.6); _set(b, "Roughness", roughness)
    return m

# ----------------------------------------------------------------- objects
def _link(o): bpy.context.scene.collection.objects.link(o); return o

def add_text(text, size=1.0, extrude=0.06, bevel=0.012, loc=(0, 0, 0), rot=(90, 0, 0),
             mat=None, align="CENTER", font_path=None, name=None):
    """3D text. rot in DEGREES (default stands the text up facing -Y)."""
    name = name or ("txt_" + text[:12].replace(" ", "_"))
    c = bpy.data.curves.new(name, "FONT"); c.body = text; c.size = size
    c.extrude = extrude; c.bevel_depth = bevel; c.bevel_resolution = 3
    c.align_x = align; c.align_y = "CENTER"
    if font_path and os.path.exists(font_path): _try("font", lambda: setattr(c, "font", bpy.data.fonts.load(font_path)))
    o = bpy.data.objects.new(name, c); _link(o)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if mat: c.materials.append(mat)
    return o

def neon_ring(center=(0, 0, 0), radius=3.0, tube=0.04, color="#ff4fd8", strength=8.0, axis="Y", name="ring"):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=tube, major_segments=96,
                                     minor_segments=12, location=center)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = (math.radians(90), 0, 0) if axis == "Y" else (0, 0, 0)
    o.data.materials.append(emission(name + "_m", color, strength)); return o

def neon_bar(p0, p1, thick=0.05, color="#2fd0ff", strength=8.0, name="bar"):
    a, b = Vector(p0), Vector(p1); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=thick, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(emission(name + "_m", color, strength)); return o

def floor(size=60, z=0.0, mat=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.active_object
    o.name = "floor"; o.data.materials.append(mat or glossy_floor()); return o

def orbs(n=40, bounds=((-8, 8), (-6, 6), (0.3, 6)), colors=("#2fd0ff", "#ff4fd8", "#b9a2ff"),
         size=(0.04, 0.16), seed=7, strength=10.0, drift=0.6, f0=1, f1=1250):
    """Bokeh spheres with slow linear drift between f0 and f1 (emission -> picks up bloom)."""
    rnd = random.Random(seed); mats = [emission(f"orb_{i}", c, strength) for i, c in enumerate(colors)]
    out = []
    with interpolation("LINEAR"):
        for i in range(n):
            p = [rnd.uniform(*bounds[k]) for k in range(3)]
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(*size), segments=16, ring_count=8, location=p)
            o = bpy.context.active_object; o.name = f"orb_{i:02d}"; o.data.materials.append(rnd.choice(mats))
            o.keyframe_insert("location", frame=f0)
            o.location = (p[0] + rnd.uniform(-drift, drift), p[1] + rnd.uniform(-drift, drift), p[2] + rnd.uniform(0, drift * 2))
            o.keyframe_insert("location", frame=f1); out.append(o)
    return out

def shards(n=18, bounds=((-6, 6), (-4, 4), (0.5, 5)), mat=None, seed=3, size=(0.15, 0.6), f0=1, f1=1250):
    """Floating glass shards (thin cones) with slow tumble."""
    rnd = random.Random(seed); mat = mat or glass("shard_glass"); out = []
    with interpolation("LINEAR"):
        for i in range(n):
            p = [rnd.uniform(*bounds[k]) for k in range(3)]
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=rnd.uniform(*size) * 0.4, depth=rnd.uniform(*size) * 2, location=p)
            o = bpy.context.active_object; o.name = f"shard_{i:02d}"; o.data.materials.append(mat)
            o.rotation_euler = [rnd.uniform(0, 6.28) for _ in range(3)]; o.keyframe_insert("rotation_euler", frame=f0)
            o.rotation_euler = [a + rnd.uniform(-2, 2) for a in o.rotation_euler]; o.keyframe_insert("rotation_euler", frame=f1)
            out.append(o)
    return out

def import_model(path, height=2.0, loc=(0, 0, 0)):
    """Import glb/gltf/fbx/obj hero prop, scale to `height` metres, drop on z=0 at loc."""
    ext = os.path.splitext(path)[1].lower(); before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        (bpy.ops.wm.obj_import if hasattr(bpy.ops.wm, "obj_import") else bpy.ops.import_scene.obj)(filepath=path)
    else: raise ValueError("unsupported model type " + ext)
    new = [o for o in bpy.data.objects if o not in before]
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if not pts: return new
    zmin = min(p.z for p in pts); h = max(p.z for p in pts) - zmin or 1.0; k = height / h
    root = bpy.data.objects.new("hero_root", None); _link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.scale = (k, k, k); root.location = (loc[0], loc[1], loc[2] - zmin * k); return new


def area_light(name, loc, color="#2fd0ff", power=1500, size=4.0, look_at=(0, 0, 1.5)):
    """Coloured area light aimed at look_at. Reference look = cyan from one side, magenta/violet from the other."""
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = power; ld.color = hx(color)[:3]; ld.size = size
    o = bpy.data.objects.new(name, ld); _link(o); o.location = loc
    d = Vector(look_at) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return o

def three_point_neon(center=(0, 0, 1.5), cyan="#2fd0ff", magenta="#ff4fd8", violet="#7a3cff", power=1800):
    """Cyan rim (back-left) + magenta rim (back-right) + violet fill (front-high)."""
    c = Vector(center)
    return [area_light("rim_cyan", (c.x - 5, c.y + 4, c.z + 2), cyan, power, 5, center),
            area_light("rim_magenta", (c.x + 5, c.y + 4, c.z + 1.5), magenta, power, 5, center),
            area_light("fill_violet", (c.x, c.y - 7, c.z + 4), violet, power * 0.35, 8, center)]

# ----------------------------------------------------------------- animation
class interpolation:
    """with interpolation('LINEAR'): keyframes inserted inside use that interpolation (no fcurve API needed)."""
    def __init__(self, kind): self.kind = kind
    def __enter__(self):
        e = bpy.context.preferences.edit; self.old = e.keyframe_new_interpolation_type
        e.keyframe_new_interpolation_type = self.kind
    def __exit__(self, *a): bpy.context.preferences.edit.keyframe_new_interpolation_type = self.old

def pop_in(obj, f_in, f_out=None, overshoot=1.18, base_scale=1.0, settle=8):
    """Hidden (scale ~0) until f_in, overshoots then settles; shrinks away at f_out."""
    z = 0.001; s = base_scale
    def key(f, k): obj.scale = (k, k, k); obj.keyframe_insert("scale", frame=f)
    key(0, z); key(max(1, f_in - 1), z); key(f_in + 3, s * overshoot); key(f_in + settle, s)
    if f_out: key(f_out - 4, s); key(f_out, z)

def drift(obj, f0, f1, delta=(0.0, -0.4, 0.0)):
    """Slow constant-speed push so held text never sits dead still."""
    with interpolation("LINEAR"):
        obj.keyframe_insert("location", frame=f0)
        obj.location = tuple(a + b for a, b in zip(obj.location, delta)); obj.keyframe_insert("location", frame=f1)

def add_camera(name, lens=32, loc=(0, -8, 2), look_at=(0, 0, 1.5), dof_focus=None, fstop=2.8, roll=0.0):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cam = bpy.data.objects.new(name, cd); _link(cam); cam.location = loc
    tgt = bpy.data.objects.new(name + "_tgt", None); _link(tgt); tgt.location = look_at
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    if dof_focus is not None:
        cd.dof.use_dof = True; cd.dof.focus_object = dof_focus; cd.dof.aperture_fstop = fstop
    cam["roll_deg"] = roll
    return cam, tgt

def camera_move(cam, tgt, keys, ease="BEZIER"):
    """keys = [{'f':1,'loc':(x,y,z),'look':(x,y,z),'lens':32}, ...]. Whip = short gap between keys + motion blur."""
    with interpolation(ease):
        for k in keys:
            cam.location = k["loc"]; cam.keyframe_insert("location", frame=k["f"])
            tgt.location = k.get("look", tgt.location); tgt.keyframe_insert("location", frame=k["f"])
            if "lens" in k: cam.data.lens = k["lens"]; cam.data.keyframe_insert("lens", frame=k["f"])

def orbit_keys(center, radius, height, f0, f1, a0=-30, a1=30, steps=6, look_z=1.5, lens=32):
    """Arc around `center`. Angles in degrees (0 = looking from -Y)."""
    ks = []
    for i in range(steps + 1):
        t = i / steps; ang = math.radians(a0 + (a1 - a0) * t)
        ks.append({"f": int(f0 + (f1 - f0) * t),
                   "loc": (center[0] + radius * math.sin(ang), center[1] - radius * math.cos(ang), height),
                   "look": (center[0], center[1], look_z), "lens": lens})
    return ks

def cut_to(cam, frame):
    """Hard cut: bind camera to a timeline marker (multi-camera editing in one scene)."""
    m = bpy.context.scene.timeline_markers.new(f"cut_{frame}", frame=frame); m.camera = cam
    if frame <= 1: bpy.context.scene.camera = cam
    return m

# ----------------------------------------------------------------- lyrics -> 3D text
def place_hooks(timing_path, anchor_fn, mat, size=0.9, fps=None, hold_min=0.6, only_between=None, font_path=None):
    """Create one 3D text per lyric line that has a 'hook' and animate it with the vocal.
    anchor_fn(line_dict, idx) -> dict(loc=(x,y,z), rot=(rx,ry,rz deg), size=float optional)
    only_between=(t0,t1) restricts to one set. Returns created objects."""
    data = json.load(open(timing_path, encoding="utf-8")); fps = fps or data["fps"]; out = []
    for idx, ln in enumerate(data["lines"]):
        if not ln.get("hook"): continue
        start, end = ln.get('hook_start', ln['start']), ln.get('hook_end', ln['end'])
        if only_between and not (only_between[0] <= start < only_between[1]): continue
        if only_between: end = min(end, only_between[1])
        if end - start < hold_min:
            print('[bl_lib] skip hook too short to read:', ln['hook']); continue
        a = anchor_fn(ln, idx)
        o = add_text(ln["hook"], size=a.get("size", size), loc=a["loc"], rot=a.get("rot", (90, 0, 0)), mat=mat, font_path=font_path)
        f_in = frame_of(start, fps); f_out = frame_of(end, fps)
        pop_in(o, f_in, f_out); drift(o, f_in, f_out, a.get("drift", (0.0, -0.25, 0.0))); out.append(o)
    print(f"[bl_lib] {len(out)} hook texts placed"); return out

def endcard(title, line2="", line3="", line4="", loc=(0, 4, 4.2), mat=None, f_in=1, size=1.4):
    """Title + up to 3 small credit lines, stacked. Credits are the USER's names - never the reference's."""
    mat = mat or chrome("endcard_chrome"); objs = []
    objs.append(add_text(title, size=size, extrude=0.12, bevel=0.02, loc=loc, mat=mat))
    for i, (t, s) in enumerate(((line2, 0.28), (line3, 0.16), (line4, 0.11))):
        if t: objs.append(add_text(t, size=s, extrude=0.01, bevel=0.002, loc=(loc[0], loc[1], loc[2] - 1.0 - 0.45 * i), mat=mat))
    for o in objs: pop_in(o, f_in)
    return objs

def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=path); print("[bl_lib] saved", path)

print("[bl_lib] loaded, Blender", bpy.app.version_string)
