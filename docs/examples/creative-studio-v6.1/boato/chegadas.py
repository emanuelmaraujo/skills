"""When each piece of scene.py turns, without Blender: the same seed and the same shortest path, cut out of the scene and run.

  python chegadas.py scene.py chegadas.json
"""
import heapq
import json
import math
import random
import sys

s = open(sys.argv[1], encoding="utf-8").read()
rng = random.Random(12)
exec(s[s.index("NX, NY"):s.index("# ---- the piece")])
json.dump(sorted([round(arrive[i] / 24, 3), k[0], k[1]] for k, i in index.items()), open(sys.argv[2], "w"))
