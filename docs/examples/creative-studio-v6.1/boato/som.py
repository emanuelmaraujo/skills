"""Sound for BOATO. A rumour is a tune told from ear to ear: four notes, and every telling gets one of them wrong.

  python chegadas.py scene.py chegadas.json;  python som.py chegadas.json cues.json [media]
One marimba. The tellings come closer and closer, shorter and shorter, until nobody remembers the tune. Cut: the piece that did not turn still has it.
"""
import json
import random
import sys

src, out = sys.argv[1:3]
A = (sys.argv[3] if len(sys.argv) > 3 else "../lib").rstrip("/") + "/"
told = [e for e in json.load(open(src)) if e[0] < 7.25]
rng, cues = random.Random(5), []
SCALE = [45, 48, 50, 52, 55, 57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84]   # A minor pentatonic with its fourth: any crowd of these agrees
TUNE = [57, 60, 64, 62]                                                               # lá dó mi ré: ends on a question
add = lambda t, bus, **k: cues.append({"t": round(t, 3), "bus": bus, **k})
note = lambda t, m, s, g, sec=.8, **k: add(t, "tune", instrument=A + "marimba", note=m, strength=round(min(1, s), 2), gain=round(g, 1), seconds=sec, release=min(.3, sec * .6), **k)
click = lambda t, g, f, pan=0.0, **k: add(t, "turn", voice="struck", body="wood", freq=f, damp=.55, strength=.5, click=.12, gain=round(g, 1), pan=pan, dist=.15, **k)

circles, t, step = [list(TUNE)], told[0][0], .2                                       # first one circle of talkers, then three, high, middle and low
k, last = 0, -9
while t < 7.2:
    u = max(0, (t - 1.2) / 6.0)
    who = min((e for e in told if e[0] >= t - .02), key=lambda e: e[0])                # a piece that really turns now
    t = who[0]
    if u > .3 and len(circles) < 3:
        circles.append([m + (12 if len(circles) == 1 else -12) for m in circles[0]])
    say = circles[k % len(circles)]
    pan = round(max(-.75, min(.75, (who[1] - 43) / 40)), 2)
    keep = 4 if u < .45 else 3 if u < .75 else 2                                        # late tellings lose the end of the story
    loud = -11 + 11 * u + (5 if k == 0 else 0)
    click(t, -9 - 4 * u, 620 + 60 * rng.randint(0, 9), pan)
    haste, stress = rng.uniform(.7, 1.35) if k else 1, rng.randrange(keep) if k else 0         # nobody tells it at the same speed, or leans on the same word
    for i, m in enumerate(say[:keep]):
        slip = rng.gauss(0, .012) if k else 0
        note(t + i * step * haste * (1 - .5 * u) + slip, m, .36 + .36 * u + (.2 if i == stress else rng.uniform(-.06, .06)), loud - (0 if i == stress else rng.uniform(2, 6)), .9 - .55 * u, pan=pan, dist=round(.1 + .2 * u, 2))
    j = rng.randrange(4)                                                                # the next one heard it nearly right
    near = SCALE.index(min(SCALE, key=lambda s: abs(s - say[j])))
    say[j] = SCALE[max(0, min(len(SCALE) - 1, near + rng.choice((-2, -1, 1, 2)) + (1 if rng.random() < .35 * u else 0)))]
    t += (1.05, .62, .5, .42, .36, .31)[k] if k < 6 else max(.085, .28 - .205 * u) * rng.uniform(.7, 1.35)
    k += 1
print(k, "tellings")
for i in range(9):                                                                      # what was talk becomes a march
    v = i / 8
    add(4.33 + sum(.42 - .022 * q for q in range(i)), "low", instrument=A + "contrabass-pizz", note=("A1", "A1", "E2", "A1", "G1", "G1", "D2", "E2", "E2")[i], strength=round(.4 + .5 * v, 2), gain=round(-9 + 8 * v, 1), seconds=.45, release=.2)

# ---- the cut: one that did not turn. The tune, whole, for the first time since the start
CUT = 7.333
for i, m in enumerate(TUNE):
    note(CUT + .34 + i * .21, m, .5, -1, 1.3, dist=.05, **({"sync": True} if not i else {}))
for t0, voices, f in ((8.625, (-5, -12), 700), (9.875, (12, -12), 860)):                # frames 208 and 238: a neighbour turns back, and has to be told again
    click(t0, -5, f, .2, sync=True)
    click(t0 + .36, -10, f * .8, .2)
    if t0 < 9:
        for i, m in enumerate(TUNE):
            note(t0 + .1 + i * .21, m, .5, -2, 1.2, pan=-.12)
            note(t0 + .1 + i * .21, (52, 57, 60, 57)[i], .45, -5, 1.2, pan=.25)
    else:
        for i, m in enumerate((57, 60, 64)):
            note(t0 + .1 + i * .16, m, .55, -1, 1.0, pan=-.12)
            note(t0 + .1 + i * .16, m + 12, .45, -7, 1.0, pan=.25)
        for m, g in ((45, 0), (57, -1), (64, -2), (69, -3)):                            # not a question any more
            note(t0 + .1 + .5, m, .6, g, 1.0)
        add(t0 + .6, "low", instrument=A + "contrabass-pizz", note="A1", strength=.6, gain=-3, seconds=1.0, release=.6)
add(0, "place", voice="room", seconds=11, color=2, lo=50, hi=420, gain=-42)
json.dump({"seconds": 11, "target_lufs": -16, "ceiling": -1.5, "fade_out": .4, "clean": 18, "space": {"room": [9, 12, 5], "walls": "plaster"},
           "buses": {"tune": {"gain": 0, "verb": -1}, "turn": {"gain": 2, "verb": -2}, "low": {"gain": 0, "verb": -4}, "place": {"verb": -90}},
           "silences": [{"from": 7.36, "to": 7.6, "db": -14}], "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
