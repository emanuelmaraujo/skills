"""The soundtrack of "acorde" from its simulated contacts: every cup is one note of Gmaj9, and the word plays the same cups together.

  python score.py contacts.json cues.json [media]      media holds harp/ (sounds.py instrument harp), relative to cues.json

The pour has 300 contacts in 2.7 s. Played in full, or as a recording of a real pour, it is a band of noise (a person rejected that version).
Here some twenty beans that can be told apart are picked from the real contacts and stand in front of the rest; the hand sweeps the cups, so they climb the chord by themselves.
"""
import json
import sys

src, out = sys.argv[1:3]
A = (sys.argv[3] if len(sys.argv) > 3 else "../lib").rstrip("/") + "/"
hits, END, WORD = json.load(open(src))["events"], 13.167, 8.667
CUP = {"c1": 392.0, "c2": 587.33, "c3": 880.0, "c4": 987.77, "c5": 1479.98}
HARP = {"c1": "G3", "c2": "D4", "c3": "A4", "c4": "B4", "c5": "F#5"}
cues = []
add = lambda t, bus, **k: cues.append({"t": round(t, 4), "bus": bus, **k})
cup = lambda t, f, strength, damp, gain, **k: add(t, "cups", voice="struck", body="porcelain", freq=f, strength=round(strength, 2), damp=damp, gain=round(gain, 1), click=k.pop("click", .2), **k)
side = lambda h: round(max(-.7, min(.7, h["x"] * .7)), 2)

last = {}
for i, h in enumerate(hits):
    if h["t"] > 5.2:
        break
    s, f, t = min(1, h["strength"]), CUP.get(h["surface"]), h["t"]
    if f:
        again = t - last.get(f, -9) < .7  # the same bean bouncing: it answers, it does not repeat
        last[f] = t
        cup(t, f, s * (.7 if again else 1), .7 if again else 1.3, (-9 if again else -2) + 8 * (s - .5), pan=side(h), dist=.12, seed=i, **({} if again else {"sync": True}))
        if not again:
            add(t + .015, "music", instrument=A + "harp", note=HARP[h["surface"]], strength=.35, seconds=3, gain=-13, pan=-.15, dist=.35)
    add(t, "wood", voice="struck", body="wood", freq=780 + 29 * i if not f else 2300 + 37 * i, damp=.5 if not f else .4, strength=.5, gain=-9 if not f else -11, pan=side(h), dist=.2, seed=i)

# the pour: the hand sweeps from the first cup to the last, so the real contacts already climb the chord; only the ones that can be told apart are kept
def picked(pool, gap, count):
    """the strongest contacts that leave each other room; the room shrinks as the handful thickens"""
    kept = []
    for h in sorted(pool, key=lambda h: -h["strength"]):
        if len(kept) < count and all(abs(h["t"] - k["t"]) > gap * (1.6 - .9 * min(1, (h["t"] - 5.2) / 2.4)) for k in kept):
            kept.append(h)
    return sorted(kept, key=lambda h: h["t"])


pour = [h for h in hits if h["t"] >= 5.2]
rings, seen = picked([h for h in pour if h["surface"] in CUP], .075, 34), {}
for k, h in enumerate(rings):
    u, s = (h["t"] - rings[0]["t"]) / (rings[-1]["t"] - rings[0]["t"]), min(1, h["strength"])
    n = seen[h["surface"]] = seen.get(h["surface"], 0) + 1
    cup(h["t"], CUP[h["surface"]], .35 + .5 * s, max(.3, .7 * .9 ** n) + .25 * u, -11 + 8 * (s - .5) + 5 * u, pan=side(h), dist=.28 - .13 * u, seed=100 + k)
    add(h["t"], "wood", voice="struck", body="wood", freq=2300 + 37 * (k % 23), damp=.4, strength=.5, gain=-12 + 6 * (s - .5), pan=side(h), dist=.2, seed=150 + k)          # the dry bean, or the cup is only a bell
for k, h in enumerate(picked([h for h in pour if h["surface"] not in CUP], .13, 16)):
    add(h["t"], "wood", voice="struck", body="wood", freq=780 + 29 * (k % 19), damp=.5, strength=.5, gain=-11 + 6 * (min(1, h["strength"]) - .5), pan=side(h), dist=.3, seed=200 + k)
# under them every other contact of the simulation, small and short, as in the version people preferred: it is synthesis, so it brings no recording noise
front, fill = {h["t"] for h in rings}, {}
for i, h in enumerate(pour):
    if h["t"] in front:
        continue
    s, f = min(1, h["strength"]), CUP.get(h["surface"])
    if f:
        n = fill[f] = fill.get(f, 0) + 1
        cup(h["t"], f, s, max(.16, .95 * .93 ** n), -19 + 8 * (s - .5), pan=side(h), dist=.3, seed=400 + i)
    add(h["t"], "wood", voice="struck", body="wood", freq=(2300 + 37 * (i % 23)) if f else 1900 + 29 * (i % 19), damp=.35, strength=round(s, 2), gain=-17, pan=side(h), dist=.3, seed=700 + i)
add(5.3, "wood", voice="thud", freq=92, seconds=.4, gain=-17, dist=.3, why="weight of the handful on the table")
add(6.0, "warm", voice="tone", freq=[98, 146.83], seconds=3.6, attack=2.4, release=1.0, partials=4, bright=.3, gain=-14, why="the chord is already under the beans, unnoticed")

# the word: the five cups at last together, and the harp that has been shadowing them
for k, (f, d) in enumerate(zip(CUP.values(), (0, .05, .1, .16, .23))):
    cup(WORD + d, f, .7, 1.6, (0 if not k else -5) - k * 1.2, pan=round(-.4 + .2 * k, 2), dist=.2, seed=300 + k, **({"sync": True} if not k else {}))
add(WORD, "music", instrument=A + "harp", note=["G2", "D3", "A3", "B3", "F#4", "A4", "D5"], strum=.055, strength=.6, seconds=4.4, release=1.6, gain=0, dist=.25)
add(WORD - .2, "warm", voice="tone", freq=[98, 146.83, 220, 246.94], seconds=4.7, attack=1.6, release=2.0, partials=5, bright=.4, gain=-15, why="the sun on the table")
for t, n, c, g in ((10.21, "D5", "c2", -9), (11.42, "G5", "c1", -10)):  # two notes to leave with; more would talk over the chord
    add(t, "music", instrument=A + "harp", note=n, strength=.45, seconds=2.6, release=1, gain=g + 1, pan=.15, dist=.3)
    cup(t, CUP[c] * (1 if c in ("c4", "c5") else 1), .35, 1.2, g - 6, pan=-.2, dist=.35, seed=int(t * 100))
add(11.43, "music", instrument=A + "harp", note="G2", strength=.5, seconds=1.8, release=.9, gain=-3, dist=.3)
add(0, "place", voice="room", seconds=END, color=2, lo=60, hi=700, gain=-42, why="a kitchen before anyone is up; nothing above 700 Hz, so it cannot hiss")
json.dump({"seconds": END, "target_lufs": -16, "ceiling": -1.5, "fade_out": 1.2, "clean": 18, "space": {"size": .45, "seconds": 1.4, "tone": 4600, "predelay": .014},
           "buses": {"cups": {"verb": 2}, "music": {"gain": 5, "verb": 3}, "wood": {"gain": 4}, "warm": {"verb": 3}, "place": {"verb": -90}},
           "silences": [{"from": 5.1, "to": 5.2, "db": -9}], "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues,", len(rings), "beans ring in the pour, the last at", rings[-1]["t"])
