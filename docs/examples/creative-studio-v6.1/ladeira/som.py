"""Sound for LUA EMPRESTADA. The moon is a rubbed wine glass, the cat is one plucked viola line, and the street gives the moon back a window at a time.

  python som.py cues.json [media]     frames are those of scene.py (24 fps, 11.5 s); media holds the instruments (sounds.py instrument ...)
When the string snaps the glass goes out with the moon. Each window that lights then takes one note of the chord it was singing, in major.
"""
import json
import math
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/"
cues = []


def add(f, bus, **k):
    cues.append({"t": round(max(0, (f - 1) / 24), 3), "bus": bus, **k})


viola = lambda f, n, s=.55, g=-3, sec=.9, **k: add(f, "cat", instrument=A + "viola-pizz", note=n, strength=s, gain=g, seconds=sec, release=.5, **k)
bass = lambda f, n, s=.6, g=-4, sec=1.2, **k: add(f, "low", instrument=A + "contrabass-pizz", note=n, strength=s, gain=g, seconds=sec, release=.6, **k)
harp = lambda f, n, s=.5, g=-6, sec=2.2, **k: add(f, "street", instrument=A + "harp", note=n, strength=s, gain=g, seconds=sec, release=1, **k)
glass = lambda f, n, sec, g, **k: add(f, "moon", instrument=A + "wineglass", note=n, strength=.8, gain=g, seconds=sec, dist=.25, **k)
X = lambda f: round(-.45 + .75 * min(1, f / 150), 2)      # the cat crosses the picture
claw = lambda f, g=-13, fr=760: add(f, "feet", voice="struck", body="porcelain", freq=fr + 31 * (f % 7), damp=.1, strength=.35, click=.12, gain=g, pan=X(f), dist=.2, seed=f)

# ---- on the roofs: a paw every 5 frames, a note on each, clay under it
WALK = {3: "D3", 8: "A3", 13: "F3", 18: "A3", 23: "C4",
        39: "F3", 44: "C4", 49: "A3", 54: "C4", 59: "E4",
        78: "G3", 83: "D4", 88: "A#3", 93: "D4", 98: "C#4"}
for i, (f, n) in enumerate(WALK.items()):
    lean = (.62, .46, .54, .48, .58)[i % 5]                                               # front paw, hind paw: no two press alike, and the line lags a hair behind the clay
    viola(f + (.0, .35, .1, .3, .15)[i % 5], n, lean, -5 + 5 * lean, .9, pan=X(f))
    claw(f, -17 + 8 * lean)
for f, n in ((3, "D2"), (39, "F2"), (78, "G2"), (98, "A2")):
    bass(f, n)
for f, n in ((34, ("D4", "A2")), (73, ("F4", "A#1")), (105, ("E4", "A1"))):            # landings: the note arrives with the feet
    viola(f, n[0], .8, 0, .9, pan=X(f), sync=True)
    claw(f, -5, 560)
    add(f, "feet", voice="thud", freq=120, seconds=.14, gain=-13, pan=X(f), dist=.15)
for i, f in enumerate((108, 111, 113.6, 115.8, 117.6)):                                 # it wiggles; it will not wait much longer
    viola(f, "A3", .3 + .1 * i, -9 + 2 * i, .16, pan=.2)
for i, (f, n) in enumerate(((119, "A3"), (120.6, "C#4"), (122.2, "E4"), (123.8, "G4"), (125.4, "A#4"), (127, "C#5"), (128.6, "E5"))):
    viola(f, n, .6, -5 + .3 * i, .5, pan=.25)

# ---- the moon: there from the first frame, too quiet to notice; the cat makes it ring
glass(1, "A5", 5.6, -22, fade_in=1.5, release=1)
glass(98, "D5", 1.6, -17, fade_in=.8, release=.3)
glass(131, ["D5", "A5"], 2.35, -2, fade_in=.12, release=.25, bend=[-.25, .35])           # the weight on the string bends the note as the swing goes over
glass(159, "F5", 1.05, -5, fade_in=.25, release=.12, bend=[.3, -.5])
harp(131, ["D2", "A2", "D3"], .7, 0, 2.2, strum=.03, sync=True)
for f, n in ((138, "F4"), (145, "A4"), (152, "D5"), (159, "E5"), (166, "C#5")):          # a slow rocking song, as long as it lasts
    harp(f, n, .5, -5, 1.4, pan=.3)
bass(145, "A2", .5, -7)
viola(171, "A3", .75, -1, .7, pan=.35, sync=True)
claw(171, -6, 560)
viola(176, "D4", .4, -7, .4, pan=.35)

# ---- the string breaks: a real string, let go while it rises
add(184, "cat", instrument=A + "viola-pizz", note="A4", strength=1, gain=5, seconds=.32, release=.2, bend=[0, 11], pan=.25, sync=True)
add(184, "feet", voice="struck", body="wood", freq=1500, damp=.5, strength=.8, click=.2, gain=-6, pan=.25, dist=.1)
glass(185, ["D5", "A5"], .62, -3, fade_in=.01, release=.6, bend=[0, -4])

# ---- dark. Then wood, and a light, and a note for each
SHUT = {201: ("D3", -.1), 206: ("A2", -.5), 212: ("F#3", .0), 219: ("A3", -.55), 228: ("D3", -.1), 236: ("B3", .1), 262: ("D2", -.3)}
for i, (f, (n, pan)) in enumerate(SHUT.items()):
    for d, g in ((0, 0), (7, -6)):                                                       # leaves unlatch, then reach the wall
        for late, up, soft in ((0, 1, 0), (.45, 1.42, -4)):                              # two leaves, never quite together, dry as planks
            add(f + d + late, "wood", voice="struck", body="wood", freq=(250, 220, 280, 235, 265, 228, 200)[i] * up * (1 if d else 1.3), damp=.55, strength=.6, click=.16, gain=-3 + g + soft, pan=pan, dist=.2, seed=f + d, **({"sync": True} if f in (201, 206) and not d and not late else {}))
    harp(f + 1, n, .5, -5, 3.2, pan=pan)
PANE = {209: "A4", 215: "D5", 224: "F#5", 232: "E5", 243: "A5", 250: "B5"}
for f, n in PANE.items():
    add(f + 1, "street", instrument=A + "handchimes", note=n, strength=.55, gain=-6, seconds=3, release=1.4, pan=-.25, dist=.25)
for f, n, p in ((216, "A2", .3), (239, "D3", .4), (250, "B2", .0)):                       # who turned it off? one neighbour each
    add(f + 6, "who", instrument=A + "bassoon-short", note=n, strength=.55, gain=-5, seconds=.24, release=.1, pan=p, bend=[-2.5, 1.5], dist=.3)
glass(262, ["D5", "A5", "F#5"], 2.2, -7, fade_in=.35, release=.9)
harp(262, ["D2", "A2", "D3", "F#3", "A3"], .6, 0, 2.2, strum=.03)
viola(268, "A3", .4, -5, .4, pan=.3)                                                       # and the cat, who did it, says the last word
viola(271, "D4", .5, -4, .5, pan=.3)
add(1, "place", voice="room", seconds=11.5, color=2, lo=50, hi=420, gain=-40)
json.dump({"seconds": 11.5, "target_lufs": -16, "ceiling": -1.5, "fade_out": .55, "clean": 18, "space": {"room": [7, 13, 8], "walls": "plaster"},
           "buses": {"cat": {"gain": 0, "verb": 1}, "low": {"gain": -1}, "moon": {"gain": 9, "verb": 5}, "street": {"gain": 1, "verb": 3}, "feet": {"verb": -2}, "wood": {"gain": 6, "verb": 2}, "who": {"gain": 3}, "place": {"verb": -90}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
