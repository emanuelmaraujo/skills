"""Sonic mark of "Trinca" (fictitious maker of locks). Three ideas to compare; every note is a clean recording or a pure synth, the bolt at the end included: no recording of a latch, those hissed.

  python marca.py OUTDIR [media]
  encaixe   two voices walk towards each other and lock on the same note: the mark IS a lock closing. Sung: sol, mi, re, DO
  batida    trin-ca, trin-ca, TRIN: a syncopated knock at a door that turns out to be a tune
  segredo   the three tumblers are three low bassoon notes, pom pom pom, and the door answers in two high ones
"""
import json
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../../lib").rstrip("/") + "/"
n = lambda t, inst, note, strength, gain, seconds, **k: {"t": round(t, 3), "bus": "notes", "instrument": A + inst, "note": note, "strength": strength, "gain": gain, "seconds": seconds, "release": k.pop("release", .5), "dist": k.pop("dist", .1), **k}
tac = lambda t, gain=-12, f=520: {"t": round(t, 3), "bus": "wood", "voice": "struck", "body": "wood", "freq": f, "damp": .8, "strength": .5, "click": .1, "gain": gain, "dist": .1}


def encaixe(b=.27, soft=0.0, tail=1.9, start=.08):
    """b: seconds a step. The two outer voices are a tenth apart, then a sixth, then a third, then one note."""
    c, st = [], .62 - soft
    for i, (hi, lo) in enumerate((("A5", "F#4"), ("F#5", "A4"), ("E5", "C#5"))):
        t = start + i * b
        c += [n(t, "vibraphone", hi, st, -3 - soft * 10, .9, pan=.45 - .15 * i), n(t, "marimba", lo, st + .05, -2 - soft * 10, .9, pan=-.45 + .15 * i)]
    t = start + 3 * b + b * .5  # a held breath before it shuts
    c += [n(t, "vibraphone", "D5", st + .15, 0 - soft * 8, tail), n(t, "marimba", "D5", st + .2, 0 - soft * 8, tail), n(t, "marimba", "D4", st + .2, -2 - soft * 8, tail),
          n(t, "contrabass-pizz", "D2", .7 - soft, -2 - soft * 6, tail), n(t, "harp", "D3", .6 - soft, -5, tail), tac(t, -10 - soft * 8)]
    return c


def batida(s=.135, start=.08, tail=1.9, touch=0.0):
    """touch: 0 by day, negative for the quiet version."""
    c = []
    for i, m, a in ((0, "A4", .6), (3, "A4", .55), (6, "B4", .65), (10, "F#4", .6), (12, "D5", .8)):
        t, last = start + i * s, i == 12
        c.append(n(t, "marimba", m, a + touch, 0, tail if last else .5, **({"sync": True} if last else {})))
        c.append(tac(t, (-9 if last else -15) + touch * 20, 480))
    for i, m in ((0, "D2"), (6, "G2"), (10, "A2"), (12, "D2")):
        c.append(n(start + i * s, "contrabass-pizz", m, .7 + touch, -4, tail if i == 12 else .35))
    c += [n(start + 12 * s, "vibraphone", ["F#4", "A4"], .5 + touch, -4, tail, pan=.25), n(start + 12 * s, "harp", ["D3", "A3", "D4"], .6 + touch, -5, tail, pan=-.25, strum=.02)]
    for d, f, body, g in ((-.045, 1250, "metal", -13), (0, 610, "metal", -9), (.004, 210, "wood", -4)):   # cla-CLAC: the bolt goes home under the last note, short and dry
        c.append({"t": round(start + 12 * s + d, 3), "bus": "wood", "voice": "struck", "body": body, "freq": f, "damp": .035 if body == "metal" else 1, "strength": .6, "click": .15, "gain": g + touch * 25, "dist": .05})
    return c


def segredo(s=.24, start=.08, tail=1.5):
    c = []
    for i, m in enumerate(("G2", "D3", "E3")):
        c += [n(start + i * s, "bassoon-short", m, .7, 0, .3, release=.1), n(start + i * s, "contrabass-pizz", m, .6, -5, .3)]
    t = start + 3 * s + .2
    c += [n(t, "vibraphone", "D5", .6, -3, .5, pan=.2), n(t + .16, "vibraphone", "G5", .65, -2, tail, pan=.25), n(t + .16, "handchimes", "G4", .5, -9, tail, pan=-.2), n(t + .16, "contrabass-pizz", "G2", .6, -4, tail), n(t + .16, "bassoon-short", "G2", .5, -5, .3, release=.1)]
    return c


def sheet(name, seconds, cues, fade=.9):
    json.dump({"seconds": seconds, "target_lufs": -16, "ceiling": -1.5, "fade_out": fade, "clean": 18, "space": {"room": [4.5, 6, 3], "walls": "wood"},
               "buses": {"notes": {"verb": 2, "eq": [None, 9000]}, "wood": {"verb": -3}}, "cues": sorted(cues, key=lambda c: c["t"])}, open(f"{out}/{name}.json", "w"), indent=1)


sheet("encaixe", 3.0, encaixe())                                     # the one a person chose, blind, over batida
sheet("encaixe-curta", 1.5, encaixe(.13, tail=.85, start=.05), .3)   # the same mark at the end of a post
sheet("encaixe-noite", 3.9, encaixe(.38, soft=.14, tail=2.4), 1.2)   # an app at night: slower and softer, same notes
sheet("batida", 3.6, batida())
sheet("segredo", 2.8, segredo())
