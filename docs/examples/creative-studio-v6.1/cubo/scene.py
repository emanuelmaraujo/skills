"""ALEA: a clay pigeon swallows a die. Stop-motion on twos, 24 fps, 16:9.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6.1/cubo/scene.py -- draft|look|final OUT [frames]
The skin is rebuilt for every pose from body, neck, head and lump, then fused by a voxel remesh, which is what a thumb does to clay.
"""
import math
import random
import sys

import bpy
import studio as st
from mathutils import Matrix, Vector, noise

mode, out, *rest = sys.argv[sys.argv.index("--") + 1:]
POSES = 100
sc = st.reset(24, POSES * 2 / 24, (1920, 1080))
want = [int(x) for x in rest[0].split(",")] if rest else None
need = None if want is None else {(f - 1) // 2 for f in want}


def track(keys):
    """{pose: value}; eased between poses. A tuple (value, 'hold') jumps."""
    ks = sorted(keys)

    def at(p):
        if p <= ks[0]:
            return keys[ks[0]]
        for a, b in zip(ks, ks[1:]):
            if p <= b:
                t = (p - a) / (b - a)
                t = t * t * (3 - 2 * t)
                va, vb = keys[a], keys[b]
                return tuple(x + (y - x) * t for x, y in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * t
        return keys[ks[-1]]
    return at


# ---- the performance, in poses of 1/12 s
LEG = .62
body_x = track({0: -3.5, 5: -2.75, 10: -2.0, 15: -1.3, 18: -1.2})
bob = track({0: 0, 2: .07, 5: 0, 7: .07, 10: 0, 12: .07, 15: 0, 26: 0, 28: .08, 30: -.16, 34: .06, 38: 0, 56: 0, 58: -.12, 60: .22, 63: -.05, 65: 0, 82: 0, 84: .05})
pitch = track({0: 0, 25: 0, 28: .16, 30: -.52, 32: -.50, 36: .18, 39: .05, 56: 0, 58: .10, 60: -.05, 63: 0, 80: 0, 83: .10, 86: .05})
# head, relative to the body: pigeons hold the head still in space and throw it forward on each step
head = track({0: (1.02, 1.16), 2: (.72, 1.18), 3: (1.18, 1.10), 5: (1.00, 1.14), 7: (.70, 1.18), 8: (1.18, 1.10), 10: (1.00, 1.14), 12: (.70, 1.18), 13: (1.18, 1.10), 15: (.98, 1.18),
              18: (1.10, 1.12), 22: (1.16, 1.02), 25: (1.08, 1.08), 28: (.66, 1.34), 30: (1.50, .02), 32: (1.50, .04), 36: (.86, 1.50), 39: (.92, 1.46), 45: (.92, 1.40), 50: (.95, 1.36),
              56: (.98, 1.20), 58: (.92, 1.10), 60: (.86, 1.95), 63: (.92, 1.62), 66: (.92, 1.68), 72: (1.06, 1.62), 80: (1.0, 1.66), 86: (.80, 1.74)})
nod = track({0: 0, 18: 0, 22: -.35, 25: -.2, 28: .35, 30: -.75, 32: -.7, 36: .85, 40: .80, 45: .35, 50: .1, 56: 0, 60: .25, 64: 0, 68: 0, 70: -1.0, 76: -1.05, 79: 0, 86: .2, 91: .5, 99: .35})
cock = track({0: 0, 18: 0, 20: .42, 24: .42, 26: 0, 64: 0, 66: 0, 99: 0})
turn = track({0: 0, 48: 0, 51: .85, 56: .85, 58: 0, 64: 0, 66: 1.0, 69: 1.0, 70: .5, 76: .5, 78: 1.0, 82: 1.0, 85: .3, 93: 1.05})   # looks at us
lump = track({38: 0.0, 40: .12, 53: 1.0})
square = track({0: 0, 57: 0, 59: .35, 60: 1.12, 62: .92, 64: 1.0})
lid = track({0: .18, 21: .18, 22: 1, 23: 1, 24: .15, 28: 0, 30: .7, 33: .5, 36: .8, 40: .9, 46: .3, 52: .25, 53: 1, 54: 1, 55: .2, 58: .5, 60: -.1, 67: -.1, 68: 1, 69: 0, 76: .1, 79: .1, 80: 1, 81: .2, 92: .2, 93: .2, 95: 1, 96: .35})
wing = track({0: 0, 58: 0, 60: .9, 62: .2, 64: 0, 84: 0, 86: 1.1, 88: .5, 90: 1.0, 92: .3, 94: 0})
fall = track({82: 0, 84: .10, 86: .32, 88: .95, 89: 1.0, 90: .93, 92: 1.0})

# ---- materials
slate = st.clay("slate", (0.24, 0.27, 0.36), prints=.5, print_size=.30)
dark = st.clay("dark", (0.050, 0.055, 0.080), prints=.4, print_size=.26)
pale = st.clay("pale", (0.62, 0.62, 0.64), prints=.4, print_size=.2)
green = st.clay("green", (0.02, 0.27, 0.18), prints=.3, print_size=.2)
violet = st.clay("violet", (0.30, 0.06, 0.30), prints=.3, print_size=.2)
coral = st.clay("coral", (0.72, 0.16, 0.13), prints=.3, print_size=.2)
eye_c = st.clay("eye", (0.90, 0.33, 0.02), .35, prints=.1, print_size=.2)
black = st.material("pupil", (.006, .006, .008), .12, Coat_Weight=1.0)
bone = st.clay("bone", (0.82, 0.76, 0.64), prints=.4, print_size=.25)
yellow = st.clay("yellow", (0.88, 0.56, 0.05), prints=.45, print_size=.24)

rnd = random.Random(3)


def ball(name, mat, r=1, seg=24):
    return st.lathe(name, [(r * math.sin(math.pi * i / 16), -r * math.cos(math.pi * i / 16)) for i in range(17)], mat, seg)


def blob(verts, faces, center, radii, e=2.0, rot=None, nu=28, nv=18):
    """a superellipsoid: e = 2 is an egg, e = 9 is a die"""
    base = len(verts)
    for v in range(nv + 1):
        th = math.pi * v / nv
        for u in range(nu):
            ph = 2 * math.pi * u / nu
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            k = (abs(d.x) ** e + abs(d.y) ** e + abs(d.z) ** e) ** (-1 / e)
            p = Vector((d.x * k * radii[0], d.y * k * radii[1], d.z * k * radii[2]))
            verts.append((rot @ p if rot else p) + Vector(center))
    for v in range(nv):
        for u in range(nu):
            faces.append((base + v * nu + u, base + (v + 1) * nu + u, base + (v + 1) * nu + (u + 1) % nu, base + v * nu + (u + 1) % nu))


def bezier(a, b, c, t):
    return a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t ** 2


PIPS = [(0, 0), (.42, .42), (-.42, -.42), (.42, -.42), (-.42, .42)]


def skin(p):
    q = max(0, square(p))
    e = 2 + 6.5 * min(1, q) ** 1.6
    a, b, c = 1.12 - .20 * q, .82 + .10 * q, .80 + .12 * q
    v, f = [], []
    blob(v, f, (0, 0, 0), (a, b, c), e)
    if q < .7:
        blob(v, f, (.42, 0, .10), (.66, .70, .72))               # breast
        blob(v, f, (-.95, 0, .02), (.62, .46, .30))              # rump
    hx, hz = head(p)
    h, base = Vector((hx, 0, hz)), Vector((.48 - .06 * q, 0, .42 + .35 * q))
    mid = Vector((base.x + .34 + .1 * (hz < .6), 0, (base.z + h.z) / 2 + .12))
    lt = lump(p) if 38 <= p < 58 else None
    for i in range(13):
        t = i / 12
        r = .43 * (1 - t) + .30 * t + (.10 * (1 - t) ** 3)
        blob(v, f, bezier(base, mid, h, t), (r, r, r), nu=20, nv=12)
    if lt is not None and lt < 1:
        k = bezier(h, mid, base, max(0, lt * 1.12 - .06))
        s = .50 + .10 * math.sin(lt * math.pi)
        blob(v, f, k, (s, s, s), 7, Matrix.Rotation(.5 + lt * 1.6, 3, "Y"))
    elif lt is not None:
        blob(v, f, (.1, 0, -.05), (.95, .86, .86), 4)
    blob(v, f, h, (.44, .40, .41))
    me = bpy.data.meshes.new(f"skin{p}")
    me.from_pydata([tuple(x) for x in v], [], f)
    ob = bpy.data.objects.new(f"skin{p:03d}", me)
    sc.collection.objects.link(ob)
    r = ob.modifiers.new("fuse", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", .042, True
    s = ob.modifiers.new("thumb", "SMOOTH")
    s.factor, s.iterations = .5, 9
    dg = bpy.context.evaluated_depsgraph_get()
    m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    off = Vector((p // 2 * 3.1, 0, 0))   # the animator touches it every couple of poses
    for vx in m2.vertices:
        vx.co += Vector(vx.normal) * (.020 * noise.noise(vx.co * 2.2 + off) + .010 * noise.noise(vx.co * 5 + off))
    if q > .9:                           # the die shows through, on the side we see
        for vx in m2.vertices:
            if abs(vx.co.y) > .72:
                for px, pz in PIPS:
                    d = math.hypot(vx.co.x - px * 1.15, vx.co.z - pz * 1.15)
                    vx.co.y -= math.copysign(.115 * math.exp(-(d / .135) ** 4), vx.co.y)
    bpy.data.objects.remove(ob)
    ob = bpy.data.objects.new(f"skin{p:03d}", m2)
    m2.materials.clear()
    m2.materials.append(slate)
    m2.shade_smooth()
    sc.collection.objects.link(ob)
    return ob


root = bpy.data.objects.new("root", None)
hd = bpy.data.objects.new("head", None)
for o in (root, hd):
    sc.collection.objects.link(o)
hd.parent = root

# beak, eyes
up = st.lathe("beak", [(0, 0), (.13, .0), (.115, .12), (.075, .30), (.035, .43), (0, .46)], dark, 20)
up.rotation_euler, up.location, up.parent = (0, math.radians(100), 0), (.33, 0, .0), hd
low = st.lathe("beaklow", [(0, 0), (.105, .0), (.09, .12), (.05, .28), (0, .36)], dark, 20)
low.location, low.parent = (.33, 0, -.07), hd
cere = ball("cere", bone, .105)
cere.scale, cere.location, cere.parent = (1.15, 1.25, .8), (.42, 0, .075), hd
lids = []
for s in (-1, 1):
    e = ball("eye", eye_c, .165)
    e.location, e.scale, e.parent = (.12, s * .335, .10), (1, .62, 1), hd
    pu = ball("pupil", black, .085)
    pu.location, pu.scale, pu.parent = (.15, s * .435, .10), (1, .35, 1), hd
    g = ball("glint", bone, .022)
    g.location, g.parent = (.185, s * .468, .14), hd
    l = st.lathe("lid", [(.185 * math.cos(math.pi / 2 * i / 8), .185 * math.sin(math.pi / 2 * i / 8)) for i in range(9)], slate, 24)
    l.modifiers.new("t", "SOLIDIFY").thickness = .03
    l.location, l.scale, l.parent = (.12, s * .335, .10), (1, .74, 1), hd
    lids.append((l, s))
# the shine on the neck: two coils of green and violet pressed on
coils = []
for i, (m, t) in enumerate(((green, .30), (violet, .42), (green, .54))):
    cu = bpy.data.curves.new("coil", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .062, 5
    sp = cu.splines.new("POLY")
    sp.points.add(39)
    for k, pt in enumerate(sp.points):
        a = 2 * math.pi * k / 40
        pt.co, pt.radius = (math.cos(a), math.sin(a), 0, 1), 1 + .18 * math.sin(k * 1.7 + i)
    sp.use_cyclic_u = True
    cu.materials.append(m)
    o = bpy.data.objects.new("coil", cu)
    sc.collection.objects.link(o)
    o.parent = root
    coils.append((o, t))


# wings: a slab with two dark bars; tail: a slab
def slab(name, outline, thick, mat):
    o = st.plate(name, [outline], thick, .045, mat, rotation=(math.pi / 2, 0, 0))
    return o


teardrop = [(math.cos(a) * (.62 if math.cos(a) > 0 else 1.05), math.sin(a) * .46 * (1 - .30 * max(0, -math.cos(a)))) for a in [2 * math.pi * i / 40 for i in range(40)]]
wings = []
for s in (-1, 1):
    w = bpy.data.objects.new("wing", None)
    sc.collection.objects.link(w)
    w.parent = root
    slab("wing", teardrop, .10, pale).parent = w
    for bx in (-.18, -.46):
        bar = slab("bar", [(bx + .06, -.30), (bx + .15, .30), (bx + .02, .32), (bx - .07, -.28)], .06, dark)
        bar.location.y = s * .07
        bar.parent = w
    wings.append((w, s))
tail = slab("tail", [(-.0, -.24), (.0, .24), (-1.0, .36), (-1.08, .12), (-1.0, .0), (-1.08, -.12), (-1.0, -.36)], .10, dark)
tail.rotation_euler, tail.parent = (0, .22, 0), root

# legs
legs = []
for s in (-1, 1):
    shank = st.lathe("shank", [(0, 0), (.085, 0), (.065, .5), (.09, 1), (0, 1)], coral, 14)
    foot = bpy.data.objects.new("foot", None)
    sc.collection.objects.link(foot)
    for ang, ln in ((0, .42), (.62, .36), (-.62, .36), (math.pi, .22)):
        toe = st.lathe("toe", [(0, 0), (.07, .02), (.062, ln * .6), (.045, ln * .92), (0, ln)], coral, 12)
        toe.rotation_euler, toe.location, toe.parent = (0, math.pi / 2, ang), (0, 0, .07), foot
    shank.rotation_mode = "QUATERNION"
    legs.append((shank, foot, s))

# the die
die = st.box("die", (.62, .62, .62), yellow, .10)
for ax, sides in enumerate(([1], [5], [3])):
    for sg in (-1, 1):
        for px, pz in {1: PIPS[:1], 5: PIPS, 3: PIPS[:3]}[sides[0]]:
            d = ball("pip", black, .055, 16)
            c = [px * .43, pz * .43]
            c.insert(ax, sg * .305)
            d.location, d.parent = c, die
DIE0 = Vector((.95, -.02, .31))

# ---- pose by pose
f_of = lambda p: 1 + 2 * p
K = {}


def put(o, path, p, val):
    K.setdefault((o, path), {})[f_of(p)] = val


strides = {0: [(-3.55, 0), (-2.35, 4), (-1.05, 14)], 1: [(-2.95, 0), (-1.75, 9), (-1.05, 18)]}   # x of each foothold, pose where it lands
skins = {}
for p in range(POSES):
    q, fl = max(0, square(p)), fall(p)
    x, z = body_x(p), LEG + .80 + .12 * min(1, q) + bob(p)
    cz = z + (.96 - z) * fl if fl else z
    root_loc = Vector((x - .95 * math.sin(fl * math.pi / 2) - .10 * fl, 0, cz + .42 * math.sin(fl * math.pi) * (fl < 1)))
    ang = -pitch(p) - fl * math.pi / 2
    put(root, "location", p, root_loc)
    put(root, "rotation_euler", p, (cock(p) * .12, ang, 0))
    M = Matrix.Translation(root_loc) @ Matrix.Rotation(ang, 4, "Y")
    hx, hz = head(p)
    h = Vector((hx, 0, hz))
    put(hd, "location", p, h)
    put(hd, "rotation_euler", p, (cock(p) * 1.1, -nod(p) + fl * 1.0, -turn(p)))
    gape = .38 if 29 <= p <= 30 or 60 <= p <= 63 else .30 if 31 <= p <= 37 else .22 if 89 <= p <= 90 else 0
    put(low, "rotation_euler", p, (0, math.radians(100) + gape, 0))
    for l, s in lids:
        c = lid(p)
        put(l, "rotation_euler", p, (s * (-1.15 + 1.15 * c) * -1, 0, 0))
    base = Vector((.48 - .06 * q, 0, .42 + .35 * q))
    mid = Vector((base.x + .34 + .1 * (hz < .6), 0, (base.z + h.z) / 2 + .12))
    for o, t in coils:
        c, d = bezier(base, mid, h, t), (bezier(base, mid, h, t + .05) - bezier(base, mid, h, t - .05)).normalized()
        r = .43 * (1 - t) + .30 * t + .10 * (1 - t) ** 3 + .005
        lt = lump(p) if 38 <= p < 58 else -9
        r += .16 * math.exp(-((1 - lt - t) / .22) ** 2)
        put(o, "location", p, c)
        put(o, "scale", p, (r, r, r))
        put(o, "rotation_euler", p, d.to_track_quat("Z", "Y").to_euler())
    for w, s in wings:
        k = wing(p)
        j = min(1, q) ** 3             # on a cube they have nowhere to fold: they stick out from the top edges
        put(w, "location", p, (-.22 + .14 * j, s * (.80 + .36 * j + .25 * k * (1 - j)), .10 + .74 * j + .18 * k))
        put(w, "rotation_euler", p, (s * (-k * .9 * (1 - j) - j * (1.15 + .55 * k)), .12 * (1 - q), s * k * .3))
        put(w, "scale", p, (1 - .22 * j,) * 3)
    put(tail, "location", p, (-1.18 + .32 * q, 0, .02 + .1 * q))
    for shank, foot, s in legs:
        st_ = strides[0 if s < 0 else 1]
        hip = M @ Vector((.02, s * .30, -.62))
        fx, fz = st_[0][0], 0.0
        for (x0, p0), (x1, p1) in zip(st_, st_[1:]):
            go = p1 - 4
            if p >= p1:
                fx = x1
            elif p > go:
                t = (p - go) / (p1 - go)
                fx, fz = x0 + (x1 - x0) * t, .24 * math.sin(math.pi * t)
        ft = Vector((fx, s * .30, fz))
        tilt = (0, 0, 0)
        if fl > .15:                      # legs go with the die, and kick once
            kick = .25 * math.sin((p - 88) * 1.9 + s) * math.exp(-(max(0, p - 88)) / 5)
            ft, tilt = M @ Vector((.10 + kick, s * .30, -1.42)), (0, ang + kick, 0)
        v = (ft + Vector((0, 0, .06)) - hip) if fl <= .15 else ft - hip
        put(shank, "location", p, hip)
        put(shank, "rotation_quaternion", p, v.to_track_quat("Z", "Y"))
        put(shank, "scale", p, (1, 1, v.length))
        put(foot, "location", p, ft)
        put(foot, "rotation_euler", p, tilt)
    # the die travels in the beak, then it is inside
    if p < 31:
        dl, dr, ds = DIE0, (0, 0, .35), 1.0
    else:
        tip = M @ (h + Matrix.Rotation(-nod(p), 3, "Y") @ Vector((.62 - .5 * max(0, min(1, (p - 35) / 3)), 0, -.05)))
        dl, dr, ds = tip, (0, -nod(p) + .4, .35), 1.0 if p < 36 else .9 if p < 38 else 0.0
    put(die, "location", p, dl)
    put(die, "rotation_euler", p, dr)
    put(die, "scale", p, (ds,) * 3)
    if need is None or p in need:
        ob = skins[p] = skin(p)
        ob.parent = root
        for fr, hide in ((1, p > 0), (f_of(p), False), (f_of(p) + 2, True)):
            ob.hide_render = hide
            ob.keyframe_insert("hide_render", frame=fr)
by_object = {}
for (o, path), fr in K.items():
    st.steps(o, path, fr)
if mode != "draft":
    for o in bpy.data.objects:   # coarse curves and lathes get the same thumb
        if o.name.startswith(("shank", "toe", "beak", "wing", "tail", "bar")) and o.type == "MESH":
            o.modifiers.new("sub", "SUBSURF").render_levels = 1

# ---- pavement: Portuguese stones, black waves on white, each one a pressed lump
stone_w, stone_b = st.clay("stonew", (0.70, 0.66, 0.58), .75, prints=.25, print_size=.3), st.clay("stoneb", (0.055, 0.055, 0.065), .7, prints=.25, print_size=.3)
for j in range(-9, 26):
    for i in range(-34, 34):
        x, y = i * .47 + rnd.uniform(-.02, .02), j * .47 + rnd.uniform(-.02, .02)
        wave = math.sin((x + .3) * .62) * 1.05
        dark_ = ((y - wave) % 3.3) < 1.45
        s = .435 + rnd.uniform(-.03, .012)
        o = st.box("stone", (s, s * rnd.uniform(.95, 1.03), .3), stone_b if dark_ else stone_w, .06, (x, y, -.15 + rnd.uniform(-.018, .012)))
        o.rotation_euler = (rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), rnd.uniform(-.06, .06))
st.box("grout", (60, 60, .1), st.clay("grout", (0.30, 0.27, 0.23)), .01, (0, 0, -.16))
st.box("wall", (60, .3, 20), st.clay("wall", (0.80, 0.50, 0.44), .8, prints=.25, print_size=1.2, lumps=.7), .05, (0, 11.8, 9))

# ---- light: a lamp on a table-top set, and the bounce of the wall
st.world(sc, (.62, .70, .85), .16)
st.area("key", (-5.5, -6.5, 8.5), (0, 0, 1), (1.8, 1.8), 2300, 4500)
st.area("edge", (6, 5.5, 5), (0, 0, 1.4), (1.2, 3), 900, 6800)
st.area("wall wash", (0, 6, 9), (0, 12, 4), (8, 1), 420, 4600)
cam = st.camera((.2, -14.2, 2.9), (-.85, 0, 1.62), 60, .13, (-.8, -.75, 1.6), "main")
grip = {}
for p in range(0, POSES, 1):   # a tripod nudged by hand: tiny steps, not a glide
    t = min(1, p / 34)
    grip[f_of(p)] = Vector((.2, -14.2 + 1.3 * t * t * (3 - 2 * t), 2.9))
st.steps(cam, "location", grip)
sc.camera = cam
print("events", {"steps": [round(p / 12, 2) for p in (4, 9, 14, 18)], "peck": round(30 / 12, 2), "swallow": round(38 / 12, 2), "pop": round(59.5 / 12, 2), "look": round(66 / 12, 2), "hit_floor": round(88.5 / 12, 2), "blink": round(95 / 12, 2)})
if mode == "draft":
    st.quality(sc, "EEVEE", 12, 34, motion_blur=False)
else:
    st.quality(sc, "CYCLES", 48 if mode == "look" else 96, 50 if mode == "look" else 100, look="AgX - Punchy", motion_blur=False)
frames = want or [f for f in range(1, sc.frame_end + 1) if f % 2]
st.render(sc, out, frames)
if want is None:                 # twos: the held frame is the same picture
    import shutil
    from pathlib import Path
    for f in frames:
        shutil.copy(Path(out) / f"f_{f:04d}.png", Path(out) / f"f_{f + 1:04d}.png")
