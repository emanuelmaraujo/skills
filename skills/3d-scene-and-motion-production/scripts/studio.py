"""Studio library for headless Blender scenes (tested on 5.2 LTS). `import studio` from a script run by blender_run.py.

Metres, Z up, camera looks at a target. What it holds is the part agents redo badly each time: real-size objects with
bevels and surface variation, area lights placed by role, a camera with a focal length and a focus point, a render that
is graded, and rigid-body contacts exported as sound cues. It never decides the picture: the scene script does.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector


# ---------------------------------------------------------------- scene and render
def reset(fps: int = 24, seconds: float = 1.0, size=(1920, 1080)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = fps, 1, max(1, round(fps * seconds))
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.world = bpy.data.worlds.new("World")
    world(sc, (0.01, 0.01, 0.012), 1.0)
    return sc


def world(sc, color, strength=1.0):
    bg = next((n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"), None) if sc.world.node_tree else None
    if bg is None:
        sc.world.use_nodes = True
        bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*color, 1), strength


def quality(sc, engine="CYCLES", samples=96, scale=100, exposure=0.0, look="AgX - Medium High Contrast", motion_blur=True):
    """Cycles for glass, metal and soft shadow; EEVEE for drafts and stylised work. Returns the device used."""
    sc.render.engine = "CYCLES" if engine == "CYCLES" else "BLENDER_EEVEE"
    sc.render.resolution_percentage = scale
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except TypeError:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    if engine != "CYCLES":
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_raytracing = True
        return "EEVEE"
    c = sc.cycles
    c.samples, c.use_denoising, c.adaptive_threshold = samples, True, 0.02
    c.max_bounces, c.transmission_bounces, c.caustics_reflective = 10, 10, False
    c.sample_clamp_indirect = 6.0  # fireflies flicker between frames; a still can go higher
    sc.render.use_persistent_data = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.refresh_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            c.device = "GPU"
            return f"{kind}: {gpus[0].name}"
    c.device = "CPU"
    return "CPU"


def render(sc, folder, frames=None):
    """All frames, a list of frames, or (start, end). Existing frames are skipped, so a stopped render resumes."""
    folder = Path(folder).resolve()  # Blender reads a relative path from the drive root, not from the working directory
    folder.mkdir(parents=True, exist_ok=True)
    if frames is None:
        frames = range(sc.frame_start, sc.frame_end + 1)
    elif isinstance(frames, tuple):
        frames = range(frames[0], frames[1] + 1)
    for f in frames:
        path = folder / f"f_{f:04d}.png"
        if path.exists() and path.stat().st_size:
            continue
        sc.frame_set(f)
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- materials
def material(name, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, vary=0.0, vary_scale=6.0, bump=0.0, bump_scale=120.0, **principled):
    """Principled material. `vary` breaks up roughness and value, `bump` adds grain: a perfectly even surface reads as CG.
    Extra keywords are Principled input names with underscores: Transmission_Weight=1, Coat_Weight=.6, IOR=1.45."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    for k, v in principled.items():
        key = k.replace("_", " ")
        b.inputs[key].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and b.inputs[key].type == "RGBA" else v
    coord = nt.nodes.new("ShaderNodeTexCoord")
    if vary:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = vary_scale, 8
        nt.links.new(coord.outputs["Object"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = max(0, rough - vary), min(1, rough + vary)
        nt.links.new(n.outputs[0], r.inputs["Value"])
        nt.links.new(r.outputs[0], b.inputs["Roughness"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*[c * (1 - vary) for c in base], 1)
        ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + vary * 0.6)) for c in base], 1)
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.65
        nt.links.new(n.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = bump_scale, 6
        nt.links.new(coord.outputs["Object"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.001
        nt.links.new(n.outputs[0], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def wood(name, dark=(0.10, 0.045, 0.02), light=(0.28, 0.14, 0.065), scale=3.0, rough=0.42):
    m = material(name, light, rough, bump=0.0)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    coord, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 0.35, scale * 6, scale)
    nz, ramp, bp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 4, 12, 0.6
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.68
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.25, 0.0008
    # pores: a second, much finer grain. With one scale of noise the plank looks like a blurred photograph of wood.
    mf, fine, pores = nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
    mf.inputs["Scale"].default_value = (scale * 3, scale * 130, scale * 10)
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 3, 6
    pores.inputs["From Min"].default_value, pores.inputs["From Max"].default_value = 0.36, 0.54
    pores.inputs["To Min"].default_value, pores.inputs["To Max"].default_value = 0.45, 1.0
    shade = nt.nodes.new("ShaderNodeHueSaturation")
    for a, c in ((coord.outputs["Object"], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs[0], ramp.inputs[0]),
                 (coord.outputs["Object"], mf.inputs[0]), (mf.outputs[0], fine.inputs["Vector"]), (fine.outputs[0], pores.inputs["Value"]),
                 (ramp.outputs[0], shade.inputs["Color"]), (pores.outputs[0], shade.inputs["Value"]), (shade.outputs[0], b.inputs["Base Color"]),
                 (pores.outputs[0], bp.inputs["Height"]), (bp.outputs[0], b.inputs["Normal"])):
        nt.links.new(a, c)
    return m


# ---------------------------------------------------------------- geometry
def _object(name, verts, faces, mat=None, smooth=True, location=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    if mat:
        me.materials.append(mat)
    if smooth:
        me.shade_smooth()
    return ob


def lathe(name, profile, mat=None, segments=128, location=(0, 0, 0), subdiv=0):
    """Revolve [(radius, z), ...] around Z: cups, bottles, jars, lamps. Trace outside, then inside, so walls have thickness."""
    verts, faces, n = [], [], len(profile)
    for s in range(segments):
        a = 2 * math.pi * s / segments
        verts += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for s in range(segments):
        t = (s + 1) % segments
        for i in range(n - 1):
            faces.append((s * n + i, t * n + i, t * n + i + 1, s * n + i + 1))
    ob = _object(name, verts, faces, mat, True, location)
    w = ob.modifiers.new("weld", "WELD")
    w.merge_threshold = 1e-6
    if subdiv:
        ob.modifiers.new("subdiv", "SUBSURF").render_levels = subdiv
    return ob


def rounded_profile(points, radius=0.002, steps=5):
    """Round every inner corner of a profile. Real edges catch a line of light; a zero-radius edge never does."""
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        a, b, c = (Vector((*p, 0)) for p in (a, b, c))
        r = min(radius, (a - b).length * 0.45, (c - b).length * 0.45)
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [tuple(((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t ** 2 * q)[:2]) for t in [i / steps for i in range(steps + 1)]]
    return out + [points[-1]]


def box(name, size, mat=None, bevel=0.003, location=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    ob = _object(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, True, location)
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.harden_normals = bevel, 4, True
    return ob


def sweep(name, width=4.0, depth=3.0, height=2.5, radius=0.8, mat=None):
    """Seamless cyclorama: floor that curves into the wall, no horizon line."""
    prof = [(-depth / 2, 0.0), (depth / 2 - radius, 0.0)]
    prof += [(depth / 2 - radius + radius * math.sin(a), radius - radius * math.cos(a)) for a in [math.pi / 2 * i / 24 for i in range(1, 25)]]
    prof.append((depth / 2, height))
    verts = [(sx * width / 2, y, z) for y, z in prof for sx in (-1, 1)]
    return _object(name, verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], mat)


def plate(name, outlines, thick=0.02, bevel=0.004, mat=None, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0)):
    """A cut-out sheet from closed outlines [(x, y), ...]: an outline inside another becomes a hole. Keys, signs, grilles, logos."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", thick / 2, bevel, 3
    for pts in outlines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, y) in zip(sp.points, pts):
            p.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    ob.location, ob.rotation_euler = location, rotation
    if mat:
        cu.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def text(body, font=None, size=0.1, extrude=0.0, bevel=0.0, mat=None, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0), align="CENTER", spacing=1.0):
    cu = bpy.data.curves.new(body[:20], "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.align_x, cu.space_character = body, size, extrude, bevel, align, spacing
    if font:
        cu.font = bpy.data.fonts.load(str(font))
    ob = bpy.data.objects.new(body[:20], cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = location, rotation
    if mat:
        cu.materials.append(mat)
    return ob


# ---------------------------------------------------------------- light and camera
def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def kelvin(k):
    """Approximate linear RGB of a black body: 3200 tungsten, 5600 day, 7500 shade."""
    t = k / 100
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else 0 if t <= 19 else 138.5 * math.log(t - 10) - 305.04
    return tuple((max(0, min(255, c)) / 255) ** 2.2 for c in (r, g, b))


def area(name, location, target, size=(1, 1), watts=50, k=5600, spread=180, visible=False):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color, d.spread = "RECTANGLE", size[0], size[1], watts, kelvin(k), math.radians(spread)
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    ob.visible_camera = visible
    aim(ob, target)
    return ob


def sun(location, target, strength=3, k=4200, angle=0.6):
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.color, d.angle = strength, kelvin(k), math.radians(angle)
    ob = bpy.data.objects.new("sun", d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    aim(ob, target)
    return ob


def window_gobo(location, target, panes=(2, 3), pane=(0.35, 0.35), bar=0.045, margin=3.0):
    """A wall with window openings between a sun and the set: the light tells where and when we are."""
    cols, rows = panes
    w, h = cols * pane[0] + (cols - 1) * bar, rows * pane[1] + (rows - 1) * bar
    xs = [-margin, -w / 2] + [v for c in range(1, cols) for v in (-w / 2 + c * pane[0] + (c - 1) * bar, -w / 2 + c * (pane[0] + bar))] + [w / 2, margin]
    ys = [-margin, -h / 2] + [v for r in range(1, rows) for v in (-h / 2 + r * pane[1] + (r - 1) * bar, -h / 2 + r * (pane[1] + bar))] + [h / 2, margin]
    verts = [(x, y, 0) for y in ys for x in xs]
    nx, faces = len(xs), []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            if not (i % 2 == 1 and j % 2 == 1):
                faces.append((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i))
    ob = _object("gobo", verts, faces, material("gobo", (0, 0, 0), 1), False, location)
    aim(ob, target)
    ob.visible_camera = ob.visible_glossy = False
    return ob


def camera(location, target, lens=85, fstop=4.0, focus=None, name="cam"):
    """Focal length is a statement: 24-35 places us in the room, 50 is neutral, 85-135 gives a product dignity."""
    d = bpy.data.cameras.new(name)
    d.lens, d.dof.use_dof, d.dof.aperture_fstop, d.dof.aperture_blades = lens, True, fstop, 7
    d.dof.focus_distance = (Vector(focus or target) - Vector(location)).length
    d.clip_start = 0.005
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    aim(ob, target)
    bpy.context.scene.camera = bpy.context.scene.camera or ob
    return ob


def cut(frame, cam):
    """Edit in camera: from `frame` on, this camera is live."""
    mk = bpy.context.scene.timeline_markers.new(cam.name, frame=frame)
    mk.camera = cam


# ---------------------------------------------------------------- animation
def curves(ob):
    """F-curves of the object's own slot. `action.fcurves` left the API in 5.0."""
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [fc for layer in act.layers for strip in layer.strips
            for bag in [strip.channelbag(ad.action_slot)] if bag for fc in bag.fcurves]


def key(ob, path, frames: dict, ease="BEZIER", mode="AUTO", index=-1):
    """key(cam, 'location', {1: (..), 96: (..)}, 'SINE', 'EASE_IN_OUT'). `ob` may be data too (cam.data, 'lens')."""
    for f, v in frames.items():
        setattr(ob, path, v) if "." not in path else exec(f"ob.{path} = v", {"ob": ob, "v": v})
        ob.keyframe_insert(path, frame=f, index=index)
    for fc in curves(ob):
        if fc.data_path == path:
            for p in fc.keyframe_points:
                p.interpolation, p.easing = ease, mode


def move_camera(cam, frames: dict, focus: dict | None = None, ease="SINE"):
    """frames: {frame: (location, target)}. Rotation is keyed as a quaternion, so a long move never flips."""
    cam.rotation_mode = "QUATERNION"
    last = None
    for f, (loc, target) in frames.items():
        cam.location = loc
        q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
        if last and last.dot(q) < 0:
            q.negate()
        cam.rotation_quaternion = last = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        point = (focus or {}).get(f, target)
        cam.data.dof.focus_distance = (Vector(point) - Vector(loc)).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    for holder in (cam, cam.data):
        for fc in curves(holder):
            for p in fc.keyframe_points:
                p.interpolation, p.easing = ease, "EASE_IN_OUT"


# ---------------------------------------------------------------- physics and sound
def physics(sc, substeps=20, iterations=30, speed=1.0):
    """Bullet is unreliable below about 5 cm. For small objects build the set 10x, set sc.gravity z to -98.1 and divide
    the f-stop by 10: the fall time and the depth of field then match the real size."""
    if not sc.rigidbody_world:
        bpy.ops.rigidbody.world_add()
    w = sc.rigidbody_world
    w.substeps_per_frame, w.solver_iterations, w.time_scale = substeps, iterations, speed
    if not w.collection:
        w.collection = bpy.data.collections.new("rigid")
    w.point_cache.frame_start, w.point_cache.frame_end = sc.frame_start, sc.frame_end
    return w


def body(ob, active=True, mass=0.001, shape="CONVEX_HULL", friction=0.5, bounce=0.35, margin=0.0002):
    coll = bpy.context.scene.rigidbody_world.collection
    if ob.name not in coll.objects:
        coll.objects.link(ob)
    rb = ob.rigid_body
    rb.type, rb.mass, rb.collision_shape = "ACTIVE" if active else "PASSIVE", mass, shape
    rb.friction, rb.restitution, rb.use_margin, rb.collision_margin = friction, bounce, True, margin
    rb.linear_damping, rb.angular_damping = 0.04, 0.15
    return rb


def proxy(visible, mesh):
    """Simulate a simple hidden shape and let the detailed one ride on it. A convex hull of a render mesh stalls the solver."""
    ob = bpy.data.objects.new(visible.name + ".sim", mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.hide_render = True
    visible.parent = ob
    return ob


def bake(sc, movers, cache):
    """Run the simulation once, keep it on disk, and turn it into plain keyframes, so any frame can be rendered alone and
    a stopped render resumes on identical motion. Delete the cache file after changing anything physical."""
    import numpy as np
    cache, frames = Path(cache), range(sc.frame_start, sc.frame_end + 1)
    if cache.exists():
        data = np.load(cache)
    else:
        data = np.zeros((len(frames), len(movers), 7), "f4")
        dg = bpy.context.evaluated_depsgraph_get()
        for i, f in enumerate(frames):
            sc.frame_set(f)
            for j, ob in enumerate(movers):
                m = ob.evaluated_get(dg).matrix_world
                data[i, j] = (*m.translation, *m.to_quaternion())
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.save(cache, data)
    bpy.context.scene.frame_set(sc.frame_start)
    bpy.ops.rigidbody.world_remove()
    for j, ob in enumerate(movers):
        ob.animation_data_clear()
        ob.rotation_mode, last = "QUATERNION", None
        moving = np.abs(np.diff(data[:, j], axis=0)).max(1) > 1e-5
        for i, f in enumerate(frames):
            if 0 < i < len(frames) - 1 and not moving[i - 1] and not moving[i]:
                continue
            q = data[i, j, 3:]
            q = -q if last is not None and float((q * last).sum()) < 0 else q
            ob.location, ob.rotation_quaternion, last = data[i, j, :3], q, q
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        for fc in curves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def contacts(sc, movers, surfaces: dict, out, threshold=0.35, gap=2, speed=1.0):
    """Read the simulation and write what a sound designer would mark while watching it.

    surfaces: {label: object}. A contact is a sudden change of velocity (units/s, gravity removed); the label is the nearest
    surface, or "pile" when the object landed on others like it. Each event has t, surface, strength 0..1 and x (-1..1 across the frame) for level and pan."""
    from bpy_extras.object_utils import world_to_camera_view
    fps, dg, last, vel, quiet, ev = sc.render.fps, bpy.context.evaluated_depsgraph_get(), {}, {}, {}, []
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        for ob in movers:
            p = ob.evaluated_get(dg).matrix_world.translation.copy()
            if ob.name in last:
                v = (p - last[ob.name]) * fps
                if ob.name in vel:
                    hit = (v - vel[ob.name] - Vector(sc.gravity) / fps * speed ** 2).length
                    if hit > threshold and f - quiet.get(ob.name, -99) > gap and vel[ob.name].length > 0.1:
                        near = {k: _distance(o, p, dg) for k, o in surfaces.items()}
                        label = min(near, key=near.get)
                        if near[label] > max(ob.dimensions):
                            label = "pile"
                        ndc = world_to_camera_view(sc, sc.camera, p)
                        ev.append({"t": round((f - 1.5 - sc.frame_start) / fps, 4), "surface": label, "strength": round(hit, 3),
                                   "x": round(max(-1, min(1, ndc.x * 2 - 1)), 3), "mover": ob.name})
                        quiet[ob.name] = f
                vel[ob.name] = v
            last[ob.name] = p
    top = max((e["strength"] for e in ev), default=1)
    for e in ev:
        e["strength"] = round((e["strength"] / top) ** 0.7, 3)
    Path(out).write_text(json.dumps({"fps": fps, "events": ev}, indent=1), encoding="utf-8")
    return ev


def _distance(ob, point, dg):
    e = ob.evaluated_get(dg)
    ok, near, _, _ = e.closest_point_on_mesh(e.matrix_world.inverted() @ point)
    return (e.matrix_world @ near - point).length if ok else 1e9


def scatter(n, center, radius, height, seed=0):
    """Positions for things that fall: jittered in space and time so they do not land as a grid."""
    rng = random.Random(seed)
    return [((center[0] + rng.uniform(-1, 1) * radius, center[1] + rng.uniform(-1, 1) * radius, center[2] + height * (i + rng.random()) / n),
             (rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))) for i in range(n)]
