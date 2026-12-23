"""Poster still for a 24-hour locksmith: what you see when you are locked out and the keys are not.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6/chaveiro/scene.py -- <out folder> [samples] [scale %]
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "skills/3d-scene-and-motion-production/scripts"))
import bpy  # noqa: E402
import studio as st  # noqa: E402

out, *rest = sys.argv[sys.argv.index("--") + 1:]
sc = st.reset(24, 1 / 24, (1440, 1800))
st.world(sc, (0.02, 0.03, 0.05), 0.12)
st.quality(sc, "CYCLES", int(rest[0]) if rest else 160, int(rest[1]) if len(rest) > 1 else 100, motion_blur=False)
circle = lambda r, x=0, y=0, n=72, a=0, b=2 * math.pi: [(x + r * math.cos(a + (b - a) * i / n), y + r * math.sin(a + (b - a) * i / n)) for i in range(n)]

paint = st.material("door paint", (0.012, 0.040, 0.037), 0.62, vary=0.05, vary_scale=0.8, bump=0.22, bump_scale=7)
brass = st.material("worn brass", (0.62, 0.40, 0.16), 0.40, 1.0, vary=0.07, vary_scale=3.5, bump=0.06, bump_scale=22)
steel = st.material("key steel", (0.72, 0.70, 0.66), 0.30, 1.0, vary=0.04, vary_scale=5, bump=0.05, bump_scale=30)
wallm = st.material("hall wall", (0.62, 0.36, 0.17), 0.9, vary=0.06, vary_scale=0.6, bump=0.2, bump_scale=8)
red = st.material("tag", (0.62, 0.045, 0.03), 0.45, bump=0.1, bump_scale=30)
hookm = st.material("hook", (0.05, 0.035, 0.03), 0.35, 0.6)


def hole(k=1.0):  # a warded keyhole: round head, flared foot
    r, a = 0.46 * k, math.radians(-62)
    head = [(r * math.cos(t), r * math.sin(t) + .30) for t in [a + (math.pi - 2 * a) * i / 60 for i in range(61)]]
    return head + [(-.40 * k, -1.02 * k), (.40 * k, -1.02 * k)]


door = st.plate("door", [[(-9, -9), (9, -9), (9, 9), (-9, 9)], hole(1.06)], 0.5, 0.0, paint, (0, 0.30, 0))
oval = [(0.98 * math.cos(t), 1.62 * math.sin(t) - .12) for t in [2 * math.pi * i / 120 for i in range(120)]]
st.plate("escutcheon", [oval, hole()], 0.05, 0.035, brass, (0, 0, 0))
for z in (1.18, -1.42):
    s = st.lathe("screw", [(0, .05), (.075, .035), (.085, 0)], brass, 40, (0, -.06, z))
    s.rotation_euler = (math.pi / 2, 0, 0)

# ---- the hall on the other side: warm, near, unreachable
D = 7.0
st.box("wall", (30, 0.2, 24), wallm, 0.01, (0, D + 2.0, 0))
hook = st.lathe("hook plate", [(0, .10), (.24, .08), (.28, 0)], hookm, 48, (0, D + 1.88, 1.35))
hook.rotation_euler = (math.pi / 2, 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=.20, minor_radius=.05, location=(0, D + 1.60, 1.25), rotation=(0, math.pi / 2, 0))
bpy.context.object.data.materials.append(hookm)
bpy.ops.mesh.primitive_torus_add(major_radius=.42, minor_radius=.026, major_segments=96, location=(0, D + 1.52, .80), rotation=(math.pi / 2, 0, .25))
bpy.context.object.data.materials.append(steel)


def key(x, z, tilt, bow, long, cuts, y):
    blade, w = [(-.09, -.05)], .11
    n = len(cuts)
    right = [(w, -.05)] + [p for i, c in enumerate(cuts) for p in ((w - c, -.45 - i * (long - .6) / n), (w - c, -.45 - (i + .55) * (long - .6) / n), (w, -.45 - (i + .8) * (long - .6) / n))] + [(w * .4, -long), (-.05, -long + .06)]
    head = [(bow * math.cos(t), bow * math.sin(t) * .92 + bow * .8) for t in [math.radians(-58) + math.radians(296) * i / 60 for i in range(61)]]
    ob = st.plate("key", [head + blade + right[::-1], circle(.10, 0, bow * 1.28, 32)], .035, .012, steel, (x, y, z), (math.pi / 2, tilt, 0))
    return ob


key(-.16, .02, .22, .40, 1.95, (.05, .09, .03, .08, .05), D + 1.46)
key(.05, .0, -.06, .36, 1.70, (.08, .03, .09, .04), D + 1.38)
tag = st.plate("tag", [[(-.26, 0), (.26, 0), (.26, -.92), (-.26, -.92)], circle(.07, 0, -.13, 32)], .05, .02, red, (.36, D + 1.42, .50), (math.pi / 2, -.34, 0))

# ---- light: one warm lamp inside, a breath of cold corridor outside
st.area("lamp", (-3.2, D - 2.0, 4.2), (0, D + 2, .2), (1.2, 1.2), 900, 2700)
st.area("lamp fill", (3.5, D - 1, -2.5), (0, D + 2, 0), (2, 2), 120, 2400)
st.area("keys", (-1.6, D - 3.6, 1.9), (0, D + 1.5, -.5), (1.4, 1.4), 190, 3000)
st.area("corridor", (-3.6, -1.15, 3.0), (.3, 0, -.4), (.5, 2.4), 16, 7200)
st.area("around the viewer", (1.6, -9.5, 2.6), (0, 0, 0), (3.2, 4.5), 85, 6800)
st.area("corridor low", (3.4, -.9, -3.0), (0, 0, -.6), (.3, 1.6), 5, 6500)
cam = st.camera((0, -7.2, 0.05), (0, 0, 0.0), 50, 1.6, (0, D + 1.45, 0))
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height, cam.data.lens = 36, 36 * 7.2 / 7.7
cam.data.shift_x, cam.data.shift_y = -0.15, -0.13
cam.data.dof.aperture_fstop = 0.9
sc.camera = cam
st.render(sc, out)
