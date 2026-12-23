"""Sonic mark of "Trinca" (fictitious maker of locks and latches): a real latch closes in three moves, and each move plucks a string.

  python marca.py OUTDIR [media]     writes trinca.json (3 s), trinca-curta.json (1.5 s), trinca-noite.json (3.9 s)
The idea that must survive every version: turn, turn, shut, on a plucked bass (C, D, down to F), then the spring of the latch answers high and light.
"""
import json
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/"
LATCH = A + "sfx/r18-26-open-and-close-latches-on-wooden-case.flac"


def latch(t, take, gain, **k):
    return {"t": t, "bus": "metal", "file": LATCH, "take": take, "gain": gain, "eq": [90, 11000], "dist": .06, **k}


def note(t, name, n, strength, gain, seconds, **k):
    return {"t": t, "bus": "notes", "instrument": A + name, "note": n, "strength": strength, "gain": gain, "seconds": seconds, "release": k.pop("release", .9), "dist": k.pop("dist", .15), **k}



def shut(t, g=0.0):
    """Tongue of the lock, its plate and a little of the wood it is screwed to."""
    return [latch(t, 11, 5 + g, seconds=.8), latch(t + .012, 8, 2 + g, seconds=.25), latch(t, 35, -3 + g, seconds=.5, tune=-5, eq=[90, 3500])]


def pluck(t, n, strength, gain, seconds):
    """Double bass and harp an octave above it, one gesture: the harp gives the edge a phone can play."""
    return [note(t, "contrabass-pizz", n, strength, gain, seconds, dist=.06), note(t, "harp", n[0] + str(int(n[1]) + 1), min(1, strength + .1), gain - 4, seconds, dist=.08)]


SPRING = lambda t, gain=-5: latch(t, 12, gain, seconds=.12, tune=5)  # the spring settling: the signature after the signature
SHEETS = {
    "trinca": (3.0, .8, [latch(.1, 5, 3, seconds=.29), *pluck(.12, "C2", .5, -10, .4), latch(.6, 8, 4, seconds=.28), latch(.66, 12, 0, seconds=.2), *pluck(.62, "D2", .55, -9, .45), *shut(1.22), *pluck(1.25, "F1", .85, -1, 1.75),
                         SPRING(1.62), note(1.63, "harp", "A4", .6, -3, 1.3, pan=.2), SPRING(1.77, -9), note(1.78, "harp", "C5", .5, -5, 1.2, pan=.25)]),
    "trinca-curta": (1.5, .45, [latch(.04, 5, 3, seconds=.18), *pluck(.05, "C2", .5, -11, .18), latch(.24, 8, 4, seconds=.2), *pluck(.25, "D2", .55, -10, .24), *shut(.52), *pluck(.54, "F1", .85, -1, .95),
                                SPRING(.76), note(.77, "harp", "A4", .6, -4, .7, pan=.2)]),
    "trinca-noite": (3.9, 1.0, [latch(.15, 6, -4, seconds=.4, tune=-2), latch(.8, 9, -3, seconds=.45, tune=-2), *shut(1.7, -8), *pluck(1.71, "F1", .4, 1, 2), note(1.71, "cello", ["F2", "C3"], .3, -5, 2.1, fade_in=.35, dist=.35),
                                SPRING(2.2, -12), note(2.21, "harp", "A4", .35, -3, 1.6), note(2.42, "harp", "C5", .3, -5, 1.4)]),
}
for name, (seconds, fade, cues) in SHEETS.items():
    json.dump({"seconds": seconds, "target_lufs": -16, "ceiling": -1.5, "fade_out": fade, "space": {"room": [3.6, 4.2, 2.6], "walls": "wood"},
               "buses": {"metal": {"gain": 3, "verb": -4}, "notes": {"verb": 3}}, "cues": sorted(cues, key=lambda c: c["t"])}, open(f"{out}/{name}.json", "w"), indent=1)
