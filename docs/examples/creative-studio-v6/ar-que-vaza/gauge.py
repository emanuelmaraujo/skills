"""Opening image of the deck: a pipe in an empty plant, a gauge that still reads pressure, a thread of air escaping.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6/ar-que-vaza/gauge.py -- <out folder> [samples] [scale %]
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "skills/3d-scene-and-motion-production/scripts"))
import bpy  # noqa: E402
import studio as st  # noqa: E402

out, *rest = sys.argv[sys.argv.index("--") + 1:]
sc = st.reset(24, 1 / 24, (1920, 1080))
st.world(sc, (0.02, 0.03, 0.045), 0.35)
st.quality(sc, "CYCLES", int(rest[0]) if rest else 192, int(rest[1]) if len(rest) > 1 else 100, motion_blur=False)
pipe_m = st.material("painted pipe", (0.035, 0.115, 0.20), 0.38, vary=0.06, vary_scale=1.4, bump=0.12, bump_scale=14, Coat_Weight=0.3, Coat_Roughness=0.2)
steel = st.material("steel", (0.60, 0.61, 0.62), 0.28, 1.0, vary=0.05, vary_scale=4, bump=0.04, bump_scale=40)
brass = st.material("brass", (0.66, 0.43, 0.17), 0.32, 1.0, vary=0.05, vary_scale=4)
face = st.material("dial", (0.86, 0.85, 0.80), 0.55)
ink = st.material("dial ink", (0.012, 0.014, 0.018), 0.5)
red = st.material("needle", (0.72, 0.04, 0.02), 0.4)
wall = st.material("plant wall", (0.050, 0.062, 0.070), 0.85, vary=0.10, vary_scale=0.35, bump=0.35, bump_scale=3)
st.box("wall", (40, .3, 24), wall, .01, (0, 5.5, 0))


def turned(name, prof, mat, loc, axis="x"):
    ob = st.lathe(name, prof, mat, 128, loc)
    ob.rotation_euler = {"x": (0, math.pi / 2, 0), "-y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[axis]
    return ob


Z = -1.75
turned("pipe", [(.62, -14), (.62, 14)], pipe_m, (0, 0, Z))
for x in (-1.25, 4.6):  # flanged joints with bolts
    turned("flange", st.rounded_profile([(.62, -.20), (1.02, -.20), (1.02, -.02), (1.0, .0), (1.02, .02), (1.02, .20), (.62, .20)], .03, 4), pipe_m, (x, 0, Z))
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2
        turned("bolt", [(0, -.36), (.085, -.36), (.085, -.24), (.05, -.22), (.05, .22), (.085, .24), (.085, .36), (0, .36)], steel, (x, .84 * math.cos(a), Z + .84 * math.sin(a)))
turned("stem", st.rounded_profile([(.16, 0), (.16, .22), (.27, .22), (.27, .50), (.15, .50), (.15, .85), (0, .85)], .02, 3), brass, (.9, 0, Z + .55), "z")
G = (.9, -.02, .62)
turned("case", st.rounded_profile([(0, -.30), (1.22, -.30), (1.30, -.22), (1.30, .28), (1.22, .36), (1.12, .36), (1.12, .16), (0, .16)], .035, 5), steel, G, "-y")
turned("face", [(0, .165), (1.115, .165)], face, G, "-y")
fy = G[1] - .18
ang = lambda v: math.radians(225 - 27 * v)  # 0..10 bar over 270 degrees
for i in range(51):
    v, big = i / 5, i % 5 == 0
    a, r0, r1, w = ang(v), .96 if not big else .88, 1.03, .008 if not big else .016
    c, s = math.cos(a), math.sin(a)
    st.plate("tick", [[(r0 * c - w * s, r0 * s + w * c), (r1 * c - w * s, r1 * s + w * c), (r1 * c + w * s, r1 * s - w * c), (r0 * c + w * s, r0 * s - w * c)]], .004, 0, ink, (G[0], fy, G[2]))
    if big and i % 10 == 0:
        st.text(str(int(v)), None, .19, .002, 0, ink, (G[0] + .70 * c, fy, G[2] + .70 * s - .065))
st.text("bar", None, .15, .002, 0, ink, (G[0], fy, G[2] - .52))
a = ang(6.9)
c, s = math.cos(a), math.sin(a)
st.plate("needle", [[(-.24 * c - .035 * s, -.24 * s + .035 * c), (.90 * c, .90 * s), (-.24 * c + .035 * s, -.24 * s - .035 * c)]], .012, .003, red, (G[0], fy - .04, G[2]))
turned("hub", st.rounded_profile([(0, .30), (.075, .30), (.085, .16)], .01, 3), ink, G, "-y")

# ---- the leak: a cone of lit mist out of the joint
m = bpy.data.materials.new("mist")
nt = m.node_tree
nt.nodes.clear()
o, vol = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumePrincipled")
co, mp, nz, ramp, sep, mul, mul2 = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath"))
mp.inputs["Scale"].default_value = (3.2, 3.2, .8)
nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.6, 5
ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value, ramp.inputs["To Max"].default_value = .40, .72, 1.0
fall = nt.nodes.new("ShaderNodeMapRange")
fall.inputs["From Min"].default_value, fall.inputs["From Max"].default_value, fall.inputs["To Min"].default_value, fall.inputs["To Max"].default_value = 0, 4.4, 3.0, 0.0
mul.operation = mul2.operation = "MULTIPLY"
# densest on the axis, nothing at the rim: without this the volume shows the cone that holds it
width, ratio, soft, flat, rad = (nt.nodes.new(k) for k in ("ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeMapping", "ShaderNodeVectorMath"))
flat.inputs["Scale"].default_value, rad.operation = (1, 1, 0), "LENGTH"
width.operation, width.inputs[1].default_value, width.inputs[2].default_value = "MULTIPLY_ADD", .185, .03
ratio.operation = "DIVIDE"
soft.inputs["From Min"].default_value, soft.inputs["From Max"].default_value, soft.inputs["To Min"].default_value, soft.inputs["To Max"].default_value = .05, .95, 1.6, 0
for x, y in ((co.outputs["Object"], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs[0], ramp.inputs[0]), (co.outputs["Object"], sep.inputs[0]), (sep.outputs[2], fall.inputs[0]),
             (ramp.outputs[0], mul.inputs[0]), (fall.outputs[0], mul.inputs[1]), (co.outputs["Object"], flat.inputs[0]), (flat.outputs[0], rad.inputs[0]), (sep.outputs[2], width.inputs[0]),
             (rad.outputs["Value"], ratio.inputs[0]), (width.outputs[0], ratio.inputs[1]), (ratio.outputs[0], soft.inputs[0]), (mul.outputs[0], mul2.inputs[0]), (soft.outputs[0], mul2.inputs[1]), (mul2.outputs[0], vol.inputs["Density"]), (vol.outputs[0], o.inputs["Volume"])):
    nt.links.new(x, y)
vol.inputs["Color"].default_value = (.92, .96, 1, 1)
vol.inputs["Anisotropy"].default_value = .35
jet = st.lathe("jet", [(0, 0), (.03, 0), (.16, 1.0), (.42, 2.4), (.85, 4.4), (0, 4.4)], m, 48, (-1.25, -.30, Z + .98))
jet.rotation_euler = (math.radians(8), math.radians(-9), 0)

st.area("key", (-5.5, -4.5, 6.5), (0, 0, 0), (1.6, 3.0), 950, 6500)
st.area("rim", (6.5, 3.6, 4.2), (0, 0, -.6), (.6, 5), 620, 3300)
st.area("dial fill", (.4, -8.5, 3.2), G, (4, 2.2), 170, 5600)
st.area("mist back light", (-3.6, 4.2, 3.6), (-1.6, -.4, 1.2), (1.2, 1.2), 420, 7500)
sc.camera = st.camera((-1.85, -11.5, .35), (-1.85, 0, .0), 46, 2.0, (G[0], G[1] - .3, G[2]))
st.render(sc, out)
