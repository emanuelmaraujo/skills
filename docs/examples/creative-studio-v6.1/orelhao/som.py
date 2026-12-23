"""Sound for ALGUEM ATENDEU. No music: rain, a bell, and an open line with nobody on it. The last sound swings with the handset it comes from.

  python som.py cues.json [media]     seconds of the picture: rings 0-1.12, 1.67-2.79, 3.33-4.46; cuts 2.75, 4.58, 6.75; door 4.71; the handset hangs from 6.75
Synthetic: lamp tick, cord, line noise and the 425 Hz busy tone (the Brazilian one). The rest is recorded.
"""
import json
import math
import sys

out = sys.argv[1]
A = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/sfx/"
BELL, STREET, DOME = A + "r19-53-old-telephone-ringing.flac", A + "r22-22-rain-falls-on-wet-surface.flac", A + "rainclth-cu-on-umbrella.flac"
cues = []
add = lambda t, bus, **k: cues.append({"t": round(t, 3), "bus": bus, **k})
rain = lambda a, b, f, g, d=.3, eq=(120, 3800), i=.03, o=.05: add(a, "rain", file=f, loop=round(b - a, 2), gain=g, dist=d, eq=list(eq), fade_in=i, fade_out=o)

# the rain says where the camera is: in the street, or with its head inside the fibreglass ear
rain(0, 2.77, STREET, -15, .5, i=.25)
rain(2.74, 4.6, DOME, -10, .1), rain(2.74, 4.6, STREET, -25, .6)
rain(4.57, 6.77, STREET, -14, .5), rain(4.57, 6.77, DOME, -24, .3)
rain(6.74, 10.5, DOME, -17, .15, i=.02), rain(6.74, 10.5, STREET, -26, .6)

# the bell: three rings of one old telephone, each cut from the end of a real one so that it stops and hums as a bell does
for t, end, g, d, eq, p in ((0, 2.25, -7, .4, [250, 6500], .1), (1.67, 8.4, -5, .38, [250, 6500], .08), (3.33, 14.05, 1, .05, [180, 9000], -.05)):
    add(t, "bell", **{"file": BELL, "in": round(end - 1.12, 2), "out": round(end + 1.5, 2), "level": True, "gain": g, "dist": d, "eq": eq, "pan": p, "fade_in": .004, "fade_out": .5})
add(2.75, "bell", **{"file": BELL, "in": 8.4, "out": 9.0, "level": False, "gain": 0, "dist": .05, "pan": -.05, "fade_in": .01, "fade_out": .3})   # the cut lands inside the hum
for t, g in ((.21, -16), (.33, -12), (.46, -18)):                                             # an old lamp
    add(t, "small", voice="struck", body="plastic", freq=2100, strength=.5, gain=g, pan=.35, dist=.4)

# somebody wakes: latch and hinge, then only rain
add(4.71, "small", file=A + "doorhdwr-short-door-latch.flac", take=0, gain=-4, pan=.3, dist=.35, clean=16)
add(4.8, "small", **{"file": A + "woodfric-cu-floorboard-creak.flac", "take": 0, "seconds": .45, "gain": -16, "tune": 2, "pan": .3, "dist": .4, "clean": 16, "eq": [200, 5000]})

# it hangs. The earpiece is the only thing alive: an open line with no voice on it, a click, and the tone that says nobody. (A recorded breath was tried here and heard as a groan; a mains hum, as a motor.)
SW = lambda t: .62 * math.exp(-.42 * (t - 6.75)) * math.cos(3.7 * (t - 6.75) + .5)             # the pendulum of scene.py
add(6.76, "near", file=A + "comtelph-nick-talk-blaster-telephone-receiver-hang-up-01.flac", level=True, gain=-4, dist=.05, pan=.1, eq=[140, 7000], sync=True)
add(6.77, "near", voice="struck", body="metal", freq=310, damp=.12, strength=.6, click=.1, gain=-10, pan=.05, dist=.1)
for k, t in enumerate((7.46, 8.31, 9.16, 10.01)):                                             # the steel cord, at each end of the swing
    add(t, "near", voice="struck", body="metal", freq=1240 + 90 * (k % 2), damp=.05, strength=.35, click=.3, gain=-15 - 1.5 * k, pan=.4 if k % 2 else -.4, dist=.1, seed=k)
add(7.0, "line", voice="room", seconds=2.0, color=1, lo=350, hi=1500, gain=-14, fade_in=.3, fade_out=.02)
add(9.0, "line", file=A + "comtelph-nick-talk-blaster-telephone-receiver-hang-up-03.flac", level=True, gain=-2, eq=[420, 3200], pan=round(1.1 * SW(9.0), 2))
for t in (9.33, 9.83, 10.33):
    u = t + .125                                                                              # one place per beep: moved while it sounds, it trilled like a bird
    add(t, "line", voice="tone", freq=425, seconds=.25, attack=.008, release=.012, partials=2, bright=.25, drift=0, gain=round(-6 + 5 * SW(u), 1), pan=round(2.2 * SW(u), 2), seed=1)
json.dump({"seconds": 10.5, "target_lufs": -18, "ceiling": -1.5, "fade_out": .06, "space": {"room": [7, 14, 8], "walls": "stone"},
           "buses": {"rain": {"gain": 12, "verb": -30}, "bell": {"gain": 3, "verb": -4}, "small": {"gain": 6, "verb": 2}, "near": {"gain": 0, "verb": -6}, "line": {"gain": 3, "verb": -12}},
           "cues": sorted(cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
print(len(cues), "cues")
