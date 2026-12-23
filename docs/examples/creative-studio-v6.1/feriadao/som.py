"""Sound for FERIADAO. A batucada played on the sardine tin itself: each umbrella that opens is one more player, until the tin is full.

  python som.py cues.json [media]     seconds of scene.py: 43 umbrellas .96-4.46, the late one hops 4.88 5.13 5.38 5.63 and opens his at 6.54
Beat: 120 to the minute, a sixteenth is 3 frames, so the picture and the band share one grid. The band stops dead when he shows up, and takes him in at the end.
The tin is synthetic; pandeiro, shaker, bongo, bass, marimba and crowd are recordings.
"""
import json
import random
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/"
M = (sys.argv[3] if len(sys.argv) > 3 else "../../motion/audio").rstrip("/") + "/"             # percussion and crowd, same archive
POPS = [float(x) for x in "0.958 1.292 1.5 1.625 1.792 1.875 2.0 2.125 2.208 2.292 2.417 2.5 2.583 2.667 2.75 2.792 2.875 2.958 3.042 3.083 3.167 3.25 3.292 3.375 3.417 3.5 3.542 3.625 3.667 3.75 3.792 3.875 3.917 3.958 4.042 4.083 4.125 4.208 4.25 4.292 4.333 4.417 4.458".split()]
S, STOP, HIS = .125, 4.75, 6.54
rng = random.Random(4)
cues = []
add = lambda t, bus, **k: cues.append({"t": round(max(0, t), 4), "bus": bus, **k})
late = lambda s=.004: rng.gauss(0, s)
flap = lambda t, g, tune=0, p=0, **k: add(t, "cloth", file=A + "sfx/objumbr-cu-flap-open.flac", level=True, gain=g, tune=tune, pan=p, dist=.15, hit=.25, **k)


def tin(t, f, g, s=.6, p=0, d=.07):
    """a tap on a small open can: a thin plate, stopped at once by what is in it"""
    add(t, "tin", voice="struck", body="metal", freq=f, damp=d, strength=min(1, s), click=.25, gain=g, pan=p, dist=.08, seed=rng.randrange(999))


def play(name, t, s, soft=0):
    """one stroke of one player at sixteenth s of a two-second bar"""
    t, acc = t + late(.006) + (0, .006, -.012, -.02)[s % 4], (1 if s % 4 == 0 else .72 if s % 2 == 0 else .55)
    g = lambda base: round(base + 8 * (acc - .8) + soft + rng.uniform(-1, 1), 1)
    if name == "low tin":
        tin(t, 415, g(-3), .7, -.1, .1)
    elif name == "high tin":
        tin(t, 930 if s in (3, 11) else 1110, g(-6), .6, .3, .05)
    elif name == "shaker":
        add(t, "perc", file=M + "muscperc-cu-egg-shakers-shaking.flac", take=[0, 1, 4, 6], gain=g(-13), pan=-.4, dist=.15, seconds=.12)
    elif name == "bongo":
        add(t, "perc", file=M + "muscperc-cu-bongo-small-hit.flac", take="next", seconds=.25, gain=g(-3), pan=.25, dist=.15, tune=0 if s % 4 else -3)
    elif name == "pandeiro":
        add(t, "perc", file=M + "muscperc-cu-tambourine-hits-x5.flac", take="next", seconds=.2, gain=g(-5), pan=-.2, dist=.15)
    elif name == "bass":
        add(t, "low", instrument=A + "contrabass-pizz", note={0: "D2", 6: "A2", 8: "G2", 14: "C#2"}[s], strength=.7, gain=soft, seconds=.42, release=.12, dist=.1)
    elif name == "tune":
        add(t, "tune", instrument=A + "marimba", note={0: ["F#4", "A4"], 3: ["F#4", "A4"], 6: ["E4", "G4"], 8: ["G4", "B4"], 10: ["G4", "B4"], 13: ["E4", "C#5"]}[s], strength=.4 + .3 * acc, gain=-2 + soft, seconds=.5, pan=.1, dist=.15)


BAR = {"low tin": (0, 6, 8, 14), "high tin": (2, 3, 7, 10, 11, 15), "shaker": (0, 2, 3, 4, 6, 7, 8, 10, 11, 12, 14, 15), "bongo": (3, 4, 7, 11, 12, 15), "bass": (0, 6, 8, 14),
       "pandeiro": (4, 12, 7, 15), "tune": (0, 3, 6, 8, 10, 13)}
JOINS = {"low tin": 0, "high tin": 2, "shaker": 5, "bongo": 8, "bass": 12, "pandeiro": 17, "tune": 21}             # which umbrella brings each player
# ---- the first one has the beach to himself
flap(.2, 0, 0, .1)
add(.42, "tune", instrument=A + "marimba", note="A4", strength=.4, gain=-5, seconds=.8, dist=.2)
for k, t in enumerate(POPS):                                                                  # everybody knocks as they arrive; the more there are the less each one is heard
    p = round(rng.uniform(-.7, .7), 2)
    tin(t, 620 * 2 ** (rng.choice((0, 2, 4, 7, 9, 12)) / 12), -4 - 13 * k / 42, .6, p, .08)
    if k < 8:                                                                                 # forty cloths flapping are a hiss
        flap(t, -7 - .8 * k, rng.choice((-3, -1, 2, 4)), p)
for name, k in JOINS.items():
    n = round(POPS[k] / S)
    for i in range(n, round(STOP / S)):
        if i % 16 in BAR[name]:
            play(name, i * S, i % 16, soft=-2 + 2.5 * min(1, (i - n) / 12))
# ---- the crowd: one more ring of voices every second; it hushes with the band
for t, g in ((.9, -24), (1.9, -19), (2.8, -15), (3.6, -11)):
    add(t, "crowd", **{"file": M + "ambpubl-crowd-walla-at-outdoor-farmers-market.flac", "in": 6 + 9 * t, "out": 6 + 9 * t + STOP + .06 - t, "level": True, "gain": g, "eq": [200, 6000], "fade_in": .7, "fade_out": .07, "dist": .3})
play("low tin", STOP, 0), play("pandeiro", STOP, 0), play("bass", STOP, 0)                      # and STOP
# ---- him, alone: four hops and what he carries
for i, t in enumerate((4.88, 5.13, 5.38, 5.63)):
    add(t - .045, "him", instrument=A + "bassoon-short", note=("D3", "F#3", "E3", "A2")[i], strength=.5, gain=-3, seconds=.24, release=.12, pan=round(-.6 + .12 * i, 2), dist=.1)
    add(t, "him", voice="struck", body="wood", freq=300 + 40 * (i % 2), damp=.7, strength=.4, gain=-6, pan=round(-.6 + .12 * i, 2), dist=.1, seed=i, **({"sync": True} if i in (0, 3) else {}))
add(6.02, "him", instrument=A + "bassoon-short", note="C#3", strength=.35, gain=-7, seconds=.2, release=.08, bend=[0, 1.2], pan=-.25, dist=.1)          # is there room?
# ---- his umbrella, and the whole tin answers
flap(HIS, 3, -2, -.2, sync=True)
tin(HIS, 415, 0, .9, -.2, .12)
for dt, names in ((.23, ("low tin", "bongo")), (.355, ("high tin",)), (.48, ("low tin", "pandeiro", "bongo"))):
    for n in names:
        play(n, HIS + dt, 0 if n != "high tin" else 2, 2)
add(HIS + .48, "low", instrument=A + "contrabass-pizz", note="D2", strength=.8, gain=1, seconds=.5, release=.3)
add(HIS + .48, "tune", instrument=A + "marimba", note=["D4", "F#4", "A4", "D5"], strength=.7, gain=1, seconds=.6, release=.3)
add(HIS + .48, "tune", instrument=A + "vibraphone", note="A5", strength=.55, gain=-5, seconds=.6, release=.3, pan=.3)
add(HIS + .1, "crowd", **{"file": M + "ambpubl-crowd-walla-at-outdoor-farmers-market.flac", "in": 40, "out": 40.9, "level": True, "gain": -13, "eq": [200, 6000], "fade_in": .3, "fade_out": .3, "dist": .3})
add(0, "place", voice="room", seconds=7.5, color=2, lo=60, hi=500, gain=-42)
json.dump({"seconds": 7.5, "target_lufs": -16, "ceiling": -1.5, "fade_out": .1, "clean": 14, "space": {"room": [4, 5.5, 3], "walls": "wood"},
           "buses": {"cloth": {"gain": 3, "verb": -6}, "tin": {"verb": 0}, "perc": {"verb": -1}, "low": {"gain": -2, "verb": -12}, "tune": {"gain": 3, "verb": 1}, "crowd": {"gain": 4, "verb": -20}, "him": {"gain": 5, "verb": -3}, "place": {"verb": -90}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
