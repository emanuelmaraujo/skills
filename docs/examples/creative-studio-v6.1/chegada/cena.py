"""Chegada: 20 s of foley and place, no music, no words. Somebody gets home wet and makes a coffee.

  python cena.py cues.json [media]
"""
import json
import sys

out = sys.argv[1]
S = (sys.argv[2] if len(sys.argv) > 2 else "../lib").rstrip("/") + "/sfx/"
SHOE, WET = S + "r10-53-slow-deliberate-footsteps.flac", S + "r10-31-walking-in-water.flac"
BOOT = S + "r10-09-heavy-boots-on-wooden-floor.flac"
f = lambda t, bus, name, **k: {"t": t, "bus": bus, "file": name if "/" in name else S + name + ".flac", **k}
KEYS, DOOR = "r09-42-unlocking-a-door-with-key-jingle", "doorwood-cu-front-open-close-squeaks"
END = 20.5
rain = [
    f(0, "rain", "r22-22-rain-falls-on-wet-surface", loop=6.45, eq=[120, 9000], fade_in=.3, fade_out=.4, gain=0, dist=.2),
    f(0, "rain", "rainclth-cu-on-umbrella", loop=4.6, eq=[200, 5500], fade_in=.3, fade_out=.9, gain=-3, dist=.08, why="on the hood; stops under the porch"),
    f(5.7, "rain", "rainint-rain-on-a-flat-roof", loop=END - 5.7, eq=[220, 2200], fade_in=.6, fade_out=1.2, gain=0, dist=.5, why="the same rain, now outside"),
]
cues = [
    *[c for i, t in enumerate((.55, 1.13, 1.69, 2.27)) for c in (
        f(t, "body", SHOE, take="next", eq=[60, 4200], seconds=.5, gain=-6 + i, dist=.35 - .07 * i, pan=.25 - .08 * i), f(t + .01, "body", WET, take="next", seconds=.42, gain=-7 + i, dist=.35 - .07 * i, pan=.25 - .08 * i))],
    f(2.75, "body", KEYS, **{"in": 11.8}, out=13.6, level=True, gain=4, dist=.08, why="looking for the right key"),
    f(3.95, "body", KEYS, **{"in": 22.2}, out=23.3, level=True, gain=5, dist=.05, sync=True, why="the lock turns"),
    f(4.75, "body", DOOR, **{"in": 9.4}, out=11.0, level=True, gain=6, dist=.1, why="old hinge"),
    f(6.1, "body", DOOR, **{"in": 15.2}, out=16.3, level=True, gain=3, hit=.12, dist=.1, sync=True, why="shut: the rain moves outside"),
    f(6.75, "body", "hmnbrth-cu-sigh", level=True, gain=-13, dist=.4, eq=[200, 5000]),
    f(7.1, "body", "objfash-cu-jacket-put-on-zip-unzip-take-off", **{"in": 8.8}, out=10.4, level=True, fade_out=.3, eq=[350, 9000], gain=-7, dist=.12, why="coat off"),
    *[f(t, "body", BOOT, take="next", seconds=.55, gain=-5 - i, dist=.12 + .05 * i, pan=-.1 - .1 * i, eq=[90, 5000]) for i, t in enumerate((8.5, 9.02, 9.58))],
    f(10.05, "body", "watrpour-cu-sink-water-into-kettle", out=1.75, level=True, fade_out=.12, gain=-5, dist=.1, sync=True, why="tap into the kettle"),
    f(11.8, "body", S + "cermhndl-cu-bowl-ceramic-pick-up-put-down-the-designer-s-cho.flac", take=10, seconds=.4, tune=-4, gain=-7, dist=.12, why="kettle on the stove"),
    f(12.1, "body", "fireign-gas-stove-ignite", out=1.6, level=True, fade_out=.4, gain=1, dist=.08, sync=True, why="tick tick tick, gas"),
    f(13.55, "body", "foodpour-cu-coffee-into-mug", out=2.4, level=True, fade_in=.05, fade_out=.35, gain=-1, dist=.05, sync=True, why="coffee"),
    *[f(16.05 + .27 * i + .02 * (i % 2), "body", "foodgware-cu-ceramic-mug-ding-04", take=0, seconds=.3, eq=[300, 3600], tune=-4 + .15 * (i % 3), gain=-11 - 2 * (i % 2), dist=.08, why="spoon: one cup, so one pitch") for i in range(4)],
    f(17.15, "body", "foodgware-cu-ceramic-mug-ding-02", take=0, seconds=.6, tune=-5, eq=[200, 4000], gain=-10, dist=.1, why="spoon down"),
    f(17.75, "body", "fooddrnk-cu-sip-slurp", level=True, gain=-3, dist=.04, sync=True, why="first sip"),
    f(19.0, "body", "hmnbrth-cu-sigh", level=True, fade_out=.4, gain=-7, dist=.25, why="home"),
]
json.dump({"seconds": END, "target_lufs": -18, "ceiling": -1.5, "fade_out": .7, "space": {"room": [3.4, 5.5, 2.8], "walls": "plaster"},
           "buses": {"body": {"gain": 0, "verb": -3}, "rain": {"gain": -2, "verb": -90}}, "cues": sorted(rain + cues, key=lambda c: c["t"])}, open(out, "w"), indent=1)
