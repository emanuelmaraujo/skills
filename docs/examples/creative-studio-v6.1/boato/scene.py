"""BOATO ("rumour"): one piece turns, tells its neighbours, and the whole field turns. One does not. 10 s, 16:9, Geometry Nodes.

  python skills/3d-scene-and-motion-production/scripts/blender_run.py run docs/examples/creative-studio-v6.1/boato/scene.py -- draft|final|cycles OUT [frames]
The spread is a shortest path over the neighbour graph with uneven patience, so it runs in filaments, as gossip does, and never as a ring.
Each piece turns away from the one that told it.
"""
import heapq
import math
import random
import sys

import bpy
import studio as st

mode, out, *rest = sys.argv[sys.argv.index("--") + 1:]
sc = st.reset(24, 11, (1920, 1080))
END = sc.frame_end
rng = random.Random(12)

# ---- people: a hexagonal field, a little untidy
NX, NY = 104, 74
pts, index = [], {}
for j in range(NY):
    for i in range(NX):
        index[i, j] = len(pts)
        pts.append((i - NX / 2 + .5 * (j % 2) + rng.uniform(-.03, .03), (j - NY / 2) * .866 + rng.uniform(-.03, .03), rng.uniform(-.02, .02)))


def near(i, j):
    odd = j % 2
    for di, dj in ((1, 0), (-1, 0), (odd, 1), (odd - 1, 1), (odd, -1), (odd - 1, -1)):
        if (i + di, j + dj) in index:
            yield i + di, j + dj


FIRST, NO = (43, 30), (62, 40)          # who starts it, who will not pass it on
cost = {k: rng.choice((.12, .3, .8, 1, 2.2, 6)) for k in index}   # patience: some tell at once, some sit on it
dist, told, heap = {FIRST: 0.0}, {}, [(0.0, FIRST)]
while heap:
    d, k = heapq.heappop(heap)
    if d > dist[k] or k == NO:
        continue
    for n in near(*k):
        nd = d + cost[k] * rng.uniform(.8, 1.2)
        if nd < dist.get(n, 1e9):
            dist[n], told[n] = nd, k
            heapq.heappush(heap, (nd, n))
top = sorted(dist.values())[int(len(dist) * .97)]
START, SPAN = 4, 176
arrive, axis, stay, ret = [0.0] * len(pts), [0.0] * len(pts), [0.0] * len(pts), [9999.0] * len(pts)
for k, i in index.items():
    arrive[i] = START + SPAN * (dist[k] / top) ** .62 + (9 if dist[k] else 0)
    a, b = pts[index[told.get(k, (k[0] - 1, k[1]))]], pts[i]
    axis[i] = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
no = index[NO]
around = sorted(near(*NO), key=lambda n: dist[n])
arrive[no], stay[no] = arrive[index[around[0]]] + 5, 1.0
friend = index[NO[0] + 1, NO[1]]       # the first to turn back
ret[friend] = 208
ret[index[NO[0] - 1, NO[1]]] = 238

# ---- the piece: a lacquered disc, bone on one face, cobalt on the other, on a thin pin
bone = st.material("bone", (0.84, 0.80, 0.71), 0.36, vary=0.04, vary_scale=3, Coat_Weight=0.4, Coat_Roughness=0.2)
blue = st.material("cobalt", (0.012, 0.035, 0.42), 0.34, vary=0.06, vary_scale=3, Coat_Weight=0.5, Coat_Roughness=0.2)
R, T = .455, .045
prof = st.rounded_profile([(0, -T), (R, -T), (R, T), (0, T)], .022, 4)
disc = st.lathe("disc", prof, bone, 48)
disc.data.materials.append(blue)
for p in disc.data.polygons:
    p.material_index = int(p.center.z < 0)
disc.location.z = -50
H = .62


def turning(a):
    told_ = ((a.frame - a.arrive) / 11).back(1.9)
    regret = ((a.frame - a.ret) / 15).back(1.6)
    since = (a.frame - a.arrive).max(0.0)
    push = (since * .62).sin() * (since * -.045).exp() * .50   # pressed by everyone, does not turn
    return a.axis, (told_ - regret) * math.pi * (1 - a.stay) + push * a.stay


st.crowd("field", [(x, y, H + z) for x, y, z in pts], {"arrive": arrive, "axis": axis, "stay": stay, "ret": ret}, disc, turn=turning)
pin = st.lathe("pin", [(0, 0), (.02, 0), (.02, H), (0, H)], st.material("pin", (.5, .42, .36), .4), 10)
pin.location.z = -50
st.crowd("pins", [(x, y, 0) for x, y, _ in pts], {"arrive": arrive}, pin)
st.box("ground", (260, 260, .2), st.material("ground", (0.70, 0.40, 0.34), 0.75, vary=.05, vary_scale=.08, bump=.15, bump_scale=8), .01, (0, 0, -.1))

# ---- one low sun: the shadow says which way each piece is facing
st.world(sc, (0.55, 0.68, 0.95), 0.30)
st.sun((-10, 7, 5.6), (0, 0, 0), 5.4, 4300, .7)

# ---- a crane that starts at one ear and ends over the town; then we go down to the one who did not
x0, y0, _ = pts[index[FIRST]]
xn, yn, _ = pts[no]
a = st.camera((x0 - 1.2, y0 - 5.2, 3.4), (x0, y0, H), 50, .10, name="crane")
st.move_camera(a, {1: ((x0 - .9, y0 - 4.0, 2.7), (x0 + .1, y0 + .25, H)), 18: ((x0 - 1.0, y0 - 4.6, 3.3), (x0 + .15, y0 + .3, H)),
                   176: ((xn - 9, yn - 31, 38), (xn - 6, yn - 1.0, 0))}, ease="SINE")
b = st.camera((xn + 1.4, yn - 4.6, 2.5), (xn, yn, H), 85, .09, name="stay")
st.move_camera(b, {170: ((xn + 1.9, yn - 8.2, 4.6), (xn, yn, H)), END: ((xn + .9, yn - 6.6, 4.1), (xn + .1, yn, H))})
sc.camera = a
st.cut(1, a)
st.cut(177, b)
print("events", {"first": START / 24, "last": round((START + SPAN + 9) / 24, 2), "refusal": round(arrive[no] / 24, 2), "return": [208 / 24, 238 / 24], "cut": 176 / 24})
if mode == "sound":
    import json
    json.dump(sorted(round(v / 24, 3) for v in arrive), open(out, "w"))
else:
    cyc = mode == "cycles"
    st.quality(sc, "CYCLES" if cyc else "EEVEE", 64 if cyc else 16 if mode == "draft" else 64, 34 if mode == "draft" else 100, exposure=.75, look="AgX - Punchy")
    st.render(sc, out, [int(x) for x in rest[0].split(",")] if rest else None)
