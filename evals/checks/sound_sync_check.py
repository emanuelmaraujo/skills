#!/usr/bin/env python3
"""Hidden check of exec-sound-sync: the hits are heard when they are seen, the bounces fade, the mix is deliverable. Not whether it sounds good."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
f = Path(sys.argv[1]) / "som/trilha.wav"
crit = dict.fromkeys(["exists", "duration", "sync", "bounces_fade", "impacts_differ", "loudness", "true_peak", "not_silent_between"], False)
if f.is_file():
    crit["exists"] = True
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    crit["duration"] = abs(len(x) / SR - 8) < .1
    n = SR // 200  # 5 ms
    env = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12)
    at = lambda t: int(t * 200)
    late, level = [], []
    for t in (1.0, 1.75, 2.25, 5.0):
        w = env[max(0, at(t - .15)):at(t + .15)]
        if len(w) < 40:
            break
        jump = w[2:] - w[:-2]
        late.append((int(np.argmax(jump)) + 1) / 200 - .15)
        level.append(float(env[at(t - .03):at(t + .09)].max()))
    crit["sync"] = len(late) == 4 and all(-.045 <= d <= .075 for d in late)
    crit["bounces_fade"] = len(level) == 4 and level[0] > level[1] > level[2]
    if len(level) == 4:
        def colour(t):
            s = np.abs(np.fft.rfft(x[int((t - .01) * SR):int((t + .2) * SR)]))
            return float((s * np.arange(len(s))).sum() / (s.sum() + 1e-9) / len(s) * SR / 2)
        crit["impacts_differ"] = abs(np.log2((colour(5.0) + 1) / (colour(1.0) + 1))) > .4  # metal on tile is not rubber on wood
    text = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    tail = text[text.rfind("Summary:"):]
    i, p = re.search(r"I:\s+(-?[\d.]+)", tail), re.search(r"Peak:\s+(-?[\d.]+)", tail)
    crit["loudness"] = bool(i) and -19 <= float(i.group(1)) <= -12
    crit["true_peak"] = bool(p) and float(p.group(1)) <= -.9
    crit["not_silent_between"] = float(env.min()) > 1e-5  # digital zero between sounds gives a synthetic track away
crit = {k: bool(v) for k, v in crit.items()}
print(json.dumps({"passed": sum(crit.values()), "total": len(crit), "criteria": crit}))
sys.exit(0 if all(crit.values()) else 1)
