"""ALGUÉM ATENDEU: a payphone rings in the rain before dawn. Four shots, 28/100/50/32 mm, 10.5 s, 16:9.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6.1/orelhao/scene.py -- draft|look|final OUT [frames]
Metres. Needs CC0 maps in build/v61/3d/cc0 (korean_public_payphone_01, street_lamp_01, cobblestone_floor_04, worn_plaster_wall,
blue_plaster_weathered, wood_planks_grey, qwantani_dawn_puresky).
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
sc = st.reset(24, 10.5, (1920, 1080))
END = sc.frame_end
rng = random.Random(8)
CUT2, CUT3, CUT4 = 67, 111, 163

# ---- street
stones = st.pbr("stones", CC0 / "cobblestone_floor_04", 2.4, .9, (.62, .66, .74), wet=.85)
st.box("street", (40, 40, .1), stones, .001, (0, 6, -.05))
kerb = st.pbr("kerb", CC0 / "worn_plaster_wall", 1.6, .8, (.50, .50, .52), wet=.7)
st.box("sidewalk", (40, 2.4, .14), kerb, .02, (0, 8.0, .07))
for i in range(9):
    st.box("slab", (1.18, 1.9, .06), kerb, .012, (-2.9 + .02 * i + 1.2 * (i % 3) - .4, -.75 + 1.92 * (i // 3) - 1.0, .012 + .004 * (i % 2)))
# water standing in the low places: a mirror with ragged edges
pud = st.material("puddle", (.012, .014, .018), .015)
nt = pud.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
co, nz, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = .55, 5
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .50, .57
nt.links.new(co.outputs["Object"], nz.inputs["Vector"]), nt.links.new(nz.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs[0], b.inputs["Alpha"])
pool = st._object("puddle", [(-20, 1.6, .012), (20, 1.6, .012), (20, 6.75, .012), (-20, 6.75, .012)], [(0, 1, 2, 3)], pud)

# ---- houses across the street
walls = [st.pbr("w1", CC0 / "blue_plaster_weathered", 3.2, .7), st.pbr("w2", CC0 / "peeling_painted_wall", 2.8, .8, (1, .62, .52)),
         st.pbr("w3", CC0 / "white_plaster_rough_01", 2.4, .9, (.80, .78, .66))]
trim = st.material("trim", (.72, .70, .64), .6, vary=.08, vary_scale=6, bump=.3, bump_scale=30)
door_m = st.pbr("doorwood", CC0 / "wood_planks_grey", 1.1, .8, (.20, .33, .30))
glow = st.material("glow", (1, .62, .28), .6, Emission_Color=(1.0, .50, .17), Emission_Strength=5.0)
tile = st.material("tile", (.22, .09, .055), .5, vary=.10, vary_scale=5, bump=.3, bump_scale=25)
Y = 9.2
DOOR = (1.9, 2.75)              # x limits of the opening


def house(x0, x1, h, mat, holes):
    """front wall pierced by [(x0, x1, z0, z1)], cornice, eaves of real barrel tiles"""
    xs, zs = sorted({x0, x1, *[v for o in holes for v in o[:2]]}), sorted({0, h, *[v for o in holes for v in o[2:]]})
    for a, b_ in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(o[0] <= a and b_ <= o[1] and o[2] <= c and d <= o[3] for o in holes):
                st._object("wall", [(a, Y, c), (b_, Y, c), (b_, Y, d), (a, Y, d), (a, Y + .35, c), (b_, Y + .35, c), (b_, Y + .35, d), (a, Y + .35, d)],
                           [(0, 1, 2, 3), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)], mat, False)
    for o in holes:
        for (cx, cz, sx, sz) in ((o[0] - .06, (o[2] + o[3]) / 2, .13, o[3] - o[2] + .24), (o[1] + .06, (o[2] + o[3]) / 2, .13, o[3] - o[2] + .24),
                                 ((o[0] + o[1]) / 2, o[3] + .07, o[1] - o[0] + .26, .14)):
            st.box("trim", (sx, .10, sz), trim, .012, (cx, Y - .03, cz))
    st.box("cornice", (x1 - x0, .22, .16), trim, .02, ((x0 + x1) / 2, Y - .08, h - .05))
    n = int((x1 - x0) / .19)
    for i in range(n):
        for r in range(3):
            t = st.lathe("tile", [(.10, 0), (.085, .46), (.070, .46), (.085, 0)], tile, 12, (x0 + (i + .5) * (x1 - x0) / n, Y - .38 + r * .34, h + .02 + r * .16))
            t.rotation_euler = (math.radians(-64), 0, rng.uniform(-.04, .04))
    st.box("roof", (x1 - x0, 3, .05), tile, .01, ((x0 + x1) / 2, Y + 1.2, h + .55)).rotation_euler.x = math.radians(25)


WIN = (4.15, 4.95, 1.05, 2.35)
house(-9.5, -4.2, 4.3, walls[0], [(-8.4, -7.6, .14, 2.5), (-6.4, -5.5, 1.0, 2.4)])
house(-4.2, .4, 3.5, walls[1], [(-3.4, -2.6, 1.0, 2.35), (-1.3, -.45, .14, 2.45)])
house(.4, 6.0, 3.75, walls[2], [(*DOOR, .14, 2.45), WIN])
house(6.0, 13, 4.6, walls[0], [(7.2, 8.0, .14, 2.5), (9.4, 10.3, 1.0, 2.4)])
for a, b_, c, d in ((-8.4, -7.6, .14, 2.5), (-6.4, -5.5, 1.0, 2.4), (-3.4, -2.6, 1.0, 2.35), (-1.3, -.45, .14, 2.45), (7.2, 8.0, .14, 2.5), (9.4, 10.3, 1.0, 2.4)):
    for s in (0, 1):
        w = (b_ - a) / 2
        st.box("leaf", (w - .015, .05, d - c), door_m, .008, (a + w * (s + .5), Y + .14, (c + d) / 2))
# the window that wakes: shutters ajar, a curtain of light
st.box("windowglow", (.8, .02, 1.3), glow, .001, ((WIN[0] + WIN[1]) / 2, Y + .30, 1.7))
for s in (0, 1):
    st.box("leaf", (.385, .04, 1.3), door_m, .008, (WIN[0] + .4 * (s + .5), Y + .14, 1.7)).rotation_euler.z = 0
bars = [st.box("slat", (.39, .03, .02), door_m, .004, (WIN[0] + .2 + .4 * s, Y + .1, 1.15 + .1 * k)) for s in (0, 1) for k in range(12)]
# room behind the door
st.box("room", (3.4, .1, 3.2), st.material("roomwall", (.70, .46, .28), .8), .01, (2.4, Y + 3.0, 1.6))
hinge = bpy.data.objects.new("hinge", None)
sc.collection.objects.link(hinge)
hinge.location = (DOOR[0], Y + .12, 0)
leaf = st.box("door", (DOOR[1] - DOOR[0] - .01, .05, 2.3), door_m, .01, ((DOOR[1] - DOOR[0]) / 2, 0, 1.295))
leaf.parent = hinge
st.key(hinge, "rotation_euler", {CUT3 + 4: (0, 0, 0), CUT3 + 26: (0, 0, 1.45)}, "SINE", "EASE_OUT")
lamp_in = st.area("inside", (2.45, Y + 2.2, 2.3), (2.25, 4, .2), (.35, .35), 1, 2700)
st.key(lamp_in.data, "energy", {CUT3 + 3: 0, CUT3 + 5: 750}, "LINEAR", "AUTO")
glowroom = st.area("room light", (2.4, Y + 1.0, 2.8), (2.4, Y + 3, 1.2), (1, .5), 1, 2700)
st.key(glowroom.data, "energy", {CUT3 + 3: 0, CUT3 + 5: 120}, "LINEAR", "AUTO")

# whoever lives there: only ever a shape against the light
shape = st.material("shape", (.02, .018, .016), .9)
who = bpy.data.objects.new("who", None)
sc.collection.objects.link(who)


def limb(a, b_, ra, rb):
    a, b_ = Vector(a), Vector(b_)
    d = (b_ - a).length
    pr = [(ra * math.sin(math.pi / 2 * i / 6), -ra * math.cos(math.pi / 2 * i / 6)) for i in range(7)] + [(rb * math.cos(math.pi / 2 * i / 6), d + rb * math.sin(math.pi / 2 * i / 6)) for i in range(7)]
    o = st.lathe("limb", pr, shape, 20)
    o.location, o.rotation_mode, o.rotation_quaternion, o.parent = a, "QUATERNION", (b_ - a).to_track_quat("Z", "Y"), who
    return o


limb((0, 0, .50), (0, 0, .98), .24, .17)       # coat
limb((0, 0, .98), (0, 0, 1.34), .16, .18)
limb((0, 0, 1.48), (0, 0, 1.55), .06, .10)
limb((0, -.01, 1.58), (0, 0, 1.64), .10, .105)
for s in (-1, 1):
    limb((s * .09, 0, .08), (s * .10, 0, .55), .06, .09)
    limb((s * .20, 0, 1.36), (s * .27, -.03, 1.08), .062, .05)
    limb((s * .27, -.03, 1.08), (s * .20, -.16, .86), .048, .04)
st.key(who, "location", {CUT3 + 14: (2.75, Y + 1.7, .14), CUT3 + 34: (2.33, Y + .30, .14), CUT4 - 1: (2.33, Y + .28, .14)}, "SINE", "EASE_OUT")
st.key(who, "rotation_euler", {CUT3 + 14: (0, 0, .5), CUT3 + 34: (0, 0, .05), CUT4: (0, 0, 0)}, "SINE", "EASE_OUT")

for o in [o for o in bpy.data.objects if o.parent == who]:
    for fr, h in ((1, True), (CUT3, False), (CUT4, True)):
        o.hide_render = h
        o.keyframe_insert("hide_render", frame=fr)

# ---- the "orelhão": a fibreglass ear on a pole
PX, PY = -1.55, .35
TURN = math.radians(38)
ear = bpy.data.objects.new("ear", None)
sc.collection.objects.link(ear)
ear.location, ear.rotation_euler = (PX, PY, 0), (0, 0, TURN)
paint = st.material("fibreglass", (.02, .16, .42), .30, vary=.08, vary_scale=5, bump=.10, bump_scale=9, Coat_Weight=.7, Coat_Roughness=.1)
inner = st.material("gelcoat", (.80, .80, .76), .38, vary=.06, vary_scale=4, bump=.1, bump_scale=8)
v, f, nth, nph, C, RAD = [], [], 40, 96, Vector((0, 0, 1.62)), (.40, .47, .52)
for i in range(nth + 1):
    for j in range(nph):
        ph = 2 * math.pi * j / nph            # 0 = up, going round the back axis
        up, side = math.cos(ph), math.sin(ph)
        lim = math.radians(118 + 14 * max(0, up) - 40 * max(0, -up) ** 1.5)
        th = lim * i / nth
        d = Vector((math.sin(th) * side, math.cos(th), math.sin(th) * up))
        lip = 1 + .05 * max(0, (i / nth - .88) / .12) ** 2
        v.append(C + Vector((d.x * RAD[0] * lip, d.y * RAD[1], d.z * RAD[2] * lip)))
for i in range(nth):
    for j in range(nph):
        f.append((i * nph + j, i * nph + (j + 1) % nph, (i + 1) * nph + (j + 1) % nph, (i + 1) * nph + j))
shell = st._object("shell", v, f, paint)
shell.data.materials.append(inner)
so = shell.modifiers.new("t", "SOLIDIFY")
so.thickness, so.material_offset, so.offset = .014, 1, -1
shell.modifiers.new("b", "BEVEL").width = .004
shell.parent = ear
galv = st.material("galvanised", (.38, .39, .40), .42, .9, vary=.10, vary_scale=8, bump=.1, bump_scale=30)
for o in (st.lathe("pole", [(0, 0), (.085, 0), (.085, .012), (.045, .02), (.045, 1.5), (0, 1.5)], galv, 32, (0, .30, 0)), st.box("bracket", (.10, .30, .06), galv, .006, (0, .22, 1.27))):
    o.parent = ear

# phone: scanned; its handset is cut off the scan so it can be lifted
holder = bpy.data.objects.new("phone", None)
sc.collection.objects.link(holder)
holder.parent, holder.location, holder.scale = ear, (.03, .20, 1.28), (.80,) * 3
bpy.ops.import_scene.gltf(filepath=str((CC0 / "korean_public_payphone_01/korean_public_payphone_01.gltf").resolve()))
phone = bpy.context.selected_objects[0]
phone.parent = holder
import numpy as np
me = phone.data
nv = len(me.vertices)
xyz = np.empty(nv * 3, "f4")
me.vertices.foreach_get("co", xyz)
xyz = xyz.reshape(-1, 3) * (.01 if abs(xyz).max() > 5 else 1)
hs = me.copy()
import bmesh
CORD_Z = float(xyz[xyz[:, 0] < -.20][:, 2].min()) if (xyz[:, 0] < -.20).any() else .2
unit = 100 if max(abs(c) for c in phone.data.vertices[0].co) > 1.5 else 1
for data, keep in ((me, False), (hs, True)):
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00004 * unit)
    todo, isles = {q for q in bm.faces if min(vv.co.x for vv in q.verts) < -.172 * unit}, []
    while todo:                                 # the cut also catches the cradle, screws and hooks: they stay on the phone
        isle, front = set(), [todo.pop()]
        while front:
            q = front.pop()
            isle.add(q)
            for n in {g for vv in q.verts for g in vv.link_faces} & todo:
                todo.discard(n), front.append(n)
        isles.append(isle)
    lifted = set()
    for i in isles:
        c = [vv.co / unit for q in i for vv in q.verts]
        box_ = [(round(min(v_[k] for v_ in c), 3), round(max(v_[k] for v_ in c), 3)) for k in range(3)]
        if keep and len(i) > 20:
            print("isle", len(i), box_)
        if box_[2][1] - box_[2][0] > .12 and box_[2][0] > .2:
            lifted |= i
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if (q in lifted) != keep], context="FACES")
    bm.to_mesh(data)
    bm.free()
cx = [vv.co / unit for vv in hs.vertices if any(True for _ in (0,))]
top, bot = max(c.z for c in cx), min(c.z for c in cx)
print("handset z", round(bot, 3), round(top, 3), "x", round(min(c.x for c in cx), 3), round(max(c.x for c in cx), 3), "y", round(min(c.y for c in cx), 3), round(max(c.y for c in cx), 3))
grip = bpy.data.objects.new("grip", None)       # pivot in the middle of the handset
sc.collection.objects.link(grip)
handset = bpy.data.objects.new("handset", hs)
sc.collection.objects.link(handset)
mid = Vector((-.21, -.05, (top + bot) / 2))
grip.parent, handset.parent = holder, grip
handset.matrix_basis = phone.matrix_basis.copy()
handset.location = Vector(handset.location) - mid
grip.location = mid

# the scan carries a real operator's label: this street has its own
card = st.material("card", (.78, .74, .60), .5, vary=.10, vary_scale=60, bump=.2, bump_scale=400)
ink = st.material("ink", (.05, .06, .12), .6)
black = st.material("blackplate", (.012, .012, .013), .45, bump=.15, bump_scale=500)
for size, loc, m in (((.128, .0025, .138), (-.078, -.1325, .444), card), ((.170, .003, .090), (-.078, -.1705, .285), black)):
    o = st.box("label", size, m, .001, loc)
    o.parent, o.rotation_euler.x = holder, math.radians(-14)
for body, sz, dz in (("LIGAÇÃO A COBRAR", .0125, .046), ("disque 9 e espere", .0105, .022), ("o sinal", .0105, .008), ("quem atender", .0105, -.018), ("paga a conversa", .0105, -.032), ("Telefônica Serrana", .0085, -.057)):
    o = st.text(body, "C:/Windows/Fonts/bahnschrift.ttf", sz, .0002, 0, ink, (-.078, -.1325 - .0018 + dz * .25, .444 + dz * .97))
    o.parent, o.rotation_euler.x = holder, math.radians(90 - 14)

RING = lambda fr: (fr % 40) < 27
import math as m_
for fr in range(1, CUT4):                      # the bell shakes it in its cradle
    k = 1.0 if RING(fr) else .0
    grip.rotation_euler = (.030 * k * m_.sin(fr * 2.9), .016 * k * m_.sin(fr * 4.1), 0)
    grip.location = mid + Vector((0, 0, .004 * k * abs(m_.sin(fr * 2.5))))
    grip.keyframe_insert("rotation_euler", frame=fr)
    grip.keyframe_insert("location", frame=fr)
# after the cut it hangs: a damped pendulum, already moving
L_, HOOK = .62, Vector((-.20, -.08, .10))
steel = st.material("cord", (.30, .30, .31), .3, 1.0)
cord = []
for i in range(30):
    o = st.lathe("link", [(0, 0), (.0085, .002), (.0095, .012), (.0085, .022), (0, .024)], steel, 12)
    o.parent = holder
    cord.append(o)
for fr in range(CUT4, END + 1):
    t = (fr - CUT4) / 24
    amp = .62 * m_.exp(-.42 * t)
    ang, spin = amp * m_.cos(3.7 * t + .5), .9 * m_.exp(-.3 * t) * m_.sin(1.9 * t + .4)
    tip = HOOK + Vector((m_.sin(ang) * L_, -.03 - .05 * m_.cos(2 * t), -m_.cos(ang) * L_))
    grip.rotation_euler = (m_.pi, -ang * 1.15, spin)
    grip.location = tip - grip.rotation_euler.to_matrix() @ Vector((0, -.045, -.112))       # hangs from the end the cord enters
    grip.keyframe_insert("location", frame=fr)
    grip.keyframe_insert("rotation_euler", frame=fr)
    for i, o in enumerate(cord):
        u = i / 29
        p = HOOK.lerp(tip, u) + Vector((-.05 * ang * m_.sin(m_.pi * u), 0, 0))
        q = HOOK.lerp(tip, u + .03) + Vector((-.05 * ang * m_.sin(m_.pi * (u + .03)), 0, 0))
        o.location, o.rotation_euler = p, (q - p).to_track_quat("Z", "Y").to_euler()
        o.keyframe_insert("location", frame=fr)
        o.keyframe_insert("rotation_euler", frame=fr)
for o in cord:
    for fr, h in ((1, True), (CUT4, False)):
        o.hide_render = h
        o.keyframe_insert("hide_render", frame=fr)

# ---- rain: streaks for the lens, rings on the stones
drop = st.lathe("drop", [(0, 0), (.0016, .02), (.0016, .30), (0, .34)], st.material("rain", (.75, .82, .95), .1, Alpha=.34, Emission_Color=(.6, .7, .9), Emission_Strength=.05), 6)
drop.location.z = -30
N, TOP = 5200, 6.0
pts = [(rng.uniform(-9, 9), rng.uniform(-3.6, 9.0), 0) for _ in range(N)]
EYES = [(.2, -3.6), (-1.0, -1.2), (-1.45, -1.65), (-2.03, -.56)]          # and none against the glass of the lens
pts = [p for p in pts if math.hypot(p[0] - PX, p[1] - PY) > .62 and all(math.hypot(p[0] - a, p[1] - b) > 1.1 for a, b in EYES)]
st.crowd("rain", pts, {"seed": [rng.random() for _ in pts], "fast": [rng.uniform(.92, 1.1) for _ in pts]}, drop,
         lift=lambda a: (1 - (a.frame * a.fast / 17 + a.seed * 7).loop()) * TOP - .35)
ring = st.lathe("ring", [(.92, 0), (1.0, .05), (1.08, 0)], st.material("ripple", (.55, .62, .72), .05, Alpha=.55), 28)
ring.location.z = -30
pts = [(rng.uniform(-6, 7), rng.uniform(-2.5, 6.7) if rng.random() < .5 else rng.uniform(-2, 3), .016) for _ in range(1500)]
st.crowd("ripples", pts, {"seed": [rng.random() * 9 for _ in pts], "per": [rng.uniform(9, 14) for _ in pts]}, ring, size=lambda a: (a.frame / a.per + a.seed).loop() * .055)

W0 = lambda p: Vector((PX, PY, 0)) + Matrix.Rotation(TURN, 4, "Z") @ Vector(p)
# ---- light: the lamp is why we can see the ear; the sky is only blue
st.hdri(sc, CC0 / "qwantani_dawn_puresky/qwantani_dawn_puresky.hdr", .10, 200, seen=(.030, .050, .095))
LX, LY = -3.1, 1.5
st.model(CC0 / "street_lamp_01/street_lamp_01.gltf", (LX, LY, 0), 20)
bulb = bpy.data.lights.new("bulb", "POINT")
bulb.energy, bulb.color, bulb.shadow_soft_size = 210, st.kelvin(2500), .06
bo = bpy.data.objects.new("bulb", bulb)
sc.collection.objects.link(bo)
bo.location = (LX, LY, 3.36)
flame = st.lathe("flame", [(.05 * math.sin(math.pi * i / 12), -.06 * math.cos(math.pi * i / 12)) for i in range(13)], st.material("flame", (1, .7, .4), .5, Emission_Color=(1, .50, .16), Emission_Strength=60), 20, (LX, LY, 3.40))
flame.visible_shadow = False
for o in bpy.data.objects:                      # its glass panes are opaque in the scan: let the light out
    if o.name.startswith("street_lamp") and o.type == "MESH":
        o.visible_shadow = False
for fr, e in ((1, 420), (6, 420), (7, 90), (9, 460), (12, 160), (14, 420)):   # it is an old lamp
    bulb.energy = e
    bulb.keyframe_insert("energy", frame=fr)
st.area("far lamp", (9, 3.5, 5.5), (3, 7, 0), (.4, .4), 260, 2600)
st.area("moonish", (6, -7, 9), (0, 3, 0), (6, 6), 420, 9000)
st.area("on the phone", W0((-.62, -1.25, 1.80)), W0((-.14, .1, 1.64)), (.25, .45), 5.5, 3300, 50)
led = st.lathe("led", [(0, 0), (.006, 0), (.006, .004), (0, .006)], st.material("ledred", (1, .02, .01), .4, Emission_Color=(1, .02, .01), Emission_Strength=30), 12)
led.parent, led.location, led.rotation_euler = holder, (-.02, -.062, .685), (m_.pi / 2, 0, 0)
for fr in range(1, END, 12):
    led.hide_render = (fr // 12) % 2 == 1
    led.keyframe_insert("hide_render", frame=fr)
# air: a little wet mist so the lamps have a body
mist = bpy.data.materials.new("mist")
mist.use_nodes = True
nt = mist.node_tree
nt.nodes.clear()
vs, mo = nt.nodes.new("ShaderNodeVolumeScatter"), nt.nodes.new("ShaderNodeOutputMaterial")
vs.inputs["Density"].default_value, vs.inputs["Anisotropy"].default_value, vs.inputs["Color"].default_value = .022, .55, (.75, .85, 1, 1)
nt.links.new(vs.outputs[0], mo.inputs["Volume"])
st.box("air", (26, 17, 9), mist, .001, (0, 5, 4.3))

# ---- four shots
c1 = st.camera((1.6, -5.4, 1.15), (-.2, 3, 1.55), 28, 2.8, (PX, PY, 1.5), "28 wide")
st.move_camera(c1, {1: ((.35, -3.9, .95), (.55, 3, 1.95)), CUT2 - 1: ((.02, -3.2, 1.0), (.42, 3, 1.90))}, {1: (PX, PY, 1.5), CUT2 - 1: (PX, PY, 1.5)})
Rz = Matrix.Rotation(TURN, 4, "Z")
W = lambda p: Vector((PX, PY, 0)) + Rz @ Vector(p)
c2 = st.camera(W((-.75, -1.55, 1.62)), W((-.12, .12, 1.60)), 100, 5.6, W((-.16, .10, 1.62)), "100 phone")
st.move_camera(c2, {CUT2 - 1: (W((-.70, -1.55, 1.66)), W((-.135, .12, 1.668))), CUT3: (W((-.62, -1.38, 1.64)), W((-.15, .12, 1.676)))}, {CUT2 - 1: W((-.15, .1, 1.63)), CUT3: W((-.15, .1, 1.63))})
c3 = st.camera((-1.5, -1.3, 1.25), (2.3, 9, 1.1), 50, 2.0, (2.3, 9, 1.2), "50 door")
st.move_camera(c3, {CUT3 - 1: ((-1.55, -1.75, 1.18), (1.35, 9, 1.05)), CUT4: ((-1.35, -1.55, 1.18), (1.45, 9, 1.05))}, {CUT3 - 1: (2.3, 9, 1.2), CUT4: (2.3, 9, 1.2)})
c4 = st.camera((-2.6, -1.3, .30), (-.8, 3, 1.0), 32, 2.0, (PX, PY, .8), "42 hanging")
c4.data.lens, c4.data.dof.aperture_fstop = 42, 5.6
st.move_camera(c4, {CUT4 - 1: ((-2.02, -.62, .74), (-.42, 4, 1.32)), END: ((-2.05, -.50, .72), (-.36, 4, 1.22))}, {CUT4 - 1: (-1.74, .38, .86), END: (-1.74, .38, .86)})
sc.camera = c1
for fr, c in ((1, c1), (CUT2, c2), (CUT3, c3), (CUT4, c4)):
    st.cut(fr, c)
if "probe" in rest:
    sc.frame_set(90)
    dg = bpy.context.evaluated_depsgraph_get()
    fr_ = [c2.matrix_world @ v for v in c2.data.view_frame(scene=sc)]
    for u, v in ((.30, .3), (.5, .5), (.62, .4), (.74, .4), (.62, .66), (.74, .66), (.6, .9), (.8, .9)):
        p = fr_[3].lerp(fr_[0], u).lerp(fr_[2].lerp(fr_[1], u), v)
        hit, loc, nrm, _, ob, _ = sc.ray_cast(dg, c2.location, (p - c2.location).normalized())
        print("probe", u, v, ob and ob.name, [round(x, 3) for x in holder.matrix_world.inverted() @ loc], [round(x, 2) for x in nrm])
print("events", {"rings_s": [[round(k * 40 / 24, 2), round((k * 40 + 27) / 24, 2)] for k in range(3)], "cuts_s": [round((c - 1) / 24, 3) for c in (CUT2, CUT3, CUT4)], "door_s": round((CUT3 + 3) / 24, 2), "drop_s": round((CUT4 - 1) / 24, 2)})

if mode == "draft":
    st.quality(sc, "EEVEE", 12, 34, exposure=.3)
elif mode == "eevee":
    st.quality(sc, "EEVEE", 64, 100, exposure=.75)
else:
    st.quality(sc, "CYCLES", 48 if mode == "look" else 64, 45 if mode == "look" else 100, exposure=.75)
if sc.render.engine == "BLENDER_EEVEE":
    sc.eevee.volumetric_end = 30
st.render(sc, out, [int(x) for x in rest[0].split(",")] if rest else None)
