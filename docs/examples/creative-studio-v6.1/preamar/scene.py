"""PREAMAR: a fictional tide watch (one hand, 12 h 25 min) on a rock at the waterline. Still 4:5 and a 7 s film.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6.1/preamar/scene.py -- draft|look|final|still OUT [frames]
One unit is one centimetre (f-stops divided by 100). Needs CC0 maps in build/v61/3d/cc0 (namaqualand_boulder_05, kloofendal_48d_partly_cloudy_puresky).
"""
import math
import random
import sys
from pathlib import Path

import bpy
import studio as st
from mathutils import Matrix, Vector, noise

mode, out, *rest = sys.argv[sys.argv.index("--") + 1:]
CC0 = Path("build/v61/3d/cc0")
sc = st.reset(24, 7, (1080, 1350))
END = sc.frame_end
rng = random.Random(5)

# ---- materials
steel = st.material("brushed steel", (0.62, 0.61, 0.58), 0.27, 1.0, vary=0.06, vary_scale=3, Anisotropic=0.6)
polish = st.material("polished", (0.72, 0.71, 0.68), 0.07, 1.0, vary=0.03, vary_scale=5)
ivory = st.material("ivory lume", (0.86, 0.84, 0.74), 0.4, Subsurface_Weight=0.2, Subsurface_Scale=0.02)
coral = st.material("hand", (0.86, 0.13, 0.055), 0.28, Coat_Weight=0.8, Coat_Roughness=0.08)
rubber = st.material("strap", (0.025, 0.075, 0.095), 0.52, vary=0.07, vary_scale=6, bump=0.25, bump_scale=60)
dark = st.material("rehaut", (0.012, 0.045, 0.06), 0.3, vary=.03)
glass = st.material("sapphire", (1, 1, 1), 0.0, Transmission_Weight=1.0, IOR=1.14)  # anti-reflective coat: the dial has to win over the sky
enamel = st.material("enamel", (0.006, 0.10, 0.125), 0.16, vary=0.03, vary_scale=4, Coat_Weight=1.0, Coat_Roughness=0.03)

W = bpy.data.objects.new("watch", None)
sc.collection.objects.link(W)


def own(o):
    o.parent = W
    return o


# ---- case, 4.0 cm across, 1.1 high: profile outside then inside
case = [(0, 0), (1.72, 0), (1.84, .05), (1.95, .16), (2.0, .32), (2.0, .62), (1.95, .72)]
own(st.lathe("case", st.rounded_profile(case + [(1.69, .73), (1.69, .56), (0, .56)], .04), steel, 192))
own(st.lathe("bezel", st.rounded_profile([(1.98, .72), (1.98, .80), (1.86, .98), (1.74, 1.02), (1.68, 1.0), (1.68, .74)], .025, 6), polish, 192))
teeth = 90
for i in range(teeth):   # coin edge
    a = 2 * math.pi * i / teeth
    o = own(st.box("tooth", (.055, .075, .10), polish, .018, (1.985 * math.cos(a), 1.985 * math.sin(a), .775)))
    o.rotation_euler.z = a
rehaut = own(st.lathe("rehaut", [(1.70, .985), (1.52, .70)], dark, 128))

# ---- dial: the sea as sculpted swell, higher on one side, enamel pooling in the troughs
v, f, nr, na = [], [], 220, 360
for i in range(nr + 1):
    r = 1.54 * i / nr
    for j in range(na):
        a = 2 * math.pi * j / na
        x, y = r * math.cos(a), r * math.sin(a)
        d = math.hypot(x + 1.1, y - 1.5)
        amp = .022 * (1 - .55 * max(0, (y + .2)) / 1.7)
        ph = d * 21 + 1.5 * noise.noise(Vector((x * 1.4, y * 1.4, 0)))
        crest = 1 - abs(math.sin(ph / 2)) ** .75
        v.append((x, y, .665 + amp * crest * (1 if r < 1.34 else max(0, (1.40 - r) / .06))))
for i in range(nr):
    for j in range(na):
        f.append((i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na))
dial = own(st._object("dial", v, f, enamel))
nt = enamel.node_tree   # height tints the enamel: thin on the crests, deep in the troughs
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
geo, sep, mr, ramp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .664, .688
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.002, .035, .055, 1), (.10, .48, .46, 1)
ramp.color_ramp.elements.new(.5).color = (.006, .15, .17, 1)
nt.links.new(geo.outputs["Object"], sep.inputs[0]), nt.links.new(sep.outputs[2], mr.inputs["Value"]), nt.links.new(mr.outputs[0], ramp.inputs[0])
nt.links.new(ramp.outputs[0], b.inputs["Base Color"])

# scale: high tide at the top, low at the bottom, six hours down each side
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
for i in range(60):
    a = math.pi / 2 - 2 * math.pi * i / 60
    big = i % 5 == 0
    if i in (0, 30):
        continue
    o = own(st.box("index", (.24 if big else .07, .055 if big else .018, .035 if big else .012), ivory if big else polish, .010 if big else .003,
                   ((1.26 if big else 1.345) * math.cos(a), (1.26 if big else 1.345) * math.sin(a), .705)))
    o.rotation_euler.z = a
for body, y, s in (("alta", 1.17, .23), ("baixa", -1.31, .23)):
    own(st.text(body, FONT, s, .012, .003, ivory, (0, y, .70), (0, 0, 0)))
own(st.text("preamar", FONT, .15, .004, .001, ivory, (0, .55, .695), (0, 0, 0), spacing=1.04))
own(st.text("12 h 25 min", FONT, .085, .003, 0, ivory, (0, -.62, .695), (0, 0, 0), spacing=1.04))

# one hand
hand = bpy.data.objects.new("hand", None)
sc.collection.objects.link(hand)
hand.parent, hand.location = W, (0, 0, .76)
blade = st.plate("blade", [[(-.055, -.34), (.055, -.34), (.045, 0), (.020, 1.22), (0, 1.30), (-.020, 1.22), (-.045, 0)]], .022, .008, coral, rotation=(0, 0, 0))
blade.parent = hand
tip = st.plate("tip", [[(-.018, .62), (.018, .62), (.010, 1.12), (-.010, 1.12)]], .03, .002, ivory, (0, 0, .004), (0, 0, 0))
tip.parent = hand
hub = st.lathe("hub", st.rounded_profile([(0, -.02), (.115, -.02), (.115, .035), (.07, .055), (0, .055)], .012), polish, 48)
hub.parent = hand

crystal = own(st.lathe("crystal", st.rounded_profile([(0, .90), (1.67, .90), (1.67, .99), (1.60, 1.045), (.9, 1.10), (0, 1.115)], .02), glass, 160))
crystal.visible_shadow = False

# crown and lugs, strap that bends with the rock
crown = own(st.lathe("crown", st.rounded_profile([(0, 0), (.20, 0), (.27, .05), (.27, .30), (.22, .36), (0, .36)], .03), polish, 48))
crown.location, crown.rotation_euler = (1.98, 0, .44), (0, math.pi / 2, 0)
for i in range(28):
    a = 2 * math.pi * i / 28
    o = own(st.box("knurl", (.24, .032, .04), steel, .01, (2.16, .272 * math.cos(a), .44 + .272 * math.sin(a))))
    o.rotation_euler.x = a
for s in (1, -1):
    for t in (-1, 1):
        pr = [(0, -.32), (0, .30), (.42, .22), (.86, -.12), (.92, -.36), (.74, -.40), (.45, -.26)]
        o = own(st.plate("lug", [[(p[0], p[1]) for p in pr]], .30, .035, steel, (t * 1.14, s * 1.55, .40), (math.pi / 2, 0, s * math.pi / 2)))
    # strap: a swept rubber section with three grooves
    v, f, n, m = [], [], 60, 25
    for i in range(n + 1):
        u = i / n
        yy = 2.02 + 6.0 * u
        zz = .20 - .36 * min(1, u * 4) ** 1.2 - (.9 if s < 0 else 1.5) * max(0, u - .12) ** 1.8
        w = (1.0 - .16 * u) * .98
        for k in range(m):
            q = -1 + 2 * k / (m - 1)
            groove = .05 * sum(math.exp(-((q - c) / .06) ** 4) for c in (-.5, 0, .5))
            v.append((q * w, s * yy, zz + .20 * (1 - abs(q) ** 8) ** .5 * 1 - groove))
        for k in range(m):
            q = 1 - 2 * k / (m - 1)
            v.append((q * w, s * yy, zz - .10))
    mm = 2 * m
    for i in range(n):
        for k in range(mm):
            quad = (i * mm + k, i * mm + (k + 1) % mm, (i + 1) * mm + (k + 1) % mm, (i + 1) * mm + k)
            f.append(quad if s < 0 else quad[::-1])
    f.append(tuple(range(mm)))
    strap = own(st._object("strap", v, f, rubber))   # the last one, towards the lens, is laid on the rock below

W.location, W.rotation_euler = (0.1, .2, 1.05), (math.radians(13), math.radians(-7), math.radians(-24))

# ---- rock, scanned, wet where the sea reaches
bpy.ops.import_scene.gltf(filepath=str((CC0 / "namaqualand_boulder_05/namaqualand_boulder_05.gltf").resolve()))
rock = bpy.context.selected_objects[0]
rock.parent = None
rock.scale, rock.rotation_euler = (22, 22, 14), (0, 0, .5)
rock.location = (-1.0, 0, -6.35)
rm = rock.data.materials[0]
nt = rm.node_tree
bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
link = bs.inputs["Base Color"].links[0]
dk = nt.nodes.new("ShaderNodeMix")
dk.data_type, dk.blend_type, dk.inputs[0].default_value, dk.inputs[7].default_value = "RGBA", "MULTIPLY", 1, (.30, .285, .28, 1)
nt.links.new(link.from_socket, dk.inputs[6]), nt.links.new(dk.outputs[2], bs.inputs["Base Color"])
for l in list(bs.inputs["Roughness"].links):
    nt.links.remove(l)
bs.inputs["Roughness"].default_value, bs.inputs["Coat Weight"].default_value, bs.inputs["Coat Roughness"].default_value = .38, .85, .05

# the near strap rests on the stone: each ring rises until it clears the highest point under it, and the rise is smoothed
bpy.context.view_layer.update()
ring, lift = 50, []
to_rock = rock.matrix_world.inverted()
for i in range(61):
    row = [strap.matrix_world @ strap.data.vertices[i * ring + k].co for k in range(0, ring)]
    need = 0
    for p in row[25:]:
        hit, at, *_ = rock.ray_cast(to_rock @ Vector((p.x, p.y, 60)), (to_rock.to_3x3() @ Vector((0, 0, -1))).normalized())
        if hit:
            need = max(need, (rock.matrix_world @ at).z + .04 - p.z)
    lift.append(need)
wide = [max(lift[max(0, i - 4):i + 5]) for i in range(61)]
for i in range(61):
    near = [(wide[j], math.exp(-((i - j) / 3.5) ** 2)) for j in range(61)]
    up = sum(a * w for a, w in near) / sum(w for _, w in near) * min(1, i / 5)
    for k in range(ring):
        strap.data.vertices[i * ring + k].co += strap.matrix_world.inverted().to_3x3() @ Vector((0, 0, up))
print("strap lift, cm:", [round(x, 2) for x in lift[::6]])

# ---- the sea: a sheet that swells over the rock and draws back. Rebuilt per frame as shape keys would be heavier
sea = st.material("sea", (.72, .95, .94), 0.0, Transmission_Weight=1.0, IOR=1.33)
st.box("seabed", (300, 300, .5), st.pbr("sand", CC0 / "coast_sand_03", 14, .8, (.16, .50, .55)), .01, (0, 0, -15))
tide = {1: 2.75, 9: 2.62, 40: .75, 56: .2, 57: -.4, 88: 1.25, 98: 1.30, 134: -.7, END: -.9}   # the sea lets go of it, then comes back for one more look
probe = bpy.data.objects.new("tide", None)
sc.collection.objects.link(probe)
st.key(probe, "location", {k: (0, 0, z) for k, z in tide.items()}, "SINE", "EASE_IN_OUT")
N, S = 200, 46.0
sv, sf = [], []
for j in range(N + 1):
    for i in range(N + 1):
        u, w = i / N * 2 - 1, j / N * 2 - 1      # denser near the watch
        sv.append((S * (u * .35 + u ** 3 * .65), S * (w * .35 + w ** 3 * .65), 0))
for j in range(N):
    for i in range(N):
        a = j * (N + 1) + i
        sf.append((a, a + 1, a + N + 2, a + N + 1))
water = st._object("water", sv, sf, sea)
water.visible_shadow = False
flat = [Vector(p) for p in sv]


def swell(sc_, dg=None):
    fr = sc_.frame_current
    t = fr / 24
    sc_.view_layers[0].update()
    z0 = probe.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.z
    co = []
    for p in flat:
        x, y = p.x, p.y
        h = .20 * math.sin(.42 * x + .25 * y - 2.1 * t) + .11 * math.sin(-.55 * x + .9 * y - 2.9 * t + 1.1)
        n1 = noise.noise(Vector((x * .55 - t * .6, y * .55, t * .55)))
        n2 = noise.noise(Vector((x * 1.7, y * 1.7 - t, t * 1.1 + 7)))
        co += (x, y, z0 + h + .18 * n1 + .045 * n2)
    water.data.vertices.foreach_set("co", co)
    water.data.update()


# ---- drops that stay when the sea has gone
drops = []
for k in range(46):
    a, r = rng.uniform(0, 6.28), 1.55 * math.sqrt(rng.random())
    s = rng.choice((.03, .04, .05, .07, .11)) * rng.uniform(.8, 1.2)
    d = st.lathe("drop", [(s * math.sin(math.pi / 2 * i / 10), s * .52 * math.cos(math.pi / 2 * i / 10)) for i in range(11)][::-1] + [(0, 0)], sea if False else glass, 24)
    d.location, d.scale = (r * math.cos(a), r * math.sin(a), 1.112 - .045 * (r / 1.6) ** 2), (1, rng.uniform(.75, 1.2), 1)
    own(d)
    d.hide_render = True
    d.keyframe_insert("hide_render", frame=1)
    d.hide_render = False
    d.keyframe_insert("hide_render", frame=22)
    drops.append(d)

# ---- late morning sun, hard; the sky does the rest
st.hdri(sc, CC0 / "kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr", .75, 150)
st.sun((-7, 5.5, 9.5), (0, 0, 0), 5.0, 5000, .5)
st.area("card", (3.5, -7, 9), (0, 0, 1), (5, 3), 260, 6200)

st.key(hand, "rotation_euler", {1: (0, 0, math.radians(-52)), 100: (0, 0, math.radians(-52)), END: (0, 0, math.radians(-64))}, "SINE", "EASE_IN_OUT")
macro = st.camera((1.5, -5.6, 4.2), (.2, .3, 2), 80, .11, name="macro")
st.move_camera(macro, {1: ((-2.9, -5.4, 5.6), (.42, .45, 1.85)), 60: ((-1.2, -6.2, 5.9), (.22, .35, 1.85))}, {1: (.3, .5, 1.80), 60: (.3, .45, 1.80)})
hero = st.camera((2.2, -12, 11.5), (0, 0, 1.4), 78, .17, name="hero")
st.move_camera(hero, {56: ((1.0, -12.6, 13.6), (.05, .1, 1.4)), END: ((1.9, -11.6, 12.2), (.05, .0, 1.4))}, {56: (0, 0, 1.85), END: (0, -.15, 1.85)})
sc.camera = macro
st.cut(1, macro)
st.cut(57, hero)

frames = [int(x) for x in rest[0].split(",")] if rest else list(range(1, END + 1))
if mode == "draft":
    st.quality(sc, "EEVEE", 12, 34)
elif mode == "look":
    st.quality(sc, "CYCLES", 40, 50)
elif mode == "final":
    st.quality(sc, "CYCLES", 72, 100)
else:
    st.quality(sc, "CYCLES", 420, 200)
    frames = frames[:1]
sc.render.use_motion_blur = False
for fr in frames:
    path = Path(out) / f"f_{fr:04d}.png"
    if path.exists():
        continue
    sc.frame_set(fr)
    swell(sc)
    st.render(sc, out, [fr])
