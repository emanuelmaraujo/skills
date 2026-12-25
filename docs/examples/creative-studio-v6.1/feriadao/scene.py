"""FERIADÃO: a packed beach in a sardine tin. 7.5 s, 4:5. One unit is one centimetre, so f-stops are divided by 100.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6.1/feriadao/scene.py -- draft|still|final OUT [frames]
Needs CC0 maps in build/v61/3d/cc0 (coast_sand_03, kloofendal_48d_partly_cloudy_puresky).
"""
import math
import random
import sys
from pathlib import Path

import bpy
import studio as st
from mathutils import Matrix, Vector

mode, out, *rest = sys.argv[sys.argv.index("--") + 1:]
CC0 = Path("build/v61/3d/cc0")
FPS, SECONDS = 24, 7.5
sc = st.reset(FPS, SECONDS, (1080, 1350))
END = sc.frame_end
rng = random.Random(7)

# ---- the tin: 11 x 7.6 x 2.5 cm, rounded rectangle
L, W, H, R = 11.0, 7.6, 2.5, 1.9


def ring(inset=0.0, n=10):
    pts = []
    for cx, cy, a0 in ((L / 2 - R, W / 2 - R, 0), (-L / 2 + R, W / 2 - R, 90), (-L / 2 + R, -W / 2 + R, 180), (L / 2 - R, -W / 2 + R, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + (R - inset) * math.cos(a), cy + (R - inset) * math.sin(a)))
    return pts


def loft(name, layers, mat, cap=False):
    """layers: [(inset, z)]"""
    v, f, n = [], [], len(ring())
    for ins, z in layers:
        v += [(x, y, z) for x, y in ring(ins)]
    for k in range(len(layers) - 1):
        for i in range(n):
            f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    if cap:
        f.append(tuple(range((len(layers) - 1) * n, len(layers) * n)))
    return st._object(name, v, f, mat)


tin = st.material("tin", (0.78, 0.77, 0.74), 0.22, 1.0, vary=0.10, vary_scale=2.2, bump=0.25, bump_scale=2.5)
gold = st.material("lacquer", (0.86, 0.60, 0.26), 0.24, 1.0, vary=0.08, vary_scale=1.5)
red = st.material("litho", (0.62, 0.035, 0.03), 0.30, 0.0, vary=0.05, vary_scale=1.2, bump=0.12, bump_scale=2.0, Coat_Weight=0.8, Coat_Roughness=0.12)
cream = st.material("cream", (0.86, 0.80, 0.66), 0.32, vary=0.03, Coat_Weight=0.8, Coat_Roughness=0.12)
wall = [(0.35, 0.0), (0.10, 0.03), (0.0, 0.16), (0.0, 0.24), (0.05, 0.30)]
loft("foot", wall, tin)
loft("label", [(0.05, 0.30), (0.05, 2.12)], red)
loft("lip", [(0.05, 2.12), (0.0, 2.20), (-0.06, 2.30), (-0.10, 2.42), (-0.06, 2.50), (0.02, 2.52), (0.09, 2.47), (0.12, 2.36), (0.14, 1.2)], tin)
loft("inside", [(0.14, 2.3), (0.16, 0.3)], gold)

# print on the side: front of the tin
for body, size, x, z, f in (("feriadão", 1.45, -0.05, 0.86, "C:/Windows/Fonts/georgiab.ttf"),
                            ("praia ao próprio suor  ·  peso líquido 43 pessoas", 0.27, 0, 0.45, "C:/Windows/Fonts/georgiab.ttf")):
    st.text(body, f, size, 0.002, 0.0, cream, (x, -W / 2 + 0.045, z), spacing=0.96)

# lid: peeled back and rolled, the ring still on it
v, f, steps, wid = [], [], 90, 4.6
for i in range(steps + 1):
    t = i / steps
    a = t * 2 * math.pi * 1.55
    rad = 1.05 - 0.42 * t
    x, z = L / 2 + 0.15 + rad * math.sin(a) * 0.95, H + 0.02 + 1.05 - rad * math.cos(a) * 0.98
    for y in (-wid / 2, wid / 2):
        v.append((x, y + 0.02 * math.sin(i * .7), z))
for i in range(steps):
    f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
lid = st._object("lid", v, f, tin)
lid.data.materials.append(gold)
so = lid.modifiers.new("thick", "SOLIDIFY")
so.thickness, so.material_offset, so.offset = 0.035, 1, 0
lid.modifiers.new("b", "BEVEL").width = 0.012

# ---- beach inside
LEVEL = 1.72
sand = st.pbr("sand", CC0 / "coast_sand_03", 7.0, 0.9, (1.0, 0.93, 0.80))
v, f, nx, ny = [], [], 150, 104
sea_edge = lambda y: -3.15 + 0.22 * math.sin(y * 1.3 + .6) + 0.10 * math.sin(y * 3.1)
for j in range(ny + 1):
    for i in range(nx + 1):
        x, y = -L / 2 + L * i / nx, -W / 2 + W * j / ny
        slope = LEVEL - 0.55 * max(0, min(1, (sea_edge(y) + 0.45 - x) / 1.6))
        v.append((x, y, slope + 0.05 * math.sin(x * 2.1 + y) * math.sin(y * 1.7) + rng.uniform(-.008, .008)))
for j in range(ny):
    for i in range(nx):
        x, y = -L / 2 + L * (i + .5) / nx, -W / 2 + W * (j + .5) / ny
        dx, dy = max(0, abs(x) - (L / 2 - R)), max(0, abs(y) - (W / 2 - R))
        if math.hypot(dx, dy) < R - 0.10:
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
st._object("sand", v, f, sand)
water = st.material("resin", (0.10, 0.62, 0.66), 0.05, bump=0.18, bump_scale=1.1, Transmission_Weight=0.92, IOR=1.33, Coat_Weight=0.5)
water.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.06
foam = st.material("foam", (0.92, 0.95, 0.94), 0.7, bump=0.6, bump_scale=9, Subsurface_Weight=0.3, Subsurface_Scale=0.05)
v, f = [], []
for j in range(ny + 1):
    y = -W / 2 + W * j / ny
    dy = max(0, abs(y) - (W / 2 - R))
    x0 = -(L / 2 - R) - math.sqrt(max(0, (R - .14) ** 2 - dy ** 2))
    for i in range(25):
        v.append((x0 + (sea_edge(y) + 0.02 - x0) * i / 24, y, LEVEL - 0.20 + 0.03 * math.sin(i * .9 + y * 2)))
f = [(j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i) for j in range(ny) for i in range(24) if abs(-W / 2 + W * (j + .5) / ny) < W / 2 - .12]
sea = st._object("sea", v, f, water)
for off, wd in ((0.0, 0.055), (-0.55, 0.032), (-1.0, 0.024)):
    cu = bpy.data.curves.new("foam", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", wd, 3
    lim = W / 2 - (0.25 if off == 0 else 0.6 if off > -.6 else 1.0)
    n = 90
    sp = cu.splines.new("POLY")
    sp.points.add(n)
    for i, p in enumerate(sp.points):
        y = -lim + 2 * lim * i / n
        p.co = (sea_edge(y * (1 + off * .2)) + off + rng.uniform(-.03, .03), y, LEVEL - 0.17, 1)
        p.radius = rng.uniform(.5, 1.5)
    cu.materials.append(foam)
    o = bpy.data.objects.new("foam", cu)
    o.scale.z = 1
    sc.collection.objects.link(o)

# ---- umbrellas: one mesh with a shape key from closed to open
PAL = [((.80, .03, .03), (.90, .87, .80)), ((.93, .52, .03), (.90, .87, .80)), ((.02, .20, .55), (.90, .87, .80)), ((.93, .72, .06), (.80, .06, .05)),
       ((.02, .42, .32), (.90, .87, .80)), ((.86, .20, .34), (.93, .72, .10)), ((.04, .48, .62), (.93, .80, .20)), ((.90, .87, .80), (.90, .87, .80))]
cloth = {}


def fabric(c):
    if c not in cloth:
        cloth[c] = st.material("cloth", c, 0.75, vary=0.05, vary_scale=5, bump=0.3, bump_scale=60, Subsurface_Weight=0.0, Sheen_Weight=0.2)
    return cloth[c]


white = st.material("pole", (0.88, 0.87, 0.84), 0.35)


def umbrella(x, y, r, h, colors, turn, tilt, name="u"):
    """returns the canopy object (its shape key `open`), standing at x, y"""
    seg, rings, opened, closed, faces, idx = 48, 8, [], [], [], []
    for k in range(rings + 1):
        t = k / rings
        for s in range(seg):
            a = 2 * math.pi * s / seg
            sag = abs(math.sin(a * 4)) ** .7  # eight ribs, cloth sagging between them
            rr = r * t * (1 - 0.055 * sag * t)
            opened.append((rr * math.cos(a), rr * math.sin(a), h - r * 0.42 * t ** 1.7 - 0.03 * sag * t * r + (0.05 * r if t == 1 else 0) * 0))
            cr = 0.10 * r * (t * (1.5 - t)) * 2 * (1 - 0.45 * sag)
            closed.append((cr * math.cos(a), cr * math.sin(a), h - r * 1.02 * t))
    for k in range(rings):
        for s in range(seg):
            faces.append((k * seg + s, (k + 1) * seg + s, (k + 1) * seg + (s + 1) % seg, k * seg + (s + 1) % seg))
            idx.append(int(s / 6) % 2)
    ob = st._object(name, opened, faces, None)
    for c in colors:
        ob.data.materials.append(fabric(c))
    ob.data.polygons.foreach_set("material_index", idx)
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="closed")
    for d, co in zip(k.data, closed):
        d.co = co
    so = ob.modifiers.new("t", "SOLIDIFY")
    so.thickness = 0.018
    pole = st.lathe("pole", [(0, -.4), (.022, -.4), (.022, h + .05), (.05, h + .07), (.045, h + .12), (0, h + .15)], white, 12)
    pole.parent = ob
    ob.location, ob.rotation_euler = (x, y, LEVEL), (tilt[0], tilt[1], turn)
    return ob


def pop(ob, f):
    """grows from the sand closed, then opens with one overshoot"""
    st.key(ob, "scale", {f - 1: (0, 0, 0), f + 3: (1.04, 1.04, 1.12), f + 5: (1, 1, 1)}, "SINE", "EASE_OUT")
    k = ob.data.shape_keys.key_blocks["closed"]
    k.slider_min = -0.3
    for fr, val in ((f + 3, 1), (f + 6, -0.14), (f + 8, 0.06), (f + 10, 0)):
        k.value = val
        k.keyframe_insert("value", frame=fr)


# ---- people: painted scale figures, 1.6 cm tall
SKIN = [(.42, .20, .11), (.20, .085, .045), (.62, .36, .24), (.30, .14, .075), (.72, .45, .33)]
skins = [st.material(f"skin{i}", c, 0.42, vary=0.04, Subsurface_Weight=0.15, Subsurface_Scale=0.04) for i, c in enumerate(SKIN)]
hair = [st.material(f"hair{i}", c, 0.5) for i, c in enumerate([(.02, .015, .01), (.10, .05, .025), (.55, .52, .48)])]
suits = [st.material(f"suit{i}", c, 0.4) for i, c in enumerate([(.80, .04, .05), (.02, .25, .60), (.95, .60, .04), (.02, .45, .30), (.85, .85, .80), (.55, .05, .35)])]


def limb(a, b, ra, rb, mat, parent):
    a, b = Vector(a), Vector(b)
    n, d = 6, (b - a).length
    prof = [(ra * math.sin(math.pi / 2 * i / n), -ra * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    prof += [(rb * math.cos(math.pi / 2 * i / n), d + rb * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    ob = st.lathe("limb", prof, mat, 14)
    ob.location, ob.rotation_mode = a, "QUATERNION"
    ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    ob.parent = parent
    return ob


POSE = {  # hip, chest, head, knees, feet, elbows, hands
    "stand": ((0, 0, .80), (0, 0, 1.18), (0, .01, 1.46), (.10, -.02, .42), (.11, 0, .03), (.25, .02, .98), (.27, -.08, .74)),
    "lie": ((0, 0, .11), (0, .38, .12), (0, .68, .15), (.10, -.36, .16), (.12, -.74, .06), (.26, .40, .07), (.15, .74, .07)),
    "sit": ((0, 0, .12), (0, .06, .50), (0, .05, .78), (.12, -.38, .36), (.13, -.60, .04), (.26, .14, .32), (.22, .26, .05)),
}


def person(pose, seed, loc, turn, scale=1.0):
    q = random.Random(seed)
    root = bpy.data.objects.new("person", None)
    sc.collection.objects.link(root)
    hip, chest, head, knee, foot, elbow, hand = POSE[pose]
    sk, su, ha, top = q.choice(skins), q.choice(suits), q.choice(hair), q.random() < .5
    limb(hip, chest, .125, .145, su if top else sk, root)
    limb(hip, (hip[0], hip[1], hip[2] + .02), .15, .14, su, root)
    limb(chest, head, .05, .05, sk, root)
    limb(head, (head[0], head[1], head[2] + .035), .105, .10, sk, root)
    limb((head[0], head[1] + .03, head[2] + .05), (head[0], head[1] + .04, head[2] + .07), .105, .10, ha, root)
    for s in (-1, 1):
        k, ft, e, hd = ((s * p[0], p[1], p[2]) for p in (knee, foot, elbow, hand))
        limb((s * .075, hip[1], hip[2]), k, .078, .056, su if not top else sk, root)
        limb(k, ft, .055, .04, sk, root)
        limb(ft, (ft[0], ft[1] - .09, ft[2]), .04, .035, sk, root)
        limb((s * .15, chest[1], chest[2] + .05), e, .05, .04, sk, root)
        limb(e, hd, .038, .032, sk, root)
    root.location, root.rotation_euler, root.scale = loc, (0, 0, turn), (scale,) * 3
    return root


def towel(x, y, turn, c):
    o = st.box("towel", (.62, 1.5, .03), fabric(c), .012, (x, y, LEVEL + .045))
    o.rotation_euler.z = turn
    return o


# the first bather has the whole beach
hero_u = umbrella(0.55, 0.55, 0.98, 1.75, PAL[0], .2, (0.10, -0.12), "hero")
pop(hero_u, 2)
st.key(towel(0.35, -0.55, 0.25, (.93, .72, .06)), "scale", {5: (1, 0, 1), 10: (1, 1.08, 1), 12: (1, 1, 1)}, "SINE", "EASE_OUT")
first = person("lie", 3, (0.35, -0.55, LEVEL + .06), .25)
st.key(first, "scale", {9: (0, 0, 0), 14: (1.12, 1.12, 1.12), 17: (1, 1, 1)}, "SINE", "EASE_OUT")

spots, tries = [(0.55, 0.55), (0.35, -0.55)], 0
while len(spots) < 45 and tries < 60000:
    tries += 1
    x, y = rng.uniform(-2.75, L / 2 - .55), rng.uniform(-W / 2 + .5, W / 2 - .5)
    dx, dy = max(0, abs(x) - (L / 2 - R)), max(0, abs(y) - (W / 2 - R))
    near = 1.02 if tries < 20000 else .86
    if math.hypot(dx, dy) < R - .55 and all(math.hypot(x - a, y - b) > near for a, b in spots) and math.hypot(x - .35, y + .55) > 1.0:
        spots.append((x, y))
crowd = spots[2:]
rng.shuffle(crowd)
crowd.sort(key=lambda p: rng.random() - 0.10 * abs(p[0]))
arrivals, F0, F1 = [], 20, 104
for i, (x, y) in enumerate(crowd):
    t = i / (len(crowd) - 1)
    fr = round(F0 + (F1 - F0) * t ** 0.62)  # accelerates
    arrivals.append(fr)
    u = umbrella(x, y, rng.uniform(.66, .92), rng.uniform(1.25, 2.05), PAL[rng.randrange(8)], rng.uniform(0, 6.28), (rng.uniform(-.16, .16), rng.uniform(-.16, .16)))
    pop(u, fr)
    if i % 2 == 0:
        a, d = rng.uniform(0, 6.28), rng.uniform(.45, .62)
        p = person(rng.choice(("stand", "sit", "sit", "lie")), 50 + i, (x + d * math.cos(a), y + d * math.sin(a) * .8, LEVEL + .03), rng.uniform(0, 6.28))
        st.key(p, "scale", {fr + 1: (0, 0, 0), fr + 6: (1.1, 1.1, 1.15), fr + 8: (1, 1, 1)}, "SINE", "EASE_OUT")
for i in range(7):  # and the ones in the water
    y = -2.5 + i * .82 + rng.uniform(-.1, .1)
    p = person("stand", 90 + i, (sea_edge(y) - rng.uniform(.45, 1.15), y, LEVEL - .98), rng.uniform(0, 6.28))
    fr = 34 + i * 9
    st.key(p, "scale", {fr: (0, 0, 0), fr + 5: (1.1, 1.1, 1.1), fr + 7: (1, 1, 1)}, "SINE", "EASE_OUT")

# ---- the one who arrives late, moved like a toy: hop, hop, stop
late = person("stand", 11, (0, 0, 0), 0, 1.0)
cooler = st.box("cooler", (.42, .30, .32), suits[1], .03, (.42, -.05, .60))
st.box("cooler lid", (.46, .34, .09), suits[4], .03, (0, 0, .19)).parent = cooler
cooler.parent = late
path = [(-7.6, -7.4), (-6.5, -7.0), (-5.3, -6.7), (-4.15, -6.45), (-3.1, -6.3)]
hop, F = {}, 112
for i, (x, y) in enumerate(path):
    hop[F] = (x, y, 0.0)
    if i < len(path) - 1:
        nx_, ny_ = path[i + 1]
        hop[F + 3] = ((x + nx_) / 2, (y + ny_) / 2, .55)
    F += 6
ARRIVE = F - 6
st.key(late, "location", {1: (-14, -9, 0), 111: (-14, -9, 0), **hop}, "SINE", "EASE_IN_OUT")
st.key(late, "rotation_euler", {112: (0, 0, 1.75), ARRIVE: (0, 0, 2.55), ARRIVE + 7: (-.10, 0, 2.55), ARRIVE + 14: (-.10, 0, 2.55), ARRIVE + 19: (0, 0, 2.9)}, "SINE", "EASE_IN_OUT")
own = umbrella(-2.05, -6.55, 1.12, 1.95, PAL[3], .1, (-.12, .10), "own")
own.location.z = 0
towel(-2.0, -7.55, 1.35, (.02, .42, .32)).location.z = -9
pop(own, ARRIVE + 18)

# ---- counter, light, camera
counter = st.material("formica", (0.33, 0.62, 0.55), 0.30, vary=0.05, vary_scale=0.25, bump=0.05, bump_scale=14, Coat_Weight=0.25, Coat_Roughness=0.2)
st.sweep("counter", 160, 120, 60, 20, counter)
st.hdri(sc, CC0 / "kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr", 0.55, 40)
st.sun((-14, 9, 20), (0, 0, 0), 5.2, 5000, 0.7)
cam = st.camera((-6, -24, 19), (-.3, -1.2, .8), 62, 0.07, (0, -.6, 2.4), "main")
st.move_camera(cam, {1: ((-.8, -12.2, 10.6), (.45, .55, 1.7)), 24: ((-1.0, -13.6, 11.4), (.45, .60, 1.7)), 112: ((-4.4, -25.0, 18.2), (.35, -.75, .6)), END: ((-4.8, -25.0, 17.4), (.1, -1.25, .6))},
               {1: (.4, -.3, 2.6), 20: (.4, -.3, 2.6), 112: (0, -1.5, 2.6), END: (-1.6, -4.0, 1.6)})
print("events", {"pops_s": [round((a + 3) / FPS, 3) for a in sorted(arrivals)], "hops_s": [round((112 + 6 * i - 1) / FPS, 3) for i in range(1, 5)], "own_umbrella_s": round((ARRIVE + 21) / FPS, 3)})

if mode == "draft":
    st.quality(sc, "EEVEE", 12, 34, exposure=.1, look="AgX - Punchy")
    st.render(sc, out, [int(x) for x in rest[0].split(",")] if rest else None)
else:
    st.quality(sc, "CYCLES", 40 if mode == "look" else 72 if mode == "final" else 400, 45 if mode == "look" else 100, exposure=0.0, look="AgX - Punchy")
    st.render(sc, out, [int(x) for x in rest[0].split(",")] if rest else None)
