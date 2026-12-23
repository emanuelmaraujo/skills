"""LUA EMPRESTADA: an ink cat (Grease Pencil, on twos) crosses painted houses, swings on the moon and breaks its string. 11.5 s, 16:9.

  python docs/examples/creative-studio-v6.1/ladeira/prep.py build/v61/3d/ladeira
  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6.1/ladeira/scene.py -- draft|look|final OUT [frames]
Gouache sheets are AI-generated (see imagens.json); depth, light, shutters, string and the drawn cat are the scene's.
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
import studio as st
from mathutils import Vector

mode, out, *rest = sys.argv[sys.argv.index("--") + 1:]
CUT = Path("build/v61/3d/ladeira/cut").resolve()
INFO = json.loads((CUT / "info.json").read_text())
sc = st.reset(24, 11.5, (1920, 1080))
END = sc.frame_end
rng = random.Random(2)
PX = 1 / 190


def paint(name, file, glow=0.0, rough=.92):
    """a painted sheet: takes light like paper, keeps its own alpha"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(file), check_existing=True)
    t.extension = "EXTEND"
    nt.links.new(t.outputs[0], b.inputs["Base Color"]), nt.links.new(t.outputs[1], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, .15
    if glow:
        nt.links.new(t.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    return m


def strength(m, frames, ease="SINE"):
    s = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    for f, v in frames.items():
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)


def sheet(name, w, h, mat, loc, uv=(0, 0, 1, 1)):
    """an upright plane; loc = its lower left corner"""
    ob = st._object(name, [(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], [(0, 1, 2, 3)], mat, False, loc)
    u = ob.data.uv_layers.new()
    for l, c in zip(u.data, ((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3]))):
        l.uv = c
    return ob


# ---- houses: painted card, five sheets thick, on a street that climbs
edge = st.material("card edge", (.50, .44, .34), .95)
PLACE = {"casa1": (0.0, 0.0), "casa2": (4.62, .45), "casa3": (9.15, 3.05), "casa4": (18.55, .85)}
OPEN = {"casa1": (206, 219, 262), "casa3": (212, 236), "casa4": (201, 228, 262)}
ROOF = {}
warm = st.material("lit room", (1, .7, .35), .8, Emission_Color=(1.0, .42, .08), Emission_Strength=0)
strength(warm, {1: 0, 196: 0, 200: 1.5})
for name, (x0, z0) in PLACE.items():
    (w, h), front = INFO[name]["size"], paint(name, CUT / f"{name}.png")
    for k in range(5):
        sheet(name, w * PX, h * PX, front, (x0, .035 * k, z0))
    a, b = INFO[name]["ridge_x"]
    ROOF[name] = (x0 + a * PX + .15, x0 + b * PX - .15, z0 + (h - INFO[name]["ridge"]) * PX - .03)
    for k, (sx0, sx1, sy0, sy1) in enumerate(INFO[name]["shutters"]):
        ww, hh, zz = (sx1 - sx0) / 2 * PX, (sy1 - sy0) * PX, z0 + (h - sy1) * PX
        sheet("room", ww * 2 + .3, hh + .3, warm, (x0 + sx0 * PX - .15, .75, zz - .15))
        li = st.area("room light", (x0 + (sx0 + sx1) / 2 * PX, .6, zz + hh / 2), (x0 + (sx0 + sx1) / 2 * PX, -3, zz + hh / 2 - 1.2), (ww * 1.6, hh * .8), 1, 2500)
        f = OPEN[name][k]
        st.key(li.data, "energy", {1: 0, f: 0, f + 4: 34}, "LINEAR")
        for s in (0, 1):
            hinge = bpy.data.objects.new("hinge", None)
            sc.collection.objects.link(hinge)
            hinge.location = (x0 + (sx1 if s else sx0) * PX, -.02, zz)
            leaf = paint("leaf", CUT / f"{name}_s{k}{s}.png")
            for d in (0, .03):
                sheet("leaf", ww, hh, leaf, (-ww if s else 0, d, 0)).parent = hinge
            sg = 1 if s else -1
            st.key(hinge, "rotation_euler", {1: (0, 0, 0), f + 2 * s: (0, 0, 0), f + 7 + 2 * s: (0, 0, sg * 2.45), f + 11 + 2 * s: (0, 0, sg * 2.15), f + 15 + 2 * s: (0, 0, sg * 2.28)}, "SINE", "EASE_OUT")
# two neighbours come to the window to see who turned the moon off
who = st.material("neighbour", (.02, .012, .02), .9)
for name, k, f, side in (("casa4", 1, 236, .1), ("casa3", 1, 247, -.1), ("casa4", 0, 214, -.05)):
    x0, z0 = PLACE[name]
    sx0, sx1, sy0, sy1 = INFO[name]["shutters"][k]
    cx, zz = x0 + (sx0 + sx1) / 2 * PX + side, z0 + (INFO[name]["size"][1] - sy1) * PX
    bust = [(.30 * math.cos(a) * (1 if math.sin(a) < .75 else .9), .34 * math.sin(a) - .05) for a in [math.pi * i / 16 for i in range(17)]]
    hd = [(.155 * math.cos(a), .46 + .185 * math.sin(a)) for a in [2 * math.pi * i / 24 for i in range(24)]]
    for o in (st.plate("bust", [bust], .02, 0, who), st.plate("face", [hd], .02, 0, who)):
        st.key(o, "location", {1: (cx, .3, zz - 1.2), f: (cx, .3, zz - 1.0), f + 9: (cx, .3, zz + .06), f + 13: (cx, .3, zz)}, "SINE", "EASE_OUT")
# the blue house has glass: each pane field lights by itself
w, h = INFO["casa2"]["size"]
for i, (cx, cy, f) in enumerate(((.17, .30, 224), (.50, .30, 209), (.83, .30, 243), (.17, .56, 250), (.50, .56, 232), (.83, .56, 215))):
    m = paint(f"pane{i}", CUT / "casa2_vidro.png", .01)
    strength(m, {1: 0, f: 0, f + 2: 2.6, f + 4: 1.0, f + 6: 2.2})
    al = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"]
    m.node_tree.links.remove(al.links[0])
    mul = m.node_tree.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    m.node_tree.links.new(next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE").outputs[1], mul.inputs[0])
    m.node_tree.links.new(mul.outputs[0], al)
    for fr, v in ((1, 0), (f, 0), (f + 2, 1)):
        mul.inputs[1].default_value = v
        mul.inputs[1].keyframe_insert("default_value", frame=fr)
    a, b_, c, d = cx - .165, cx + .165, 1 - cy - .13, 1 - cy + .13
    sheet("pane", (b_ - a) * w * PX, (d - c) * h * PX, m, (4.62 + a * w * PX, -.012, .45 + c * h * PX), (a, c, b_, d))
st.box("wall below", (7.4, .3, 3.2), st.pbr("wall", CUT.parents[1] / "cc0/peeling_painted_wall", 3.4, .5, (.95, .60, .50)), .02, (12.4, .25, 1.5))

# ---- behind: town on the hill, sky, all of it paint
hill = paint("hill", CUT / "morro.png", .16)
sheet("hill", 44, 44 * INFO["morro"]["size"][1] / INFO["morro"]["size"][0], hill, (-9, 13, .6))
sky = paint("sky", CUT.parent / "art/ceu.png", .42)
sheet("sky", 84, 56, sky, (-32, 30, -11))
for m, a, b_ in ((hill, .16, .05), (sky, .42, .16)):
    strength(m, {1: a, 184: a, 196: b_, 276: b_ * 1.25})

# ---- the moon: a painted disc on a string, and the only strong light in the street
MX, MZ, MR, TOP = 17.05, 9.75, 1.12, 17.5
LEN = TOP - MZ
JUMP, GRAB, LET, SNAP = 119, 131, 159, 183
moon_m = paint("moon", CUT / "lua.png", .62)
strength(moon_m, {1: .62, SNAP: .62, 194: .5})
moon = bpy.data.objects.new("moon", None)
sc.collection.objects.link(moon)
for d in (0, .03, .06):
    o = sheet("disc", 2 * MR, 2 * MR, moon_m, (-MR, d, -MR))
    o.parent, o.visible_shadow = moon, False
light = bpy.data.lights.new("moonlight", "POINT")
light.color, light.shadow_soft_size = st.kelvin(4300), .55
lo = bpy.data.objects.new("moonlight", light)
sc.collection.objects.link(lo)
lo.parent, lo.location = moon, (0, -1.0, 0)
for f, e in ((1, 950), (SNAP, 950), (190, 420), (196, 0)):
    light.energy = e
    light.keyframe_insert("energy", frame=f)


GRIP = .74   # where the claws go in: this far round the rim from the bottom, on the cat's side


def moon_at(f):
    """-> centre, angle of the disc, top of the disc. The cat's arrival starts the swing, its weight stretches the string and turns the disc."""
    if f > SNAP:
        (p0, a0, _), t = moon_at(SNAP), f - SNAP
        v = p0 - moon_at(SNAP - 1)[0]
        c = Vector((p0.x + v.x * t, -1.6, p0.z + v.z * t - .5 * .036 * t * t))
        return c, a0 + .05 * t, c
    a, k, j, load, tilt = .012 * math.sin(f * .07), f - GRAB, f - LET, 0, 0
    if 0 <= k and j < 0:
        a = .004 + .316 * math.sin(k / (LET - GRAB) * math.pi / 2)
        load, tilt = .24 * (1 - math.cos(.5 * k) * math.exp(-k / 6)), .40 * (1 - math.cos(.36 * k) * math.exp(-k / 7))
    elif j >= 0:
        a, gone = .32 * math.cos(j * .115) * math.exp(-j / 60), (1 - j / (SNAP - LET)) ** 2
        load, tilt = .24 * math.cos(.6 * j) * math.exp(-j / 6) * gone, .40 * math.cos(.36 * j) * math.exp(-j / 8) * gone
    rod = LEN - MR + load
    rim = Vector((MX + math.sin(a) * rod, -1.6, TOP - math.cos(a) * rod))
    return rim + MR * Vector((math.sin(a + tilt), 0, -math.cos(a + tilt))), a + tilt, rim


def grip(f):
    """the one point of the painted disc that the claws hold"""
    c, a, _ = moon_at(f)
    return c.x + .86 * MR * math.sin(a - GRIP), c.z - .86 * MR * math.cos(a - GRIP)


for f in range(1, END + 1):
    p, a, _ = moon_at(f)
    moon.location, moon.rotation_euler = p, (0, -a, 0)
    moon.keyframe_insert("location", frame=f)
    moon.keyframe_insert("rotation_euler", frame=f)

# ---- ink: Grease Pencil, redrawn every two frames
gp = bpy.data.grease_pencils.new("ink")
gob = bpy.data.objects.new("ink", gp)
sc.collection.objects.link(gob)
INK, RIMC, EYE, CHALK = range(4)
for n, c in (("ink", (.006, .006, .012, 1)), ("rim", (.90, .82, .62, 1)), ("eye", (1.0, .72, .06, 1)), ("chalk", (.92, .88, .76, 1))):
    m = bpy.data.materials.new(n)
    bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color = c
    gp.materials.append(m)
layer = gp.layers.new("drawing")
layer.use_lights = False


def cel(frame, strokes):
    """strokes: [(material, [(x, y, z, radius), ...])]"""
    d = layer.frames.new(frame).drawing
    if not strokes:
        return
    d.add_strokes([len(p) for _, p in strokes])
    for s, (mat, pts) in zip(d.strokes, strokes):
        s.material_index = mat
        for q, (x, y, z, r) in zip(s.points, pts):
            q.position, q.radius, q.opacity = (x, y, z), r, 1


def smooth(pts, n=9):
    """a brush line through the points, thickness included"""
    o = []
    P = [pts[0], *pts, pts[-1]]
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            t = i / n
            o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(3)))
    return o + [tuple(pts[-1])]


def lerp(a, b, t): return a + (b - a) * t


def lerp2(a, b, t): return lerp(a[0], b[0], t), lerp(a[1], b[1], t)


def leg(top, foot, bend, r):
    m = ((top[0] + foot[0]) / 2 + bend, (top[1] + foot[1]) / 2)
    return [(*top, r), (*m, r * .78), (foot[0], foot[1] + .035, r * .55), (foot[0] + .05, foot[1] + .03, r * .5)]


def cat(ph=0, stride=1.0, crouch=0.0, stretch=0.0, tail=0.0, look=0.0, reach=0.0):
    """side view, one unit long, origin on the ground under the belly"""
    dy = -.15 * crouch
    H, S = (-.36 - .10 * stretch, .40 + dy + .05 * math.sin(2 * ph)), (.30 + .10 * stretch, .42 + dy * 1.25 - .04 * math.sin(2 * ph))
    head = (S[0] + .26, S[1] + .22 + look * .06 - .05 * crouch)
    L = [smooth([(H[0] - .05, H[1], .11), (H[0] + .08, H[1] + .015, .145), (0, .41 + dy + .05 * crouch - .03 * stretch, .115), (S[0] - .04, S[1], .135), (S[0] + .06, S[1] + .02, .11)]),
         smooth([(S[0], S[1] + .03, .11), (S[0] + .14, S[1] + .13, .085), (*head, .10)]),
         [(head[0] - .02, head[1], .135), (head[0] + .03, head[1], .135)], [(head[0] + .05, head[1] - .04, .085), (head[0] + .14, head[1] - .045, .055)],
         [(head[0] - .07, head[1] + .07, .065), (head[0] - .085, head[1] + .22, .004)], [(head[0] + .05, head[1] + .08, .06), (head[0] + .06, head[1] + .23, .004)]]
    for i, (T, base, off) in enumerate(((H, H[0] + .02, 0), (H, H[0] + .06, math.pi), (S, S[0] + .01, math.pi * .55), (S, S[0] + .05, math.pi * 1.55))):
        a = ph + off
        front = i > 1
        fx = base + .23 * stride * math.cos(a) + stretch * (.30 if front else -.34)
        foot = (fx, max(0, .15 * stride * math.sin(a)) + stretch * (.16 if front else .10))
        if front and reach:                        # both forepaws go for the same spot, past the nose
            foot = tuple(lerp(u, v, reach) for u, v in zip(foot, (REACH[0] - .05 + .09 * (i % 2), REACH[1] - .03)))
        L.append(leg((T[0], T[1] - .02), foot, (.05 if front else -.075) * (1 + crouch), .072 if front else .085))
    w = lambda k: .07 * math.sin(tail + k)
    L.append(smooth([(H[0] - .08, H[1] + .03, .045), (H[0] - .26, H[1] + .05 + w(0), .036), (H[0] - .42, H[1] + .20 + w(1), .034), (H[0] - .44, H[1] + .42 + w(2), .034), (H[0] - .34 + w(2.5), H[1] + .56, .030)]))
    E_ = [[(head[0] + .065, head[1] + .025, .024), (head[0] + .075, head[1] + .03, .024)]]
    return L, E_


REACH = (.98, .66)       # forepaws at full reach, in the cat's own units


def swing(k):
    """angle of the body under the paws, from straight down: arrives trailing, passes under, comes back, gathers"""
    keys = ((-9, -1.12), (0, -1.12), (8, .46), (17, -.50), (23, -.30), (28, -.80))
    for (k0, a0), (k1, a1) in zip(keys, keys[1:]):
        if k <= k1:
            return lerp(a0, a1, (1 - math.cos(math.pi * max(0, (k - k0) / (k1 - k0)))) / 2)
    return keys[-1][1]


def hanging(k, tail):
    """origin at the claws. Arms, chest, hips, feet and tail each follow a little later than the one above"""
    g = max(0, (k - 20) / 8)                       # pulls itself up before letting go
    down = lambda p, a, l: (p[0] + l * math.sin(a), p[1] - l * math.cos(a))
    a0, a1, a2, a3 = (swing(k - d) for d in (0, 1.2, 2.5, 4))
    bounce = .06 * math.exp(-k / 6) * math.cos(.5 * k)
    sh = down((0, 0), a0, .46 - .10 * g - bounce)
    mid = down(sh, a1, .34 - .05 * g)
    hip = down(mid, a2, .32 - .05 * g)
    side = lambda p, a, d: (p[0] + d * math.cos(a), p[1] + d * math.sin(a))
    u = min(1, max(0, (a0 + 1.12) / .75))          # stretched out, the nose is over the arms; hanging, it drops to the front
    head = side(down(sh, a0, -.17), a0, lerp(-.15, .19, u * u * (3 - 2 * u)))
    L = [smooth([(*down(sh, a0, -.05), .10), (*sh, .13), (*mid, .115), (*hip, .14), (*down(hip, a2, .06), .11)]),
         smooth([(*sh, .11), (*side(sh, a0, .10), .09), (*head, .10)]),
         [(head[0] - .02, head[1], .135), (head[0] + .03, head[1], .135)], [(head[0] + .05, head[1] + .02, .085), (head[0] + .13, head[1] + .05, .055)],
         [(head[0] - .08, head[1] + .06, .065), (head[0] - .13, head[1] + .20, .004)], [(head[0] + .02, head[1] + .10, .06), (head[0] + .0, head[1] + .25, .004)]]
    for d in (-.075, .075):                        # two arms, two paws on the painted disc
        paw = (d, 0)
        elbow = side(lerp2(sh, paw, .5), a0, d * 1.3)
        L.append(smooth([(*side(sh, a0, d * .7), .075), (*elbow, .056), (*paw, .050)], 6))
        L.append([(paw[0] - .012, paw[1] + .015, .060), (paw[0] + .022, paw[1] + .03, .052)])
    for d, late in ((-.06, 0), (.07, 1.5)):
        b = swing(k - 4 - late)
        knee = side(down(hip, b + .5 * g, .20), b, .07 + d + .10 * g)
        L.append(smooth([(*side(hip, a2, d), .10), (*knee, .068), (*down(knee, b - .35, .20 - .06 * g), .046), (*side(down(knee, b - .35, .22 - .06 * g), b, .06), .040)], 6))
    t = [side(down(hip, a2, .04), a2, -.07)]
    for i in range(4):
        t.append(down(t[-1], swing(k - 5 - 1.6 * i) - .25 - .30 * i + .10 * math.sin(tail + i), .17))
    L.append(smooth([(*q_, r) for q_, r in zip(t, (.045, .037, .034, .034, .030))]))
    return L, [[(head[0] + .055, head[1] + .045, .024), (head[0] + .064, head[1] + .052, .024)]]


def sitting(blink=False, breath=0.0, tail=0.0, tilt=0.0):
    b = .012 * breath
    hx, hy = .02 + tilt * .10, .86 + b
    L = [smooth([(-.02, .13, .19), (0, .34, .17 + b), (.01, .58, .115 + b), (hx * .6, .74, .09)]), [(-.10, .05, .055), (.14, .05, .055)], [(hx - .03, hy, .15), (hx + .03, hy, .15)],
         [(hx - .115, hy + .06, .065), (hx - .15, hy + .235, .004)], [(hx + .115, hy + .06, .065), (hx + .15, hy + .235, .004)],
         smooth([(-.14, .08, .045), (-.34, .05, .040), (-.50, .10 + .04 * math.sin(tail), .036), (-.60, .24 + .07 * math.sin(tail), .034), (-.56, .36 + .08 * math.sin(tail + .6), .028)])]
    y = hy + .01
    if blink:
        return L, [[(hx - .095, y, .009), (hx - .035, y - .008, .009)], [(hx + .035, y - .008, .009), (hx + .095, y, .009)]]
    return L, [[(hx - .070, y - .006, .029), (hx - .062, y + .006, .029)], [(hx + .062, y + .006, .029), (hx + .070, y - .006, .029)]]


r1, r2, r3, r4 = (ROOF[n] for n in ("casa1", "casa2", "casa3", "casa4"))
CHIM = (9.15 + 1012 * PX, r3[2] + 93 * PX + .02)
S = 1.12


def arc(a, b, t, up): return lerp(a[0], b[0], t), lerp(a[1], b[1], t) + up * 4 * t * (1 - t)


def held(at, turn):
    """where the cat's origin must be for its outstretched paws to be at that point"""
    px, pz = REACH[0] * S, (REACH[1] - .4) * S
    return at[0] - px * math.cos(turn) + pz * math.sin(turn), at[1] - .4 * S - px * math.sin(turn) - pz * math.cos(turn)


def performance(f):
    """-> (x, y, z, turn, drawing)"""
    if f < 25:
        t = (f - 1) / 24
        return lerp(1.0, r1[1], t), -.12, r1[2], 0, cat(f * .62, tail=f * .25)
    if f < 34:
        t = (f - 25) / 9
        x, z = arc((r1[1], r1[2]), (r2[0] + .1, r2[2]), t, .75)
        return x, -.12, z, .5 * (1 - 2 * t), cat(0, 0, stretch=1 - .4 * t, tail=2)
    if f < 62:
        t = (f - 34) / 28
        return lerp(r2[0] + .1, r2[1], t), -.12, r2[2], 0, cat(f * .62, crouch=.8 * max(0, 1 - t * 6), tail=f * .25, look=t)
    if f < 73:
        t = (f - 62) / 11
        x, z = arc((r2[1], r2[2]), (r3[0] + .3, r3[2]), t, .55)
        return x, -.12, z, .45 - 1.1 * t, cat(0, 0, stretch=1 - .3 * t, tail=2)
    if f < 98:
        t = (f - 73) / 25
        return lerp(r3[0] + .3, CHIM[0] - .95, t), -.12, r3[2], 0, cat(f * .62, crouch=.9 * max(0, 1 - t * 6), tail=f * .25, look=1.5 * t)
    if f < 105:
        t = (f - 98) / 7
        x, z = arc((CHIM[0] - .95, r3[2]), (CHIM[0], CHIM[1]), t, .45)
        return x, -.12, z, .6 * (1 - 1.6 * t), cat(0, 0, stretch=.8 - .6 * t, tail=2)
    if f < JUMP:                                   # measures the distance: sinks, sways, then opens like a spring with the hind feet still down
        t = (f - 105) / (JUMP - 105)
        if f >= JUMP - 2:
            return CHIM[0] + .24, -.12, CHIM[1] + .15, .62, cat(0, 0, stretch=.75, tail=2.4, reach=.45, look=2)
        return CHIM[0] - .13 * min(1, t * 1.6) + .025 * math.sin(f * 1.7) * (t > .4), -.12, CHIM[1], .13 * t, cat(1.2, .12, crouch=1.5 * min(1, t * 1.7), tail=f * .8, look=3)
    if f < GRAB:                                   # slows as it climbs: the paws arrive at the top of the arc
        t = (f - JUMP + 1) / (GRAB - JUMP + 1)
        turn = lerp(.80, .42, t)
        gx, gz = held(grip(GRAB), turn)
        return lerp(CHIM[0] + .24, gx, t), lerp(-.12, -1.66, min(1, t * 1.4)), lerp(CHIM[1] + .24, gz, t * (2 - t)), turn, cat(0, 0, stretch=1.1 - .3 * t, tail=2 + t, reach=min(1, .45 + t), look=1)
    if f < LET:                                    # the claws never leave that point
        gx, gz = grip(f)
        return gx, -1.66, gz, 0, hanging(f - GRAB, f * .3)
    if f < 171:
        t = (f - LET) / 12
        turn = lerp(.80, -.42, t * t * (3 - 2 * t))
        x, z = arc(held(grip(LET), .80), (r4[0] + .75, r4[2] + .10), t, .60)
        return x, lerp(-1.66, -.12, t), z, turn, cat(0, 0, stretch=1.05 - .55 * t, tail=2 - t, reach=max(0, 1 - t * 3.5), look=-t)
    if f < 183:                                    # front feet take it, the back sinks, comes up past level, settles
        t = f - 171
        sink = 1.15 * math.exp(-t / 4.5) * math.cos(t * .42)
        return r4[0] + .75 + .60 * (1 - math.exp(-t / 5)) / .91, -.12, r4[2], -.06 * math.exp(-t / 1.6), cat(f * .5, stride=.55 * min(1, t / 5) * (1 - t / 12), crouch=sink, tail=f * .3, look=-sink)
    blink = f in (203, 205, 241, 243, 259, 261)
    return r4[0] + 1.45, -.12, r4[2], 0, sitting(blink, math.sin(f * .16), f * .13, -.9 if f < 195 else -.9 + .9 * min(1, (f - 195) / 8) if f < 226 else -.55 if f < 250 else 0)


for f in sorted({*range(1, END + 1, 2), *range(GRAB, SNAP + 1)}):   # on ones while the moon carries it, or the paws would slip
    x, y, z, turn, (body, eyes) = performance(f)
    c, s = math.cos(turn), math.sin(turn)
    q = random.Random((f - 1) // 2)

    def world(pts, dy, grow=0.0, wob=.0055):
        o = []
        for px, pz, r in pts:
            px, pz = px + q.uniform(-wob, wob), pz + q.uniform(-wob, wob)
            cx, cz = px * S, (pz - .4) * S
            o.append((x + cx * c - cz * s, y + dy, z + .4 * S + cx * s + cz * c, max(.002, r * S * (1 + q.uniform(-.03, .03)) + (grow if r > .006 else grow * .55))))
        return o
    strokes = [(RIMC, world(p, .012, .026)) for p in body] + [(INK, world(p, 0)) for p in body] + [(EYE, world(p, -.02, 0, .002)) for p in eyes]
    m, a, rim = moon_at(f)                         # the string is drawn too, and curls up when it goes
    if f <= SNAP:
        top = Vector((MX, -1.6, TOP))
        strokes.append((CHALK, [(*(rim.lerp(top, i / 14) + Vector((q.uniform(-.012, .012), 0, 0))), .011) for i in range(15)]))
        strokes.append((CHALK, [(rim.x + .07 * math.cos(i * .8), -1.62, rim.z + .06 * math.sin(i * .8), .010) for i in range(9)]))
    elif f < SNAP + 26:
        t = f - SNAP
        strokes.append((CHALK, [(MX + .30 * math.sin(i * .5 + t * .4) * (1 - i / 22) * min(1, t / 5), -1.6, 10.4 + t * .32 + i * .30, .011) for i in range(22)]))
        if t < 9:
            p0 = moon_at(SNAP)[0]
            for k in range(7):
                an = k * .9
                strokes.append((CHALK, [(p0.x + math.cos(an) * (.15 + .07 * t * j), -1.65, p0.z + MR + math.sin(an) * (.15 + .07 * t * j), .014) for j in (.6, 1, 1.3)]))
    for f0, px_, pz_ in ((35, r2[0] + .1, r2[2]), (73, r3[0] + .3, r3[2]), (171, r4[0] + .75, r4[2])):   # dust where it lands
        if 0 <= f - f0 < 7:
            t = f - f0
            for sg in (-1, 1):
                strokes.append((CHALK, [(px_ + sg * (.42 + .07 * t + .10 * j), -.2, pz_ + .05 + .07 * j * (1 + t * .2) - .02 * j * j, .013 * (1 - t / 9)) for j in range(4)]))
    cel(f, strokes)

# ---- night, and the camera that goes with the cat
st.world(sc, (.10, .19, .42), .55)
moonsky = st.area("sky fill", (4, -16, 20), (10, 0, 6), (14, 8), 1, 11000)
for f, e in ((1, 1500), (SNAP, 1500), (196, 600), (END, 1100)):
    moonsky.data.energy = e
    moonsky.data.keyframe_insert("energy", frame=f)
cam = st.camera((3, -11, 8), (3, 0, 7.7), 45, 2.0, (3, 0, 7.7), "track")
path = {}
for f, cx, cz, dist in ((1, 2.6, 7.75, 9.6), (30, 5.2, 7.9, 10.4), (68, 9.6, 7.45, 11.8), (104, 14.3, 8.2, 12.2), (131, 16.2, 8.9, 13.2), (159, 18.4, 8.9, 13.8), (190, 18.2, 8.3, 14.6), (250, 14.6, 7.1, 21.0), (END, 14.2, 7.0, 21.6)):
    path[f] = ((cx - .6, -dist, cz + .15), (cx, 0, cz))
st.move_camera(cam, path)
for fc in st.curves(cam):          # one continuous walk, not eight little eases
    for k in fc.keyframe_points:
        k.interpolation, k.handle_left_type, k.handle_right_type = "BEZIER", "AUTO_CLAMPED", "AUTO_CLAMPED"
cam.data.dof.aperture_fstop = 1.2
print("events", {"hops_s": [round(v / 24, 2) for v in (25, 34, 62, 73, 98, 105)], "jump": round(JUMP / 24, 2), "grab": round(GRAB / 24, 2), "let_go": round(LET / 24, 2), "land": round(171 / 24, 2), "snap": round(SNAP / 24, 2),
                 "shutters_s": sorted(round(v / 24, 2) for t in OPEN.values() for v in t), "panes_s": [round(v / 24, 2) for v in (209, 215, 224, 232, 243, 250)]})
sc.render.film_transparent = False
if mode in ("draft", "final"):
    st.quality(sc, "EEVEE", 16 if mode == "draft" else 96, 34 if mode == "draft" else 100, look="AgX - Punchy", exposure=.45)
else:
    st.quality(sc, "CYCLES", 64, 50 if mode == "look" else 100, look="AgX - Punchy", exposure=.25)
sc.render.use_motion_blur = False
for m in bpy.data.materials:
    if hasattr(m, "surface_render_method") and m.name in ("moon", "leaf") or m.name.startswith("casa"):
        m.surface_render_method = "DITHERED"
st.render(sc, out, [int(x) for x in rest[0].split(",")] if rest else None)
