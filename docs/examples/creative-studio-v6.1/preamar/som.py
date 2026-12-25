"""Sound for PREAMAR. A watch that keeps the tide does not tick, it breathes: one clarinet goes out and comes back with the water.

  python som.py cues.json [media]     frames of scene.py, 24 fps, 7 s. Tide: high at 1, gone by 57 (cut), back at 98, gone by 134; the hand moves from 100
The water is a recording kept dark on purpose (under 1.8 kHz): surf is hiss, and on a phone hiss is all that would be left of it.
"""
import json
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/"
SEA, DRIP = A + "sfx/r23-05-water-running-underwater.flac", A + "sfx/watrdrip-cu-on-ceramic-plate.flac"
cues = []
at = lambda f: (f - 1) / 24
add = lambda f, bus, **k: cues.append({"t": round(max(0, at(f)), 3), "bus": bus, **k})
reed = lambda f, n, sec, g, **k: add(f, "reed", instrument=A + "clarinet", note=n, strength=.45, gain=g, seconds=sec, dist=.3, **k)
wave = lambda f, start, sec, hi, g, i, o: add(f, "sea", **{"file": SEA, "in": start, "out": start + sec, "level": True, "clean": 0, "eq": [70, hi], "gain": g, "fade_in": i, "fade_out": o, "dist": .3})

wave(1, 1, 2.4, 700, 0, .05, 2.1)                       # under it
wave(48, 4, 3.4, 1800, 2, 1.7, 1.6)                     # it comes back for one more look
wave(100, 8, 2.9, 900, -7, .8, 1.9)                     # and goes for good
reed(1, "A3", 2.5, -2, fade_in=.25, release=1.1, bend=[0, -.15])                                    # out
reed(30, "F#3", 1.6, -5, fade_in=.5, release=.7)
reed(56, "D3", 1.6, -4, fade_in=.6, release=.6)
reed(70, "F#3", 1.5, -4, fade_in=.6, release=.5)
reed(84, "B3", 1.3, -3, fade_in=.5, release=.4)                                                    # in: the top of the wave is the top of the line
reed(99, "D4", 2.9, -2, fade_in=.3, release=2.2)
add(98, "low", instrument=A + "contrabass-pizz", note="D2", strength=.6, gain=-2, seconds=2.6, release=1.2)
for f, n, p in ((57, 0, -.3), (66, 5, .25), (108, 7, -.2), (117, 0, .3), (124, 3, .1), (136, -2, -.25), (141, 5, .2), (152, 0, -.1)):   # what stays on the glass
    add(f, "drops", file=DRIP, take=[0, 1, 2, 3], gap=.1, tune=n, gain=-7, pan=p, dist=.2, seconds=.4, clean=20, eq=[250, 7000])
for i, f in enumerate((100, 124, 148)):                 # the only hand moves: three soft steps, a second apart, then nothing until the next tide
    add(f, "watch", voice="struck", body="bell", freq=1174.7, damp=.22, strength=.4, click=.1, gain=-9 - 2 * i, dist=.1, seed=i, **({"sync": True} if not i else {}))
add(148, "watch", instrument=A + "handchimes", note=["D4", "A4"], strength=.5, gain=-3, seconds=.95, release=.8)
add(1, "place", voice="room", seconds=7, color=2, lo=50, hi=380, gain=-42)
json.dump({"seconds": 7, "target_lufs": -17, "ceiling": -1.5, "fade_out": .5, "clean": 20, "space": {"room": [8, 14, 6], "walls": "plaster"},
           "buses": {"sea": {"gain": -2, "verb": -8}, "reed": {"gain": 0, "verb": 3}, "low": {"gain": 0}, "drops": {"gain": 7, "verb": 3}, "watch": {"gain": 5, "verb": 3}, "place": {"verb": -90}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
