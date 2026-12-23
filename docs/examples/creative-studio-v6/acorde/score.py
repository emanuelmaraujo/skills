"""Turn the simulated collisions into the soundtrack: every note is a bean the camera (or the pour) really shows.

  python score.py contacts.json cues.json
The five cups are tuned to one chord (Gmaj9). Single beans spell it out; the pour plays it all at once; the word names it.
"""
import json
import sys

NOTE = {"c1": 392.0, "c2": 587.3, "c3": 880.0, "c4": 987.8, "c5": 1480.0}
src, out = sys.argv[1:3]
hits = json.load(open(src))["events"]
cues, per = [], {}
for i, h in enumerate(hits):
    t, s, solo = h["t"], h["strength"], h["t"] < 5.9
    base = {"t": round(t, 4), "pan": round(max(-.8, min(.8, h["x"] * .7)), 2), "strength": round(min(1, s), 2), "seed": i}
    if h["surface"] in NOTE:
        n = per[h["surface"]] = per.get(h["surface"], 0) + (0 if solo else 1)
        # an empty cup rings; each bean that lands damps it, so the chord closes as the cups fill
        damp = 1.25 if solo else max(.16, .95 * .93 ** n)
        cues.append({**base, "bus": "cups", "voice": "struck", "freq": NOTE[h["surface"]], "body": "porcelain", "damp": round(damp, 3),
                     "gain": round((-3 if solo else -16) + 8 * (s - .5), 1), "dist": .12 if solo else .3, **({"sync": True} if solo else {})})
        cues.append({**base, "bus": "beans", "voice": "struck", "freq": 2300 + 37 * (i % 23), "body": "wood", "damp": .4, "gain": -13 if solo else -20, "dist": .1 if solo else .3})
    else:
        wood = h["surface"] == "table"
        cues.append({**base, "bus": "beans", "voice": "struck", "freq": (780 if wood else 1900) + 29 * (i % 19), "body": "wood", "damp": .5 if wood else .3,
                     "gain": -9 if solo and wood else -16, "dist": .3})
cues += [
    {"t": 0, "bus": "place", "voice": "room", "seconds": 14, "gain": -37, "why": "kitchen before anyone is up"},
    {"t": 0, "bus": "place", "voice": "room", "seconds": 14, "lo": 1500, "hi": 7000, "color": 1, "gain": -52, "why": "air of the same room"},
    {"t": 6.1, "bus": "beans", "voice": "grains", "seconds": 2.3, "per_second": 95, "lo": 1500, "hi": 5200, "shape": "swell", "strength": .5, "gain": -19, "dist": .35,
     "why": "beans against beans: contacts too small for the simulation"},
    {"t": 6.2, "bus": "beans", "voice": "thud", "freq": 92, "seconds": .5, "gain": -17, "dist": .3, "why": "weight of the pour on the table"},
    {"t": 8.9, "bus": "warm", "voice": "tone", "freq": [98, 146.8, 220, 246.9], "seconds": 5.1, "attack": 2.4, "release": 1.6, "partials": 5, "bright": .42, "gain": -17,
     "why": "the sun reaching the table; same chord, two octaves down"},
]
for k, (f, d) in enumerate(zip((196, 293.7, 440, 493.9, 740), (0, .07, .15, .24, .34))):
    cues.append({"t": 11.42 + d, "bus": "warm", "voice": "pluck", "freq": f, "seconds": 3.2, "bright": .35, "strength": .8, "gain": -9 - k, "pan": round(-.4 + .2 * k, 2), "dist": .3,
                 "why": "the word lands: the five notes in order, once"})
json.dump({"seconds": 14, "target_lufs": -16, "ceiling": -1.5, "fade_out": .7,
           "space": {"size": .45, "seconds": 1.3, "tone": 4600, "predelay": .014},
           "buses": {"cups": {"verb": 2}, "beans": {"gain": 6}, "warm": {"verb": 3}, "place": {"verb": -90}},
           "silences": [{"from": 5.74, "to": 5.86, "db": -9}], "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
