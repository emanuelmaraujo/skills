"""ACORDE, 14 s. Fictional coffee roaster "Compasso". Beans fall on porcelain cups; each contact is a note.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6/acorde/scene.py -- <out> [draft|final|events] [frames a,b,c]
The set is built 10x real size (see studio.physics).
"""
import math
import random
import sys
from pathlib import Path

import bpy
import studio as st
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT, MODE = Path(args[0]), args[1] if len(args) > 1 else "draft"
FRAMES = [int(f) for f in args[2].split(",")] if len(args) > 2 else None
FPS = 24
sc = st.reset(FPS, 14, (1920, 1080))
sc.gravity = (0, 0, -98.1)
print("device", st.quality(sc, "CYCLES", 40 if MODE == "draft" else 56, 40 if MODE == "draft" else 100))

# ---- set
porcelain = st.material("porcelain", (0.80, 0.79, 0.76), 0.16, vary=0.05, vary_scale=1.5, bump=0.04, bump_scale=30, Coat_Weight=0.7, Coat_Roughness=0.05, Subsurface_Weight=0.08, Subsurface_Scale=0.05)
table_mat = st.wood("walnut", (0.050, 0.030, 0.019), (0.170, 0.102, 0.062), scale=0.22, rough=0.34)
wall_mat = st.material("limewash", (0.33, 0.35, 0.37), 0.9, vary=0.10, vary_scale=0.35, bump=0.35, bump_scale=6)
bean_mats = [st.material(f"bean{i}", c, 0.38, vary=0.10, vary_scale=14, bump=0.25, bump_scale=40, Coat_Weight=0.25, Coat_Roughness=0.25)
             for i, c in enumerate([(0.062, 0.026, 0.012), (0.085, 0.036, 0.016), (0.045, 0.020, 0.010)])]
table = st.box("table", (16, 7, 0.4), table_mat, 0.05, (0, 0.6, -0.2))
wall = st.box("wall", (24, 0.2, 12), wall_mat, 0.01, (0, 4.2, 5))


def cup(name, x, y, r, h):
    t = 0.035 + r * 0.02
    prof = [(0.0, 0.035), (r * 0.50, 0.035), (r * 0.54, 0.0), (r * 0.62, 0.0), (r * 0.66, 0.05), (r * 0.90, h * 0.42), (r, h),
            (r - t, h), (r * 0.90 - t, h * 0.42), (r * 0.55, 0.13), (0.0, 0.11)]
    ob = st.lathe(name, st.rounded_profile(prof, 0.10 if r > 0.4 else 0.07, 6), porcelain, 96, (x, y, 0))
    return ob


# low to high, left to right: the row is an instrument
SPEC = [("c1", -2.35, 0.10, 0.62, 0.86), ("c2", -1.02, -0.22, 0.52, 0.74), ("c3", 0.14, 0.14, 0.44, 0.63), ("c4", 1.12, -0.18, 0.37, 0.54), ("c5", 1.95, 0.12, 0.31, 0.46)]
cups = {n: cup(n, x, y, r, h) for n, x, y, r, h in SPEC}


def bean_mesh(i):
    rng = random.Random(i)
    a, b, c = 0.060 * rng.uniform(.92, 1.08), 0.044 * rng.uniform(.92, 1.08), 0.034
    verts, faces, nu, nv = [], [], 36, 20
    for v in range(nv + 1):
        th = math.pi * v / nv
        for u in range(nu):
            ph = 2 * math.pi * u / nu
            x, y, z = math.cos(th), math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph)
            zz = z if z > 0 else z * 0.42
            if z < 0:  # the crease on the flat side, slightly curved
                zz += 0.42 * math.exp(-((y - 0.10 * math.sin(x * 2.4)) / 0.11) ** 2) * (1 - x * x) ** 0.5
            verts.append((a * x, b * y, c * zz))
    for v in range(nv):
        for u in range(nu):
            faces.append((v * nu + u, v * nu + (u + 1) % nu, (v + 1) * nu + (u + 1) % nu, (v + 1) * nu + u))
    me = st._object(f"beanmesh{i}", verts, faces, bean_mats[i % 3]).data
    bpy.data.objects.remove(bpy.data.objects[f"beanmesh{i}"])
    return me


meshes = [bean_mesh(i) for i in range(6)]
SLOW = 0.42  # a high-speed camera: a falling bean has to be readable
st.physics(sc, 20, 20, SLOW)
st.body(table, False, shape="BOX", friction=0.6, bounce=0.35)
for n, x, y, r, h in SPEC:  # a coarse cup for the solver
    t = 0.05 + r * 0.02
    sim = st.lathe(n + ".sim", [(0, 0), (r * .62, 0), (r * .90, h * .42), (r, h), (r - t, h), (r * .90 - t, h * .42), (r * .55, .13), (0, .12)], None, 28, (x, y, 0))
    sim.hide_render = True
    st.body(sim, False, shape="MESH", friction=0.35, bounce=0.55)
sim_bean = st.box("simbean", (0.120, 0.086, 0.052), None, 0.001).data
sim_bean = bpy.data.meshes.new("simbean")
sim_bean.from_pydata([(.06 * math.cos(a) * k, .043 * math.sin(a) * k, z) for z, k in ((-.013, .8), (.004, 1), (.028, .62)) for a in [math.pi * i / 5 for i in range(10)]], [], [tuple(range(10))[::-1], tuple(range(20, 30))])
bpy.data.objects.remove(bpy.data.objects["simbean"])

beans = []


def bean(frame, pos, seed):
    rng = random.Random(seed)
    look = bpy.data.objects.new(f"bean{len(beans):03d}", meshes[seed % 6])
    sc.collection.objects.link(look)
    ob = st.proxy(look, sim_bean)
    ob.location, ob.rotation_euler = pos, [rng.uniform(0, 6.28) for _ in range(3)]
    rb = st.body(ob, True, 0.0002, "CONVEX_HULL", 0.45, 0.45, 0.002)
    rb.kinematic = True
    rb.keyframe_insert("kinematic", frame=max(0, frame - 1))
    rb.kinematic = False
    rb.keyframe_insert("kinematic", frame=frame)
    beans.append(ob)


H = 2.6
rim = {n: (x, y, r, h) for n, x, y, r, h in SPEC}
SOLO = [("c1", 26, 262), ("c3", 70, 250), ("c5", 88, 285), ("c2", 104, 268), ("c4", 116, 280)]  # (cup, release frame, angle on the rim)
for i, (n, f, deg) in enumerate(SOLO):
    x, y, r, h = rim[n]
    bean(f, (x + (r - 0.05) * math.cos(math.radians(deg)), y + (r - 0.05) * math.sin(math.radians(deg)), H), 11 + i)
rng = random.Random(4)
for k in range(190):  # the handful: left to right, thickening, then gone
    u = rng.random()
    n = SPEC[min(4, int(u * 5))]
    away = rng.random() < 0.30
    rad = n[3] * (rng.uniform(1.0, 1.7) if away else rng.uniform(0, 0.86))
    a = rng.uniform(0, 6.28)
    bean(round(142 + u * 44 + rng.uniform(-6, 6)), (n[1] + rad * math.cos(a), n[2] + rad * math.sin(a) * 0.8, H + rng.uniform(0, .9)), 100 + k)

# The film used to open on 1.4 s of empty cup. The first bean now starts already falling: its own baked track is played 30 frames
# earlier and everybody else keeps theirs, so every frame after the first cut is still the one rendered before.
EARLY, motion = 30, OUT / "motion.npy"
if motion.exists() and not (OUT / "early.npy").exists():
    import numpy as np
    track = np.load(motion)
    track[:60, 0] = np.concatenate([track[EARLY:EARLY + 60, 0]])
    np.save(OUT / "early.npy", track)
st.bake(sc, beans, OUT / "early.npy" if motion.exists() else motion)
print("simulation ready", flush=True)

# ---- light: before dawn, then the sun finds the table
sky = st.area("sky", (-6, -1.0, 6.5), (0, 0.5, 0.2), (5, 5), 1, 9000)
st.key(sky.data, "energy", {1: 380, 150: 420, 250: 900}, "SINE", "EASE_IN_OUT")
rimlight = st.area("rim", (5.2, 2.6, 2.6), (0, -0.2, 0.3), (2.4, 0.5), 110, 7000, 70)
sun_from, sun_at = (-9.5, -7.0, 8.2), (0.2, 0.5, 0.2)
s = st.sun(sun_from, sun_at, 0, 4000, 0.55)
st.key(s.data, "energy", {132: 0.0, 200: 5.0, 260: 8.5}, "SINE", "EASE_IN_OUT")
window = st.window_gobo((-5.7, -3.9, 5.05), sun_at, (3, 2), (1.55, 1.75), 0.20, 14)
st.key(window, "location", {132: (-7.2, -3.0, 5.5), 228: (-5.6, -4.0, 5.0)}, "SINE", "EASE_OUT")
# The café's name is painted on the glass. The sun is parallel, so a flat word lifted along its rays casts itself undistorted.
ray = (Vector(sun_from) - Vector(sun_at)).normalized()
pane_at = Vector((0.0, 1.9, 0))
glass = st.window_gobo(pane_at + ray * 6.2, pane_at, (2, 1), (6.4, 3.3), 0.16, 14)
glass.location += glass.matrix_basis.to_3x3() @ Vector((-3.0, 0, 0))
FONT = "C:/Windows/Fonts/georgiab.ttf"
black = st.material("paint", (0, 0, 0), 1)
sign = [st.text("acorde", FONT, 2.05, mat=black, location=pane_at + Vector((0, -0.42, 0)) + ray * 2.6, rotation=(0, 0, 0), spacing=0.95),
        st.text("café compasso", FONT, 0.33, mat=black, location=pane_at + Vector((-0.82, 0.86, 0)) + ray * 1.3, rotation=(0, 0, 0), spacing=1.08)]
for o in sign:
    o.visible_camera = o.visible_glossy = False
for o in (glass, *sign):  # the light slides the last hand's width and stops
    end = o.location.copy()
    st.key(o, "location", {229: end + Vector((-1.5, 0.25, 0)), 276: end}, "SINE", "EASE_OUT")
for o, first in ((window, True), (glass, False), *((o, False) for o in sign)):
    for f, hidden in ((1, not first), (229, first)):
        o.hide_render = hidden
        o.keyframe_insert("hide_render", frame=f)
st.world(sc, (0.10, 0.15, 0.26), 0.10)

# ---- four shots
c1 = st.camera((-2.75, -2.55, 1.25), (-2.43, -0.46, 0.9), 70, 0.42, name="close")
# falls with the bean, meets the rim with it (frame 5), then swings over the cup to watch it run round the bottom
st.move_camera(c1, {1: ((-2.95, -2.75, 1.45), (-2.42, -0.46, 1.86)), 6: ((-2.95, -2.68, 1.50), (-2.38, -0.42, 0.94)),
                    22: ((-2.78, -1.85, 2.45), (-2.24, 0.14, 0.30)), 68: ((-2.62, -1.45, 2.42), (-2.25, 0.24, 0.20))},
               {1: (-2.43, -0.46, 2.0), 6: (-2.43, -0.46, 0.98), 22: (-2.2, 0.25, 0.14), 68: (-2.26, 0.32, 0.14)})
c2 = st.camera((3.6, -3.0, 0.75), (0.8, 0, 0.45), 60, 0.50, name="row")
st.move_camera(c2, {66: ((4.3, -4.3, 1.15), (0.85, 0.0, 0.50)), 150: ((3.5, -4.7, 1.25), (0.25, 0.0, 0.52))})
c3 = st.camera((0, -7.6, 1.9), (0, 0, 0.7), 50, 0.45, name="wide")
st.move_camera(c3, {142: ((-0.7, -8.2, 1.35), (-0.25, 0, 0.92)), 236: ((-0.2, -7.6, 1.75), (-0.2, 0, 0.72))})
c4 = st.camera((0, -4.8, 6.4), (0, 0.4, 0), 50, 0.8, name="above")
st.move_camera(c4, {224: ((-0.2, -4.2, 9.0), (-0.05, 1.02, 0.0)), 300: ((0.0, -4.0, 9.5), (0.0, 1.08, 0.0))}, ease="SINE")
sc.camera = c1
for f, c in ((1, c1), (69, c2), (147, c3), (229, c4)):
    st.cut(f, c)

if MODE == "events":
    ev = st.contacts(sc, beans, {**cups, "table": table}, OUT / "contacts.json", threshold=2.2, speed=SLOW)
    print(len(ev), "contacts;", {k: sum(e["surface"] == k for e in ev) for k in [*cups, "table", "pile"]})
    print([(e["t"], e["surface"], e["strength"]) for e in ev[:14]])
else:
    st.render(sc, OUT / MODE, FRAMES)
