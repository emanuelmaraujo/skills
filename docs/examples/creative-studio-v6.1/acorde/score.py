"""The soundtrack of "acorde" from its simulated contacts, on recorded sources: every cup is a real mug retuned to one note of Gmaj9.

  python score.py contacts.json cues.json [media]      media holds sfx/ and the instruments of sources.json (relative to cues.json)
"""
import json
import sys

src, out = sys.argv[1:3]
A = (sys.argv[3] if len(sys.argv) > 3 else "../lib").rstrip("/") + "/"
S = A + "sfx/"
hits, END = json.load(open(src))["events"], 13.167
MUG = [S + f"foodgware-cu-ceramic-mug-ding-0{n}.flac" for n in range(6)]
# cup: recording, its own pitch moved to the note (semitones), the harp note that answers it
CUP = {"c1": (MUG[4], -15.05, "G3"), "c2": (MUG[5], -9.17, "D4"), "c3": (MUG[4], -1.04, "A4"), "c4": (MUG[3], -.6, "B4"), "c5": (MUG[2], 4.58, "F#5")}
TICK = {"file": S + "woodimpt-cu-sticks-small-dropping.flac", "take": [0, 1], "gap": .05}
BEAN = {"file": S + "toonshake-cu-popcorn-bottle-full-of-kernels-medium.flac", "take": "next", "gap": .05}
BODY = {"file": S + "cermhndl-cu-bowl-ceramic-pick-up-put-down-the-designer-s-cho.flac", "take": [4, 7, 12, 25, 29], "eq": [180, 6500]}
cues, met, last = [], {}, 0
add = lambda t, bus, **k: cues.append({"t": round(t, 4), "bus": bus, **k})
for i, h in enumerate(hits):
    t, s, pan, solo = h["t"], min(1, h["strength"]), round(max(-.7, min(.7, h["x"] * .6)), 2), h["t"] < 5.2
    wobble = (i * 37 % 11 - 5) * .22
    if h["surface"] in CUP:
        f, tune, note = CUP[h["surface"]]
        n = met[h["surface"]] = met.get(h["surface"], 0) + 1
        second = solo and n % 2 == 0
        if n < 5:  # beans already inside damp the cup: a few faint rings, then none
            add(t, "cups", file=f, take=0, tune=tune, seconds=1.1 if solo else max(.12, .55 - .02 * n), eq=[250, 3000], gain=round((-27 if second else -23) + 6 * (s - .4) if solo else -21 + 6 * s, 1), pan=pan,
                dist=.1 if solo else .3, **({"sync": True} if solo else {}))
        if solo:
            add(t, "beans", **BODY, tune={"c1": -3, "c2": 0, "c3": 3, "c4": 5, "c5": 8}[h["surface"]], seconds=.55, gain=-2 if second else 4, pan=pan, dist=.1, why="the cup itself, not only its ring")
            add(t, "beans", **TICK, tune=-6 + wobble, gain=-5 if second else -1, pan=pan, dist=.08)
        elif s > .62 and t - last > .07:  # a few beans on top; summing them all sounds like an engine
            last = t
            add(t, "beans", **BODY, tune={"c1": -1, "c2": 2, "c3": 5, "c4": 7, "c5": 10}[h["surface"]] + wobble, seconds=.1, gain=round(-14 + 8 * s, 1), pan=pan, dist=.2)
            add(t, "beans", **TICK, tune=-7 + wobble * 2, gain=round(-11 + 8 * s, 1), pan=pan, dist=.15)
        if solo and not second:
            add(t + .02, "music", instrument=A + "harp", note=note, strength=.42, seconds=3.6, gain=-4, pan=-.15, dist=.35)
    elif solo or (s > .55 and t - last > .07):
        last = t
        table = h["surface"] == "table"
        add(t, "beans", **TICK, tune=(-14 if table else -8) + wobble, eq=[150, 3600 if table else 5000], gain=round((2 if solo else -11) + 7 * s, 1), pan=pan, dist=.15 if solo else .35)
add(5.22, "beans", file=S + "foodingr-cu-cereal-pour-into-plastic-bowl.flac", level=True, **{"in": .1}, out=3.2, fade_in=.04, fade_out=1.4, tune=-2, gain=0, dist=.2, why="the pour as one gesture; single contacts only where the eye catches a bean")
# the sun: strings nobody notices starting, open when the word is there
add(0, "place", file=S + "ambrurl-birds-faint-room-tone-buzzing-light-breeze-through-t.flac", loop=END, eq=[120, 5000], gain=-17, dist=.5, why="morning behind the window")
add(4.9, "strings", instrument=A + "cello", note=["G2", "D3"], strength=.3, seconds=4.8, fade_in=1.6, release=1.6, gain=-9, pan=-.2, dist=.4)
add(6.6, "strings", instrument=A + "cello", note=["B3"], strength=.35, seconds=2.6, fade_in=1, release=.9, gain=-12, pan=.25, dist=.45)
WORD = 8.667
add(WORD - .9, "strings", instrument=A + "cello", note=["G2", "D3", "B3"], strength=.42, seconds=5.2, fade_in=1.1, release=2.6, gain=-7, pan=-.1, dist=.35)
add(WORD, "music", instrument=A + "harp", note=["G2", "D3", "A3", "B3", "F#4", "A4", "D5"], strum=.07, strength=.6, seconds=4.4, release=1.5, gain=2, dist=.25, sync=True)
for t, n, g in ((9.72, "B4", -6), (10.21, "D5", -5), (10.73, "F#5", -5), (11.42, "G5", -7)):
    add(t, "music", instrument=A + "harp", note=n, strength=.45, seconds=2.4, release=1, gain=g, pan=.15, dist=.3)
add(11.43, "music", instrument=A + "harp", note="G2", strength=.5, seconds=1.8, release=.9, gain=-3, dist=.3)
json.dump({"seconds": END, "target_lufs": -16, "ceiling": -1.5, "fade_out": 1.7, "space": {"room": [4.2, 5, 2.7], "walls": "plaster"},
           "buses": {"cups": {"gain": -2}, "beans": {"gain": 5}, "music": {"gain": 7, "verb": 5}, "strings": {"gain": 9, "verb": 5}, "place": {"verb": -90}},
           "silences": [{"from": 5.1, "to": 5.22, "db": -7}], "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
