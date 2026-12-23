"""Radio spot, 26 s, "Sapataria Firmino" (fictitious): the announcer reads people by their shoes.

  python spot.py cues.json VOICEDIR/take- [media]     the takes come from voz.py (guide voice) or from a person reading fala.txt
"""
import json
import sys

out, V = sys.argv[1:3]
A = (sys.argv[3] if len(sys.argv) > 3 else "../lib").rstrip("/") + "/"
S = A + "sfx/"
cues = []


def add(t, bus, **k):
    cues.append({"t": round(t, 3), "bus": bus, **k})


def say(t, take, **k):
    add(t, "voice", file=f"{V}{take}.wav", eq=[85, 11000], dist=0, **k)


def loose(t, pan, gain=0.0):
    add(t, "shoes", file=S + "r10-53-slow-deliberate-footsteps.flac", take="next", seconds=.4, gain=-2 + gain, pan=pan, dist=.12)
    add(t + .17, "shoes", file=S + "r18-26-open-and-close-latches-on-wooden-case.flac", take=[4, 7, 12], seconds=.12, tune=-5, eq=[200, 4000], gain=-9 + gain, pan=pan, dist=.12, why="the heel that hangs by one nail")


def cry(t, pan, k):
    add(t, "shoes", file=S + "r10-53-slow-deliberate-footsteps.flac", take="next", seconds=.4, gain=-4, pan=pan, dist=.12)
    add(t + .2, "shoes", file=S + "rubrfric-mcu-rubber-squeaking.flac", take=[17, 24, 36, 22][k % 4], seconds=.3, eq=[350, 5500], tune=(-7, -5, -6, -9)[k % 4], gain=-7, pan=pan, dist=.12, why="the sole that cries")


add(0, "air", file=S + "ambrurl-birds-faint-room-tone-buzzing-light-breeze-through-t.flac", loop=26, eq=[150, 6000], gain=0, dist=.4, why="a quiet street, so no pause is dead")
for i, t in enumerate((.3, .92, 1.56, 2.2)):
    loose(t, -.6 + .3 * i)
say(2.8, "1a"); say(3.75, "1b")
for i, t in enumerate((5.0, 5.62, 6.22, 6.86)):
    cry(t, .6 - .3 * i, i)
say(7.55, "2")
# 3. the mended one brings the music in on its own beat; the clarinet only speaks when he does not
BEAT, T0 = .6, 9.6
for i in range(9):
    add(T0 + BEAT * i, "shoes", file=S + "r10-09-heavy-boots-on-wooden-floor.flac", take="next", seconds=.4, gain=-1 - 1.5 * max(0, i - 3), pan=-.3 + .07 * i, dist=.12 + .03 * i, **({"sync": True} if i < 4 else {}))
WALK = ["G1", "B1", "D2", "E2", "G2", "E2", "D2", "B1", "C2", "E2", "G2", "E2", "D2", "F#2", "A2", "F#2", "G1", "D2", "E2", "D2", "C2", "D2"]
for i, n in enumerate(WALK):
    add(T0 + BEAT * (i + 1), "band", instrument=A + "contrabass-pizz", note=n, strength=.6 + .08 * (i % 4 == 0), seconds=.62, release=.15, gain=4)
CHORD = {1: ["B3", "D4"], 3: ["B3", "D4"], 5: ["B3", "E4"], 7: ["B3", "D4"], 9: ["C4", "E4"], 11: ["C4", "G4"], 13: ["C4", "F#4"], 15: ["C4", "D4"], 17: ["B3", "D4"], 19: ["C4", "E4"], 21: ["C4", "F#4"]}
for i, n in CHORD.items():
    add(T0 + BEAT * (i + .5), "band", instrument=A + "harp", note=n, strength=.5, seconds=.4, release=.15, gain=-5, pan=-.3)
say(T0 + BEAT * 4.2, "3a"); say(T0 + BEAT * 6.6, "3b")
for b, n, d in ((9.33, "D5", .16), (9.66, "E5", .16), (10, "G5", .45), (10.66, "E5", .16), (11, "D5", .5)):
    add(T0 + BEAT * b, "band", instrument=A + "clarinet", note=n, strength=.5, seconds=d + .12, release=.12, fade_in=.02, gain=-3, pan=.3, dist=.2)
say(T0 + BEAT * 12.3, "4a"); say(T0 + BEAT * 14.6, "4b"); say(T0 + BEAT * 17.4, "5a"); say(T0 + BEAT * 19.9, "5b")
end = T0 + BEAT * 23
add(end, "band", instrument=A + "contrabass-pizz", note="G1", strength=.75, seconds=1.5, gain=5)
add(end, "band", instrument=A + "harp", note=["G3", "B3", "D4", "A4"], strum=.03, strength=.6, seconds=1.6, release=.7, gain=0, pan=-.2)
for i in range(3):  # and here comes the next customer
    loose(end + .85 + .6 * i, .7 - .2 * i, -7 + 2 * i)
json.dump({"seconds": 26, "target_lufs": -16, "ceiling": -1.5, "fade_out": .15, "space": {"room": [4, 5, 2.7], "walls": "plaster"},
           "buses": {"voice": {"gain": 3, "verb": -9}, "shoes": {"gain": 2, "verb": -3, "duck_under": "voice", "duck_db": 6}, "band": {"gain": -5, "duck_under": "voice", "duck_db": 9}, "air": {"gain": -20, "verb": -90}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
