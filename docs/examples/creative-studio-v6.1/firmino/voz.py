"""Reads fala.txt with the open voice Piper pt_BR faber, one breath per file. A guide track: a person should record the final one.

  python voz.py faber.onnx OUTDIR     writes OUTDIR/take-1a.wav ... (pip install piper-tts; every run is a new reading)
"""
import sys
import wave
from pathlib import Path

import numpy as np
from piper_tts import PiperVoice, SynthesisConfig

model, out = PiperVoice.load(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for line in Path(__file__).with_name("fala.txt").read_text(encoding="utf-8").splitlines():
    if "|" not in line or line.startswith("#"):
        continue
    name, pace, text = (c.strip() for c in line.split("|"))
    x = np.concatenate([c.audio_float_array for c in model.synthesize(text, SynthesisConfig(length_scale=.968 / float(pace), noise_scale=.667, noise_w_scale=.8))])
    loud, sr = np.flatnonzero(np.abs(x) > np.abs(x).max() * .012), model.config.sample_rate
    x = x[max(0, loud[0] - int(.02 * sr)):loud[-1] + int(.09 * sr)]
    with wave.open(str(out / f"take-{name}.wav"), "wb") as w:
        w.setparams((1, 2, sr, 0, "NONE", ""))
        w.writeframes((x * .9 / np.abs(x).max() * 32767).astype("<i2").tobytes())
