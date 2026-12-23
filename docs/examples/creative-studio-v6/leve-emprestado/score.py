"""Soundtrack for "leve emprestado": the walk is the metronome. Every step that lands plays the next note of the tune.

  python score.py events.json cues.json      (events.json comes from film.py events)
"""
import json
import sys

ev = json.load(open(sys.argv[1]))["events"]
D, E, FS, A, B = 293.66, 329.63, 369.99, 440.0, 493.88
TUNE = {"night": [D / 2, A, FS, E, B / 2, FS, E, D], "sea": [D / 2, A / 2, D, E, A], "moon": [B * 2, FS * 2, E * 2, A * 2, D * 2], "dawn": [D / 2, FS, A, B, A]}
cues, n = [], {}
for e in ev:
    t, near = e["t"], e.get("foot") == "near"
    add = lambda **k: cues.append({"t": round(t + k.pop("late", 0), 4), **k})
    if e["kind"] == "step":
        w = e["world"]; i = n[w] = n.get(w, -1) + 1; f = TUNE[w][i % len(TUNE[w])]; p = -.12 if near else .12
        if w in ("night", "dawn"):
            add(bus="tune", voice="pluck", freq=f, seconds=1.7, bright=.45, strength=.75, gain=-8, pan=-.2, dist=.25)
            if i % 4 == 0: add(bus="tune", voice="pluck", freq=D / 4 if i % 8 == 0 else B / 4, seconds=2.4, bright=.3, strength=.8, gain=-8, dist=.2)
            add(bus="feet", voice="thud", freq=118 if near else 108, seconds=.13, gain=-13, pan=p, sync=True, dist=.15, why="heel")
            add(bus="feet", voice="struck", freq=640 if near else 590, body="wood", damp=.35, strength=.4, gain=-16, pan=p, dist=.15)
            if w == "night": add(bus="feet", voice="grains", seconds=.13, per_second=230, lo=1400, hi=6500, size=.007, shape="fall", gain=-13, pan=p, dist=.2, late=.012, why="wet pavement")
        elif w == "sea":
            add(bus="sea", voice="struck", freq=f, body="marimba", strength=.45, gain=-6, pan=p * 2, dist=.45, sync=True)
            add(bus="feet", voice="grains", seconds=.4, per_second=90, lo=300, hi=1500, size=.012, shape="fall", gain=-15, pan=p, dist=.55, why="sand that takes its time")
        else:
            add(bus="moon", voice="struck", freq=f, body="bell", strength=.35, gain=-10, pan=.35 if near else -.35, dist=.75, sync=True)
            add(bus="feet", voice="thud", freq=66, seconds=.3, gain=-14, dist=.5, why="felt through the boot, not heard in air")
    elif e["kind"] == "turn":
        cues.append({"t": round((t + e["until"]) / 2, 3), "bus": "page", "voice": "air", "seconds": 1.15, "lo": 420, "hi": 6500, "peak": .5, "gain": -9, "pan": .3, "dist": .15, "why": "a page the size of a street"})
        cues.append({"t": t - .25, "bus": "page", "voice": "grains", "seconds": .8, "per_second": 120, "lo": 2200, "hi": 8000, "size": .003, "shape": "swell", "gain": -20, "dist": .1, "why": "paper fibre"})
    elif e["kind"] == "shut":
        add(bus="page", voice="thud", freq=135, seconds=.2, gain=-5, dist=.15, sync=True); add(bus="page", voice="struck", freq=410, body="wood", damp=.5, strength=.7, gain=-9, dist=.2)
        for k in range(5): add(late=.32 + k * .11, bus="whale", voice="struck", freq=880 + 60 * (k % 2), body="wood", damp=.25, strength=.3, gain=-17, dist=.1, why="the tail on the cover")
    elif e["kind"] == "pop":
        for k, f in enumerate((A, D * 2, FS * 2, A * 2, B * 2)): add(late=k * .075, bus="whale", voice="struck", freq=f, body="marimba", strength=.5 + .06 * k, gain=-8, pan=-.1 + .1 * k, dist=.2, sync=k == 0)
        add(late=.55, bus="whale", voice="air", seconds=.9, lo=700, hi=3800, gain=-19, pan=-.4, dist=.3, why="once round the head")
    elif e["kind"] == "pocket":
        for k, f in enumerate((A, FS, D)): add(late=-.14 + k * .07, bus="whale", voice="struck", freq=f, body="marimba", strength=.5, gain=-8, pan=-.1, dist=.2)
        for k, (f, d) in enumerate(((D / 4, 0), (A / 2, .06), (FS, .13), (E * 2, .22))): add(late=.3 + d, bus="tune", voice="pluck", freq=f, seconds=2, bright=.4, gain=-6 - k, pan=-.3 + .2 * k, dist=.3, why="home")
    elif e["kind"] == "pat":
        add(bus="feet", voice="thud", freq=165, seconds=.1, gain=-13, dist=.1, sync=True); add(bus="feet", voice="grains", seconds=.09, per_second=300, lo=900, hi=4000, size=.005, gain=-20, dist=.1)
cues += [
    {"t": 0, "bus": "rain", "voice": "grains", "seconds": 4.9, "per_second": 900, "lo": 1800, "hi": 9000, "size": .003, "gain": -17, "dist": .4, "why": "rain on stone"},
    {"t": 0, "bus": "rain", "voice": "room", "seconds": 4.9, "color": 1, "lo": 250, "hi": 6500, "gain": -19},
    {"t": 3.7, "bus": "sea", "voice": "room", "seconds": 4.6, "color": 1.9, "lo": 45, "hi": 420, "gain": -13}, {"t": 4.0, "bus": "sea", "voice": "tone", "freq": [D / 4, A / 4, E / 2], "seconds": 4.4, "attack": 1.2, "partials": 4, "gain": -14},
    {"t": 5.0, "bus": "sea", "voice": "tone", "freq": [D / 2, D / 2 * 1.19], "seconds": 1.9, "attack": .7, "release": .9, "partials": 3, "bright": .25, "drift": .03, "gain": -20, "dist": .9, "why": "the large one passing"},
    {"t": 7.4, "bus": "moon", "voice": "tone", "freq": [B / 2, FS, E * 2], "seconds": 4.2, "attack": 1.6, "release": 1.4, "partials": 2, "bright": .2, "gain": -20},
    {"t": 0, "bus": "place", "voice": "room", "seconds": 18, "gain": -42}, {"t": 11.2, "bus": "place", "voice": "room", "seconds": 6.8, "color": 1.2, "lo": 300, "hi": 3500, "gain": -40, "why": "street after rain"},
]
json.dump({"seconds": 18, "target_lufs": -15, "ceiling": -1.5, "fade_out": .5, "space": {"size": .6, "seconds": 1.9, "tone": 4800, "predelay": .018},
           "buses": {"tune": {"gain": 4}, "feet": {"gain": 12, "verb": -4}, "sea": {"gain": -1, "eq": [40, 1900], "verb": 3}, "moon": {"gain": -11, "verb": 3}, "rain": {"gain": 12, "verb": -12}, "page": {"gain": 12, "verb": -3}, "whale": {"gain": 3}, "place": {"verb": -90}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(sys.argv[2], "w"), indent=1)
print(len(cues), "cues")
