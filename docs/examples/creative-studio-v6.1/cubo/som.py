"""Sound for ALEA. Dry and few: a pigeon, a die, and what it does to its weight. No music.

  python som.py cues.json [media]     seconds of scene.py: steps .33 .75 1.17 1.5, peck 2.5, swallow 3.17, cube 4.96, looks 5.5, falls 7.38, blinks 7.92
The die is one recording followed through three places: on the stone, inside the bird, and at last as the bird itself.
"""
import json
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/sfx/"
DIE, COO, CORK, GLUG = A + "gamemisc-cu-dice-rolls-on-wooden-surface.flac", A + "r01-28-pigeon-coos.flac", A + "foodgware-champagne-cork-pops-x5.flac", A + "watrbubl-bubble-glugs-multiple-short-01.flac"
cues = []
add = lambda t, bus="dry", **k: cues.append({"t": round(t, 3), "bus": bus, **k})
clay = lambda t, f, g, p, s=.5, d=.5, **k: add(t, voice="struck", body="wood", freq=f, damp=d, strength=s, click=.12, gain=g, pan=p, dist=.15, seed=int(t * 97), **k)
coo = lambda t, a, b, g, **k: add(t, "bird", **{"file": COO, "in": a, "out": b, "level": True, "clean": 16, "eq": [220, 4000], "gain": g, "dist": .12, "fade_in": .02, "fade_out": .05, **k})

for i, (t, p) in enumerate(((.33, -.5), (.75, -.35), (1.17, -.2), (1.5, -.1))):                 # clay feet: small, light, a little pleased
    clay(t, 430 + 35 * (i % 2), -5, p, .55, .5, **({"sync": True} if i in (0, 2) else {}))
    clay(t + .035, 820 + 50 * i, -14, p, .35, .4)
coo(1.62, .85, 1.55, -5, pan=-.05)                                                             # what is this?
add(2.5, file=DIE, take=0, seconds=.22, gain=1, pan=.12, dist=.08, sync=True)                    # beak on bone
clay(2.5, 300, -5, .12, .7)
add(2.68, file=DIE, take=1, seconds=.12, gain=-10, pan=.12, tune=3, dist=.1)                     # it chatters in the beak
add(3.17, "bird", file=GLUG, take=0, gain=1, tune=-2, dist=.05, eq=[90, 3500], sync=True)                    # gulp
for i, t in enumerate((3.42, 3.6, 3.82, 4.1, 4.42)):                                            # and down it goes, one rib at a time
    add(t, "belly", file=DIE, take=[1, 2, 0], seconds=.13, gain=-2 - i * .6, tune=-2 - 1.5 * i, eq=[90, 3000 - 430 * i], dist=.1)
# nothing for half a second
add(4.96, file=CORK, take=0, seconds=.2, gain=-3, tune=-3, dist=.05, eq=[90, 6000], sync=True)                 # a cube
add(4.965, "heavy", voice="thud", freq=92, seconds=.22, strength=.9, gain=-7)
add(5.22, "belly", file=DIE, take=0, seconds=.16, gain=-7, tune=-12, eq=[80, 1500])
for t in (5.67, 5.73):
    clay(t, 1500, -15, 0, .3, .5)
coo(6.0, .85, 1.55, -3, tune=-9, eq=[120, 1600])                                                 # the same question from inside a box
# it tips in silence, then lands on a face, like any die
add(7.38, "heavy", voice="thud", freq=66, seconds=.75, strength=1, gain=5, sync=True)
add(7.38, file=DIE, take=0, seconds=.4, gain=1, tune=-14, dist=.08, eq=[60, 4000])
clay(7.385, 190, 5, 0, 1, 2.2)
for i, (t, p) in enumerate(((7.47, .5), (7.52, -.4), (7.6, .7))):                               # the paving stones jump
    clay(t, 900 + 170 * i, -13 - 2 * i, p, .4, .5)
for t in (7.92, 7.98):                                                                          # blink
    clay(t, 1500, -9, 0, .35, .5)
json.dump({"seconds": 8.333, "target_lufs": -18, "ceiling": -1.5, "fade_out": .08, "space": {"room": [4, 5, 2.8], "walls": "wood"},
           "buses": {"dry": {"gain": 0, "verb": -4}, "bird": {"gain": 0, "verb": -4}, "belly": {"gain": 6, "verb": -10}, "heavy": {"gain": 3, "verb": -8}, "set": {"verb": -90}},
           "cues": sorted([*cues, {"t": 0, "bus": "set", "voice": "room", "seconds": 8.4, "color": 2, "lo": 60, "hi": 500, "gain": -44}], key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
