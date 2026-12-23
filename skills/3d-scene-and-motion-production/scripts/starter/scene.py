"""A running grey block-out: one object arrives, touches another, settles; two shots; contacts exported for the sound.

  python blender_run.py run scene.py -- still OUT 1,30,70      chosen frames, final quality at half size: look here first
  python blender_run.py run scene.py -- draft OUT              the whole film, quick engine, small: judge the timing
  python blender_run.py run scene.py -- final OUT              every frame; stops and resumes; prints the measured cost first

Keep the bones (real sizes, bevels, lights with roles, a camera with a reason, cause before effect).
Replace the object, the place, the light and the story. Delete the GREYBOX line when nothing grey is left.
"""
import math
import sys
import time
from pathlib import Path

import bpy
import studio as st

GREYBOX = True
SIZE, FPS, SECONDS = (__W__, __H__), 24, __S__
mode, out, *rest = sys.argv[sys.argv.index("--") + 1:]
END = round(FPS * SECONDS)
sc = st.reset(FPS, SECONDS, SIZE)

# ---- place: what it stands on, and how dark the rest of the world is
st.world(sc, (0.03, 0.035, 0.045), 0.6)
floor = st.sweep("set", 6, 4, 3, 1.0, st.material("set", (0.30, 0.30, 0.30), 0.7, vary=0.05, bump=0.08, bump_scale=30))

# ---- subject: metres, thickness, rounded edges. Trace the real profile here (radius, height)
grey = st.material("subject", (0.55, 0.55, 0.55), 0.38, vary=0.06, vary_scale=9, bump=0.04)
r = 0.045
ball = st.lathe("ball", [(r * math.sin(math.pi * i / 48), -r * math.cos(math.pi * i / 48)) for i in range(49)], grey, 96)
block = st.box("block", (0.05, 0.05, 0.13), grey, 0.004, (0.10, 0, 0.065))

# ---- action: cause, then effect. Frames from seconds, so the length can change
f = lambda share: max(1, round(share * END))
HIT, REST = f(.22), f(.5)
travel = 0.42
st.key(ball, "location", {1: (0.10 - 0.025 - r - travel, 0, r), HIT: (0.10 - 0.025 - r, 0, r), REST: (0.10 - 0.025 - r - .10, 0, r)}, "SINE", "EASE_OUT")
st.key(ball, "rotation_euler", {1: (0, 0, 0), HIT: (0, travel / r, 0), REST: (0, (travel - .10) / r, 0)}, "SINE", "EASE_OUT")
for curve in st.curves(ball):
    curve.keyframe_points[0].interpolation = "LINEAR"      # it must still be moving when it hits
# tips on its own edge, never on its centre: a mass shows where it is standing
st.tip(block, {HIT: 0, HIT + 5: .20, HIT + 12: -.09, HIT + 18: .04, HIT + 24: 0}, half=.025, height=.065)

# ---- light by role: a key that explains the place, an edge, a dark side you chose
st.area("key", (-1.1, -0.7, 1.3), (0, 0, .05), (.5, .5), 24, 4200)
st.area("edge", (.9, 1.0, .7), (.05, 0, .06), (.15, .9), 16, 6500)

# ---- camera: one intention per shot. Low and near = the object is large and matters
wide = st.camera((-0.10, -0.95, 0.16), (-0.08, 0, 0.055), 70, 4.0, (0, 0, .05), "wide")
close = st.camera((0.42, -0.50, 0.10), (0.06, 0, 0.065), 95, 2.8, (0.08, 0, .06), "close")
st.move_camera(wide, {1: ((-.14, -.95, .16), (-.10, 0, .055)), HIT: ((-.08, -.90, .15), (-.04, 0, .055))})
st.move_camera(close, {HIT: ((.42, -.50, .10), (.06, 0, .065)), END: ((.36, -.46, .13), (.04, 0, .06))})
sc.camera = wide
st.cut(1, wide)
st.cut(HIT + 2, close)          # cut on the reaction, two frames after the contact
# keep what is heard: python soundkit.py render cues.json --out mix.wav
print("CONTACTS", {"hit": round((HIT - 1) / FPS, 3), "rest": round((REST - 1) / FPS, 3)})

# ---- cost, then picture
if mode == "still":
    st.quality(sc, "CYCLES", 64, 50)
    st.render(sc, out, [int(x) for x in rest[0].split(",")])
elif mode == "draft":
    st.quality(sc, "EEVEE", 16, 40)
    st.render(sc, out)
else:
    print("device", st.quality(sc, "CYCLES", int(rest[0]) if rest else 96, 100))
    t = time.time()
    st.render(sc, out, [HIT])
    each = time.time() - t
    print(f"one frame took {each:.0f}s; {END} frames need about {each * END / 60:.0f} min", flush=True)
    st.render(sc, out)
