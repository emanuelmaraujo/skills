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


def hdri(sc, path, strength=1.0, turn=0, seen=None):
    """Light the scene with a photographed sky or studio (.hdr). `turn` in degrees moves its sun or window; `seen` paints a flat
    colour where the camera would see it, so the picture gets the light and the reflections without the photograph."""
    nt = sc.world.node_tree
    nt.nodes.clear()
    new, link = nt.nodes.new, nt.links.new
    co, mp, env, bg, out = (new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexEnvironment", "Background", "OutputWorld"))
    env.image = bpy.data.images.load(str(Path(path).resolve()), check_existing=True)
    mp.inputs["Rotation"].default_value[2], bg.inputs[1].default_value = math.radians(turn), strength
    link(co.outputs["Generated"], mp.inputs[0]), link(mp.outputs[0], env.inputs[0]), link(env.outputs[0], bg.inputs[0])
    if not seen:
        link(bg.outputs[0], out.inputs[0])
        return
    flat, mix, ray = new("ShaderNodeBackground"), new("ShaderNodeMixShader"), new("ShaderNodeLightPath")
    flat.inputs[0].default_value = (*seen, 1)
    link(ray.outputs["Is Camera Ray"], mix.inputs[0]), link(bg.outputs[0], mix.inputs[1]), link(flat.outputs[0], mix.inputs[2]), link(mix.outputs[0], out.inputs[0])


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
            c.denoising_use_gpu = True  # off by default, and then the denoiser costs more than the render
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


def clay(name, base, rough=0.62, prints=0.35, print_size=0.16, lumps=0.5):
    """Modelling clay: dents left by thumbs and, inside each dent, the ridges of a fingerprint. `print_size` in scene units."""
    m = material(name, base, rough, vary=0.06, vary_scale=2.0, Subsurface_Weight=0.12, Subsurface_Scale=0.05)
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    co, cell, warp, mix = new("ShaderNodeTexCoord"), new("ShaderNodeTexVoronoi"), new("ShaderNodeTexNoise"), new("ShaderNodeMix")
    warp.inputs["Scale"].default_value, cell.inputs["Scale"].default_value = 0.9 / print_size, 0.55 / print_size
    mix.data_type, mix.inputs[0].default_value = "VECTOR", 0.10
    link(co.outputs["Object"], warp.inputs["Vector"]), link(co.outputs["Object"], mix.inputs[4]), link(warp.outputs["Color"], mix.inputs[5])
    link(mix.outputs[1], cell.inputs["Vector"])
    ridge, fade = new("ShaderNodeMath"), new("ShaderNodeMapRange")
    ridge.operation, ridge.inputs[1].default_value = "MULTIPLY", 46
    wave = new("ShaderNodeMath")
    wave.operation = "SINE"
    link(cell.outputs["Distance"], ridge.inputs[0]), link(ridge.outputs[0], wave.inputs[0])
    for k, v in (("From Min", 0.15), ("From Max", 0.50), ("To Min", 1.0), ("To Max", 0.0)):
        fade.inputs[k].default_value = v
    link(cell.outputs["Distance"], fade.inputs["Value"])
    lines = new("ShaderNodeMath")
    lines.operation = "MULTIPLY"
    link(wave.outputs[0], lines.inputs[0]), link(fade.outputs[0], lines.inputs[1])
    dent, fine = new("ShaderNodeBump"), new("ShaderNodeBump")
    dent.inputs["Strength"].default_value, dent.inputs["Distance"].default_value = lumps, print_size * 0.16
    fine.inputs["Strength"].default_value, fine.inputs["Distance"].default_value = prints, print_size * 0.018
    link(cell.outputs["Distance"], dent.inputs["Height"]), link(lines.outputs[0], fine.inputs["Height"])
    link(dent.outputs[0], fine.inputs["Normal"]), link(fine.outputs[0], b.inputs["Normal"])
    return m


def pbr(name, folder, size=1.0, bump=0.5, tint=None, wet=0.0, coords="Object"):
    """Scanned material from a folder of maps (Poly Haven, ambientCG; both CC0). `size` is the width in scene units one tile covers.
    Box projection, so nothing needs unwrapping; relief comes from the displacement map, because a normal map turns wrong under box
    projection. `wet` 0..1 darkens and polishes the low parts first, the way water really collects."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    co, mp = new("ShaderNodeTexCoord"), new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    link(co.outputs[coords], mp.inputs[0])

    def tex(words, data=True):
        hit = next((f for w in words for f in sorted(Path(folder).resolve().iterdir()) if w in f.name.lower() and f.suffix.lower() in (".jpg", ".png", ".exr")), None)
        if not hit:
            return None
        n = new("ShaderNodeTexImage")
        n.image, n.projection, n.projection_blend = bpy.data.images.load(str(hit), check_existing=True), "BOX", 0.25
        if data:
            n.image.colorspace_settings.name = "Non-Color"
        link(mp.outputs[0], n.inputs[0])
        return n.outputs[0]

    def math_(op, a, c):
        n = new("ShaderNodeMath")
        n.operation, n.use_clamp = op, True
        for i, v in enumerate((a, c)):
            link(v, n.inputs[i]) if hasattr(v, "links") else setattr(n.inputs[i], "default_value", v)
        return n.outputs[0]
    colour, rough, height = tex(("diff", "color", "col"), False), tex(("rough",)), tex(("disp", "height"))
    hue = new("ShaderNodeHueSaturation")
    link(colour, hue.inputs["Color"])
    colour = hue.outputs[0]
    if tint:
        mx = new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value, mx.inputs[7].default_value = 1, (*tint, 1)
        link(colour, mx.inputs[6])
        colour = mx.outputs[2]
    link(colour, b.inputs["Base Color"])
    rough = rough or 0.6
    if wet:
        soak = math_("MULTIPLY", math_("SUBTRACT", 1.0, height), 2 * wet) if height else wet
        rough = math_("MULTIPLY", rough, math_("SUBTRACT", 1.0, math_("MULTIPLY", soak, 0.92)))
        link(math_("SUBTRACT", 1.0, math_("MULTIPLY", soak, 0.45)), hue.inputs["Value"])
    link(rough, b.inputs["Roughness"]) if hasattr(rough, "links") else setattr(b.inputs["Roughness"], "default_value", rough)
    if height:
        bp = new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, size * 0.02
        link(height, bp.inputs["Height"]), link(bp.outputs[0], b.inputs["Normal"])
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


def model(path, location=(0, 0, 0), turn=0, scale=1.0):
    """A .glb/.gltf as one object standing on its own base."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    root = bpy.data.objects.new(Path(path).stem, None)
    bpy.context.scene.collection.objects.link(root)
    for ob in set(bpy.data.objects) - before - {root}:
        if ob.parent is None:
            ob.parent = root
    root.location, root.rotation_euler, root.scale = location, (0, 0, math.radians(turn)), (scale,) * 3
    return root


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


def tip(ob, frames: dict, half, height, every=1):
    """Rock something that stands on a floor: {frame: angle}. It turns on the edge that touches (`half` = half its width along X,
    `height` = its centre above the floor), never on its centre, which would push a corner through the ground."""
    x0, z0 = ob.location.x, ob.location.z - height
    ks = sorted(frames)
    for a, b in zip(ks, ks[1:]):
        for f in range(a, b + 1, every):
            t = (f - a) / (b - a)
            ang = frames[a] + (frames[b] - frames[a]) * t * t * (3 - 2 * t)
            edge = math.copysign(half, ang)
            ob.location.x = x0 + edge - edge * math.cos(ang) + height * math.sin(ang)
            ob.location.z = z0 + edge * math.sin(ang) + height * math.cos(ang)
            ob.rotation_euler.y = ang
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)


def steps(ob, path, frames: dict):
    """Stop-motion: {frame: value} held, no interpolation. Animate on twos and leave motion blur off, or clay reads as plastic."""
    for f, v in frames.items():
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    for fc in curves(ob):
        for p in fc.keyframe_points:
            p.interpolation = "CONSTANT"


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


# ---------------------------------------------------------------- crowds with Geometry Nodes
class Field:
    """A value per instance, written as arithmetic: 1 + a * 2, a.sin(), a.clamp(), a.min(b). Each operation becomes a Math node."""

    def __init__(self, nt, socket):
        self.nt, self.socket = nt, socket

    def _op(self, op, *others, first=None):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((self, *others) if first is None else (first, self)):
            if isinstance(v, Field):
                self.nt.links.new(v.socket, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return Field(self.nt, n.outputs[0])

    def __add__(self, o): return self._op("ADD", o)
    def __sub__(self, o): return self._op("SUBTRACT", o)
    def __mul__(self, o): return self._op("MULTIPLY", o)
    def __truediv__(self, o): return self._op("DIVIDE", o)
    def __pow__(self, o): return self._op("POWER", o)
    def __gt__(self, o): return self._op("GREATER_THAN", o)
    def __rsub__(self, o): return self._op("SUBTRACT", first=o)
    __radd__, __rmul__ = __add__, __mul__
    def sin(self): return self._op("SINE")
    def exp(self): return self._op("EXPONENT")
    def loop(self): return self._op("FRACT")  # 0..1 for ever: rain, ripples, conveyor belts
    def min(self, o): return self._op("MINIMUM", o)
    def max(self, o): return self._op("MAXIMUM", o)
    def clamp(self): return self.max(0.0).min(1.0)

    def back(self, over=1.7):
        """0..1 in, 0..1 out with one overshoot: a mass that arrives, passes and settles."""
        u = self.clamp() - 1.0
        return u * u * u * (over + 1) + u * u * over + 1.0


def crowd(name, points, attrs: dict, thing, turn=None, lift=None, size=None):
    """Thousands of copies of `thing`, one node tree, no keyframes. attrs: {"arrive": [one number per point], ...}.
    turn(a) gives (axis angle in the floor plane, angle); lift(a) a height; size(a) a scale. `a.frame` is time, `a.arrive` your data.

        crowd("field", pts, {"arrive": when, "axis": ang}, disc, turn=lambda a: (a.axis, ((a.frame - a.arrive) / 11).back() * math.pi))
    """
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in points], [], [])
    for k, values in attrs.items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", [float(v) for v in values])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    thing.hide_render = True
    nt = bpy.data.node_groups.new(name, "GeometryNodeTree")
    nt.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    nt.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    new, link = nt.nodes.new, nt.links.new

    class A:
        frame = Field(nt, new("GeometryNodeInputSceneTime").outputs["Frame"])
    for k in attrs:
        n = new("GeometryNodeInputNamedAttribute")
        n.data_type, n.inputs["Name"].default_value = "FLOAT", k
        setattr(A, k, Field(nt, next(o for o in n.outputs if o.enabled and o.name == "Attribute")))
    gi, go, inst, info = new("NodeGroupInput"), new("NodeGroupOutput"), new("GeometryNodeInstanceOnPoints"), new("GeometryNodeObjectInfo")
    info.inputs["Object"].default_value = thing
    info.inputs["As Instance"].default_value = True

    def plug(v, socket):
        link(v.socket, socket) if isinstance(v, Field) else setattr(socket, "default_value", v)
    points_socket = gi.outputs[0]
    if lift:
        sp, xyz = new("GeometryNodeSetPosition"), new("ShaderNodeCombineXYZ")
        plug(lift(A), xyz.inputs[2]), link(xyz.outputs[0], sp.inputs["Offset"]), link(points_socket, sp.inputs["Geometry"])
        points_socket = sp.outputs[0]
    link(points_socket, inst.inputs["Points"]), link(info.outputs["Geometry"], inst.inputs["Instance"])
    if turn:
        axis, angle = turn(A)
        rot, xyz = new("FunctionNodeAxisAngleToRotation"), new("ShaderNodeCombineXYZ")
        axis = axis if isinstance(axis, Field) else A.frame * 0.0 + axis
        plug((axis + math.pi / 2).sin(), xyz.inputs[0]), plug(axis.sin(), xyz.inputs[1])
        link(xyz.outputs[0], rot.inputs["Axis"]), plug(angle, rot.inputs["Angle"]), link(rot.outputs[0], inst.inputs["Rotation"])
    if size:
        cb = new("ShaderNodeCombineXYZ")
        v = size(A)
        for i in range(3):
            plug(v, cb.inputs[i])
        link(cb.outputs[0], inst.inputs["Scale"])
    link(inst.outputs[0], go.inputs[0])
    ob.modifiers.new("crowd", "NODES").node_group = nt
    return ob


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
