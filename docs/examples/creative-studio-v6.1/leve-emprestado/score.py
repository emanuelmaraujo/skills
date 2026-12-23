"""Soundtrack of "leve emprestado" on recorded sources: the walk is still the metronome, now a small chamber group walks with her.

  python score.py events.json cues.json [media]      media holds sfx/ and the instruments of sources.json (relative to cues.json)
"""
import json
import sys

ev = json.load(open(sys.argv[1]))["events"]
A = (sys.argv[3] if len(sys.argv) > 3 else "../lib").rstrip("/") + "/"
S = A + "sfx/"
TUNE = {"night": ["D4", "A4", "F#4", "E4", "B3", "F#4", "E4", "D4"], "sea": ["D4", "A3", "D5", "E4", "A4"], "moon": ["B4", "F#5", "E5", "A5"], "dawn": ["D4", "F#4", "A4", "B4"]}
BASS = {"night": {0: "D2", 2: "A2", 4: "B1", 6: "G2"}, "dawn": {0: "D2", 2: "B1", 3: "G2"}}
SHOE = {"file": S + "r10-53-slow-deliberate-footsteps.flac", "take": "next"}
WET = {"file": S + "r10-31-walking-in-water.flac", "take": "next"}
CLOTH = {"file": S + "clothimpt-cu-swish-impact-fight.flac", "take": [0, 5, 10]}
cues, n = [], {}


def add(t, bus, **k):
    cues.append({"t": round(max(0, t), 4), "bus": bus, **k})


for e in ev:
    t, near = e["t"], e.get("foot") == "near"
    if e["kind"] == "step":
        w = e["world"]
        i = n[w] = n.get(w, -1) + 1
        note, p, lift = TUNE[w][i % len(TUNE[w])], -.12 if near else .12, .06 * (i % 2)
        if w in ("night", "dawn"):
            day = w == "dawn"
            add(t + .012 * (i % 3), "tune", instrument=A + "harp", note=note, strength=.5 + lift + .1 * day, seconds=2.6, gain=0, pan=-.2, dist=.2)
            if i in BASS[w]:
                add(t, "tune", instrument=A + "contrabass-pizz", note=BASS[w][i], strength=.55, seconds=1.6, gain=1, pan=.1, dist=.25)
            add(t, "feet", **SHOE, seconds=.45, eq=[70, 5200 if day else 3800], gain=-2 if near else -4, pan=p, dist=.15, sync=True)
            if not day:
                add(t + .01, "feet", **WET, seconds=.34, eq=[500, 7000], gain=-9, pan=p, dist=.2, why="wet pavement")
        elif w == "sea":
            add(t, "sea", instrument=A + "marimba", note=note, strength=.4, seconds=2, gain=0, pan=p * 2, dist=.45, sync=True)
            add(t, "feet", file=S + "watrbubl-bubble-glugs-multiple-short-01.flac", take="next", seconds=.7, fade_out=.3, tune=-4, eq=[80, 1500], gain=-11, pan=p, dist=.4, why="air leaving the sand under each boot")
        else:
            add(t, "moon", instrument=A + "handchimes", note=note, strength=.4, seconds=3.2, release=1.4, gain=0, pan=.3 if near else -.3, dist=.5, sync=True)
            add(t, "feet", **SHOE, seconds=.4, tune=-7, eq=[35, 260], gain=0, dist=.2, why="no air up there: heard through the boot")
    elif e["kind"] == "turn":
        mid = (t + e["until"]) / 2
        k = n["turn"] = n.get("turn", -1) + 1
        first = [dict(file=S + "objbook-book-page-turn-06.flac"), dict(file=S + "objbook-book-page-turn-05.flac"), dict(file=S + "objbook-book-page-turn-06.flac", tune=-9)][k]
        add(mid - .7, "page", **{"level": True, "tune": -6, "eq": [120, 4200], "gain": -5, "pan": .3, "dist": .35, **first}, fade_in=.25, fade_out=.4, why="a page the size of a street: never the same page twice")
        add(mid - .1, "page", **CLOTH, tune=-9, hit=.35, fade_in=.2, fade_out=.6, eq=[60, 1500], gain=-6, pan=.1, dist=.4, why="the air it moves joins the two places")
    elif e["kind"] == "shut":
        add(t, "page", file=S + "objbook-comic-book-drop-to-floor.flac", level=True, tune=-5, hit=.03, gain=1, dist=.12, sync=True)
        add(t, "page", **SHOE, seconds=.2, eq=[60, 700], gain=-6, dist=.15, why="weight of the cover")
        for k in range(4):
            add(t + .36 + k * .13 + .015 * (k % 2), "whale", instrument=A + "marimba", note="A4", strength=.18 + .05 * k, seconds=.2, gain=-9, dist=.1, why="somebody knocking from inside")
    elif e["kind"] == "pop":
        for k, m in enumerate(("A4", "D5", "F#5", "A5", "D6")):
            add(t + k * .07, "whale", instrument=A + "marimba", note=m, strength=.35 + .06 * k, seconds=1, gain=0, pan=-.1 + .08 * k, dist=.2, sync=k == 0)
        add(t, "whale", file=S + "watrbubl-bubble-glugs-multiple-short-01.flac", take=0, tune=7, gain=-3, dist=.1, why="out of the page like out of water")
        add(t + .42, "whale", file=S + "anmlaqua-cu-humpback-whale-calling.flac", out=1.1, level=True, fade_out=.35, tune=12, eq=[400, 4200], gain=-15, pan=-.35, dist=.25, why="the same whale of the sea, now pocket size")
    elif e["kind"] == "pocket":
        add(t - .3, "page", file=S + "objfash-cu-jacket-put-on-zip-unzip-take-off.flac", **{"in": 8.8}, out=9.7, level=True, fade_in=.12, fade_out=.3, eq=[250, 6000], gain=-4, dist=.12, why="the pocket: cloth rubbed, not cloth hit")
        add(t + .3, "tune", instrument=A + "harp", note=["D3", "A3", "D4", "F#4", "A4", "E5"], strum=.065, strength=.55, seconds=2.4, release=.9, gain=5, pan=-.15, dist=.2, sync=True, why="home")
        add(t + .3, "tune", instrument=A + "contrabass-pizz", note="D2", strength=.55, seconds=1.7, gain=2, dist=.25)
        add(t + .2, "tune", instrument=A + "clarinet", note="F#4", strength=.35, seconds=1.8, fade_in=.25, release=.8, gain=-5, pan=.25, dist=.35)
    elif e["kind"] == "pat":
        add(t, "feet", **CLOTH, seconds=.16, tune=-7, eq=[60, 900], gain=-3, dist=.08, sync=True)
cues += [
    {"t": 0, "bus": "rain", "file": S + "r22-22-rain-falls-on-wet-surface.flac", "loop": 4.7, "eq": [250, 9000], "fade_in": .15, "fade_out": .9, "gain": 0, "dist": .25},
    {"t": 0, "bus": "rain", "file": S + "rainclth-cu-on-umbrella.flac", "loop": 4.3, "eq": [250, 9000], "fade_in": .1, "fade_out": .7, "gain": 1, "dist": .1, "why": "drops on the hood, close to the ear"},
    {"t": 4.0, "bus": "sea", "file": S + "r23-05-water-running-underwater.flac", "in": 1, "out": 5.4, "level": True, "tune": -5, "eq": [40, 900], "fade_in": .7, "fade_out": .8, "gain": -9, "dist": .4},
    {"t": 4.95, "bus": "sea", "file": S + "anmlaqua-cu-humpback-whale-calling.flac", "level": True, "tune": -5, "eq": [80, 2600], "fade_in": .25, "fade_out": 1, "gain": -3, "pan": .15, "dist": .75, "why": "the large one passing"},
    {"t": 3.9, "bus": "strings", "instrument": A + "cello", "note": ["D2", "A2"], "strength": .35, "seconds": 4.2, "fade_in": 1.1, "release": 1.1, "gain": 0, "dist": .4},
    {"t": 7.7, "bus": "strings", "instrument": A + "cello", "note": ["B3"], "strength": .2, "seconds": 3.9, "fade_in": 1.3, "release": 1.3, "gain": -8, "pan": .2, "dist": .6},
    {"t": 11.0, "bus": "place", "file": S + "ambrurl-birds-faint-room-tone-buzzing-light-breeze-through-t.flac", "loop": 7, "in": 2, "eq": [300, 8000], "fade_in": 1, "fade_out": .5, "gain": 0, "dist": .3, "why": "street after rain"},
    {"t": 11.45, "bus": "tune", "instrument": A + "clarinet", "note": "A4", "strength": .35, "seconds": 1.15, "fade_in": .12, "release": .3, "gain": -5, "pan": .25, "dist": .35, "why": "the day answers her tune"},
    {"t": 12.55, "bus": "tune", "instrument": A + "clarinet", "note": "D5", "strength": .4, "seconds": 1.3, "fade_in": .1, "release": .5, "gain": -5, "pan": .25, "dist": .35},
]
json.dump({"seconds": 18, "target_lufs": -15, "ceiling": -1.5, "fade_out": .8, "space": {"room": [7, 11, 5], "walls": "stone"},
           "buses": {"tune": {"gain": 3}, "strings": {"gain": 8}, "feet": {"gain": 9, "verb": -5}, "sea": {"gain": 0, "verb": 4}, "moon": {"gain": 1, "verb": 6}, "rain": {"gain": 3, "verb": -14}, "page": {"gain": 8, "verb": -4}, "whale": {"gain": 5, "verb": -2}, "place": {"gain": -14, "verb": -90}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(sys.argv[2], "w"), indent=1)
print(len(cues), "cues")
