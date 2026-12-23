#!/usr/bin/env python3
"""Build and check a soundtrack from a cue sheet that follows the picture.

  python soundkit.py render cues.json --out mix.wav [--stems DIR]
  python soundkit.py check mix.wav [--cues cues.json] [--target -14] [--picture film.mp4]
  python soundkit.py voices

A cue sheet is JSON: {"seconds": 14, "space": {...}, "buses": {...}, "cues": [...]}. Each cue has "t" (seconds, when the
sound is heard to happen, not when the file starts), "bus", "gain" (dB), "pan" (-1..1), "dist" (0 close .. 1 far) and either
"file": a recording, or "voice": a synthesised source with its parameters. A real recording beats every voice here: use the
voices for tuned material, abstract design and drafts, and say in the delivery which sounds are synthetic.

Needs numpy, plus ffmpeg to read recordings and to measure loudness. No network access.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000


def db(x):
    return 10 ** (x / 20)


def rng_of(seed):
    return np.random.default_rng(seed)


def noise(n, rng, color=0.0):
    """color 0 white, 1 pink, 2 brown."""
    if n < 2:
        return np.zeros(n)
    f = np.fft.rfft(rng.standard_normal(n))
    k = np.fft.rfftfreq(n, 1 / SR)
    k[0] = k[1]
    out = np.fft.irfft(f / k ** (color / 2), n)
    return out / (np.abs(out).max() + 1e-12)


def band(x, lo=None, hi=None, soft=0.35):
    """Zero-phase band limit with smooth skirts (soft in octaves)."""
    n = len(x)
    if n < 2:
        return x
    m = 2 ** math.ceil(math.log2(n * 2))
    f = np.fft.rfftfreq(m, 1 / SR)
    g = np.ones_like(f)
    lf = np.log2(np.maximum(f, 1))
    if lo:
        g *= 1 / (1 + np.exp(-(lf - math.log2(lo)) / soft * 4))
    if hi:
        g *= 1 / (1 + np.exp((lf - math.log2(hi)) / soft * 4))
    return np.fft.irfft(np.fft.rfft(x, m) * g, m)[:n]


def fade(x, a=0.002, b=0.01):
    x = x.copy()
    i, o = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if i:
        x[:i] *= np.linspace(0, 1, i) if x.ndim == 1 else np.linspace(0, 1, i)[:, None]
    if o:
        x[-o:] *= np.linspace(1, 0, o) ** 2 if x.ndim == 1 else (np.linspace(1, 0, o) ** 2)[:, None]
    return x


# ---------------------------------------------------------------- voices: struck, plucked, air, texture
# Partial ratios and relative decays by family. Struck objects are recognised by inharmonic ratios and by how fast the
# upper modes die, not by their pitch.
BODIES = {
    "porcelain": ([1, 1.98, 2.76, 3.94, 5.40, 7.1, 8.93], [1, .55, .42, .30, .2, .13, .09], 0.9),
    "glass": ([1, 2.32, 4.25, 6.63, 9.38, 12.1], [1, .8, .55, .4, .28, .2], 1.6),
    "metal": ([1, 1.51, 2.0, 2.74, 3.76, 4.07, 5.43, 6.8, 8.2], [1, .9, .85, .7, .6, .5, .4, .3, .25], 2.8),
    "bell": ([.5, 1, 1.19, 1.5, 2, 2.51, 2.66, 3.01, 4.17], [1.3, 1, .8, .65, .6, .4, .35, .3, .2], 4.0),
    "marimba": ([1, 3.93, 9.24], [1, .28, .1], 0.7),
    "wood": ([1, 2.57, 4.32, 6.1, 8.0], [1, .5, .32, .22, .15], 0.09),
    "plastic": ([1, 1.74, 2.63, 3.9], [1, .5, .3, .2], 0.045),
}


def struck(freq=440, body="porcelain", strength=0.7, damp=1.0, click=0.35, detune=0.004, seed=0, **_):
    """A hit. Harder hits are brighter, not only louder; `damp` below 1 is a full cup or a hand on the rim."""
    ratios, decays, ring = BODIES[body]
    rng, ring = rng_of(seed), ring * damp * (440 / freq) ** 0.35
    n = int(SR * min(8, ring * 3.2 + 0.05))
    t, out = np.arange(n) / SR, np.zeros(n)
    for i, (r, d) in enumerate(zip(ratios, decays)):
        f = freq * r * (1 + rng.normal(0, detune))
        if f > SR * 0.45:
            continue
        level = (0.9 / (1 + i * 0.8)) * strength ** (0.25 + i * 0.35) * rng.uniform(.75, 1.2)
        beat = 1 + 0.0009 * rng.uniform(.5, 2)  # two close modes: real bodies are never perfectly symmetric
        env = np.exp(-t / (ring * d * 0.42))
        out += level * env * (np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) + 0.45 * np.sin(2 * np.pi * f * beat * t))
    k = int(SR * 0.012)
    tap = band(noise(k, rng), 900, 4000 + 9000 * strength) * np.exp(-np.arange(k) / SR / (0.0012 + 0.001 * (1 - strength)))
    out /= np.abs(out).max() + 1e-9
    out[:k] += click * (0.4 + strength) * tap
    return fade(out * (0.25 + 0.75 * strength), 0.0003, 0.05)


def pluck(freq=220, seconds=3.0, bright=0.5, strength=0.8, seed=0, **_):
    """Plucked string (Karplus-Strong with a loop filter)."""
    period = SR / freq
    n, size = int(SR * seconds), int(period)
    line = band(noise(size, rng_of(seed)), None, 1500 + 9000 * bright * strength)
    out, prev = np.zeros(n), 0.0
    keep, mix = 0.5 ** (1 / (freq * seconds * 0.35)), 0.5 + 0.45 * bright
    buf = line.copy()
    for i in range(0, n, size):
        seg = buf[:min(size, n - i)]
        out[i:i + len(seg)] = seg
        shifted = np.concatenate([[prev], buf[:-1]])
        prev = buf[-1]
        buf = keep * (mix * buf + (1 - mix) * shifted)
    return fade(out / (np.abs(out).max() + 1e-9) * strength, 0.0005, 0.08)


def tone(freq=110, seconds=4, attack=1.0, release=1.5, partials=6, bright=0.4, drift=0.003, seed=0, **_):
    """Sustained bed with slow independent drift per partial; `freq` may be a list for a chord."""
    rng, n = rng_of(seed), int(SR * seconds)
    t, out = np.arange(n) / SR, np.zeros((n, 2))
    for f0 in (freq if isinstance(freq, list) else [freq]):
        for p in range(1, partials + 1):
            start = rng.uniform(0, 6.28)  # both sides start together, else low partials cancel when a phone sums them
            for side in (0, 1):
                wob = np.cumsum(np.interp(t, np.linspace(0, seconds, 6), rng.normal(0, drift, 6))) / SR * f0 * p
                am = 1 + 0.25 * np.interp(t, np.linspace(0, seconds, 7), rng.normal(0, 1, 7))
                out[:, side] += bright ** (p - 1) / p * am * np.sin(2 * np.pi * (f0 * p * t + wob * min(1, p / 4)) + start + side * .5)
    env = np.minimum(1, t / max(attack, .01)) ** 1.5 * np.minimum(1, (seconds - t) / max(release, .01)) ** 1.5
    return out / (np.abs(out).max() + 1e-9) * env[:, None]


def air(seconds=0.6, lo=300, hi=5000, peak=0.6, color=0.6, sweep=1.6, seed=0, **_):
    """Movement of air: cloth, a pass-by, a camera whip. Loudest at `peak` (fraction), with the band rising into it."""
    rng, n = rng_of(seed), int(SR * seconds)
    t = np.linspace(0, 1, n)
    env = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6)
    low, high = band(noise(n, rng, color), lo, hi / sweep), band(noise(n, rng, color), lo * sweep, hi)
    flutter = 1 + 0.35 * np.interp(t, np.linspace(0, 1, max(4, int(seconds * 14))), rng.normal(0, 1, max(4, int(seconds * 14))))
    return fade((low * (1 - env * 0.7) + high * env) * env * flutter, 0.01, 0.03)


def thud(freq=58, seconds=0.5, drop=1.8, strength=0.9, seed=0, **_):
    """Low body of an impact. Layer it under a transient; alone it is only a kick drum."""
    n = int(SR * seconds)
    t = np.arange(n) / SR
    f = freq * (1 + (drop - 1) * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (seconds * 0.28))
    return fade((x + 0.25 * band(noise(n, rng_of(seed), 1), 80, 600) * np.exp(-t / 0.04)) * strength, 0.001, 0.05)


def grains(seconds=1.0, per_second=60, lo=1200, hi=7000, size=0.006, strength=0.6, shape="flat", seed=0, **_):
    """Many small contacts: grain, gravel, paper, rain, crackle. shape: flat, rise, fall, swell."""
    rng, n = rng_of(seed), int(SR * seconds)
    out, count = np.zeros(n + SR), rng.poisson(per_second * seconds)
    for _i in range(count):
        u = rng.random()
        u = {"rise": u ** .5, "fall": 1 - u ** .5, "swell": (u + rng.random()) / 2}.get(shape, u)
        k = max(24, int(SR * size * rng.uniform(.4, 2)))
        f = math.exp(rng.uniform(math.log(lo), math.log(hi)))
        g = np.exp(-np.arange(k) / k * 6) * (np.sin(2 * np.pi * f * np.arange(k) / SR) * .5 + rng.standard_normal(k) * .5)
        i = int(u * n)
        out[i:i + k] += g * rng.pareto(2.5) * strength * .3
    return fade(np.tanh(out[:n + SR // 10]), 0.002, 0.05)


def room(seconds=10, color=1.7, lo=40, hi=1600, move=0.25, seed=0, **_):
    """Room tone: the place breathing. Digital zero between sounds is what makes a mix feel pasted."""
    rng, n = rng_of(seed), int(SR * seconds)
    t = np.arange(n) / SR
    out = np.stack([band(noise(n, rng, color), lo, hi) for _ in (0, 1)], 1)
    k = max(4, int(seconds / 1.3))
    out *= (1 + move * np.interp(t, np.linspace(0, seconds, k), rng.normal(0, 1, k)))[:, None]
    return fade(out / (np.abs(out).max() + 1e-9), 0.4, 0.6)


VOICES = {f.__name__: f for f in (struck, pluck, tone, air, thud, grains, room)}


# ---------------------------------------------------------------- recordings, space, mix
def load(path: Path) -> np.ndarray:
    ff = shutil.which("ffmpeg")
    if not ff:
        sys.exit("ffmpeg not found: it is needed to read recordings")
    raw = subprocess.run([ff, "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
    if raw.returncode or not raw.stdout:
        sys.exit(f"cannot read {path}: {raw.stderr.decode(errors='replace')[:200]}")
    return np.frombuffer(raw.stdout, np.float32).reshape(-1, 2).astype(float)


def impulse(size=0.5, seconds=1.0, tone_hz=5200, predelay=0.012, seed=7):
    """A room: early reflections spaced by its size, then a diffuse tail whose highs die first."""
    rng, n = rng_of(seed), int(SR * (seconds + predelay))
    ir = np.zeros((n, 2))
    for side in (0, 1):
        for _ in range(9):
            i = int(SR * (predelay * .3 + rng.uniform(.002, .012 + .045 * size)))
            ir[i, side] += rng.choice([-1, 1]) * rng.uniform(.25, .7)
        start = int(SR * predelay)
        t = np.arange(n - start) / SR
        white = rng.standard_normal(n - start)
        hf, lf = band(white, 1800, tone_hz), band(white, 120, 1800)
        ir[start:, side] += (lf * np.exp(-6.9 * t / seconds) + hf * np.exp(-6.9 * t / (seconds * .55))) * min(1, .35 + size) * .22
    return ir / np.sqrt((ir ** 2).sum(0)).max()


def convolve(x, ir):
    n = len(x) + len(ir) - 1
    m = 2 ** math.ceil(math.log2(n))
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], m) * np.fft.rfft(ir[:, c], m), m)[:n] for c in (0, 1)], 1)


def follow(x, attack=0.02, release=0.35):
    """Block envelope for ducking."""
    hop = 240
    lev = np.sqrt(np.array([np.mean(x[i:i + hop] ** 2) for i in range(0, len(x), hop)]))
    out, cur = np.zeros_like(lev), 0.0
    a, r = math.exp(-hop / SR / attack), math.exp(-hop / SR / release)
    for i, v in enumerate(lev):
        k = a if v > cur else r
        cur = k * cur + (1 - k) * v
        out[i] = cur
    return np.interp(np.arange(len(x)), np.arange(len(lev)) * hop, out)


def limit(x, ceiling=-1.5):
    """Look-ahead peak limiter on 4x oversampled peaks, so the true peak holds after encoding."""
    c, hop = db(ceiling), 48
    m = 4 * len(x)
    up = np.stack([np.fft.irfft(np.fft.rfft(x[:, k]), m) * 4 for k in (0, 1)], 1)
    pk = np.abs(up).max(1)[:len(x) // hop * hop * 4].reshape(-1, hop * 4).max(1)
    need = np.minimum(1, c / np.maximum(pk, 1e-9))
    look = np.array([need[max(0, i - 4):i + 5].min() for i in range(len(need))])
    cur, rel, out = 1.0, math.exp(-hop / SR / 0.12), np.zeros_like(look)
    for i, g in enumerate(look):
        cur = g if g < cur else 1 - (1 - cur) * rel if g >= 1 else min(g, 1 - (1 - cur) * rel)
        out[i] = cur
    out = np.convolve(np.pad(out, 2, mode="edge"), np.ones(5) / 5, "valid")
    out = np.minimum(out, look)
    return x * np.interp(np.arange(len(x)), np.arange(len(out)) * hop + hop / 2, out)[:, None]


def write(path: Path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    dither = (np.random.default_rng(1).random(x.shape) - np.random.default_rng(2).random(x.shape)) / 32768
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x + dither, -1, 1) * 32767).astype("<i2").tobytes())


def measure(path: Path) -> dict:
    ff = shutil.which("ffmpeg")
    if not ff:
        return {}
    r = subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace").stderr
    tail = r[r.rfind("Summary:"):]
    def grab(rx):
        m = re.search(rx, tail)
        return float(m.group(1)) if m else None
    return {"lufs": grab(r"I:\s+(-?[\d.]+|-inf) LUFS"), "lra": grab(r"LRA:\s+(-?[\d.]+) LU"), "true_peak": grab(r"Peak:\s+(-?[\d.]+) dBFS")}


def build(sheet: dict, base: Path):
    total = int(SR * sheet["seconds"])
    pad = total + SR * 6
    space = sheet.get("space", {})
    ir = impulse(space.get("size", .4), space.get("seconds", .8), space.get("tone", 5200), space.get("predelay", .01))
    buses = {name: np.zeros((pad, 2)) for name in {c.get("bus", "fx") for c in sheet["cues"]}}
    sends = {name: np.zeros((pad, 2)) for name in buses}
    for i, c in enumerate(sheet["cues"]):
        if "file" in c:
            x = load(base / c["file"])
            if c.get("in") or c.get("out"):
                x = x[int(SR * c.get("in", 0)):int(SR * c["out"]) if c.get("out") else None]
            x = fade(x, c.get("fade_in", .004), c.get("fade_out", .03))
            lead = c.get("hit", 0)
        else:
            if c.get("voice") not in VOICES:
                sys.exit(f"cue {i}: unknown voice {c.get('voice')!r}; see `soundkit.py voices`")
            args = {k: v for k, v in c.items() if k not in ("t", "voice", "bus", "gain", "pan", "dist", "eq", "why")}
            args.setdefault("seed", i)
            x = VOICES[c["voice"]](**args)
            lead = c.get("seconds", .6) * c.get("peak", .6) if c["voice"] == "air" else 0
        if c.get("eq"):
            x = band(x, *c["eq"]) if x.ndim == 1 else np.stack([band(x[:, k], *c["eq"]) for k in (0, 1)], 1)
        far = c.get("dist", .2)
        if x.ndim == 1:
            if far > .05:
                x = band(x, None, 18000 * (1 - .72 * far))
            a = (c.get("pan", 0) * (1 - .4 * far) + 1) * math.pi / 4
            late = int(SR * .00035 * abs(c.get("pan", 0)))  # interaural delay: a level pan alone sits inside the head
            left, right = np.pad(x, (late if c.get("pan", 0) > 0 else 0, late)), np.pad(x, (late if c.get("pan", 0) < 0 else 0, late))
            m = min(len(left), len(right))
            x = np.stack([left[:m] * math.cos(a), right[:m] * math.sin(a)], 1) * 1.2
        g = db(c.get("gain", 0))
        at = max(0, int(SR * (c["t"] - lead)))
        x = x[:max(0, pad - at)]
        name = c.get("bus", "fx")
        buses[name][at:at + len(x)] += x * g * (1 - .55 * far)
        sends[name][at:at + len(x)] += x * g * (.12 + .75 * far)
    stems = {}
    for name, dry in buses.items():
        b = sheet.get("buses", {}).get(name, {})
        wet = convolve(sends[name], ir)[:pad] * db(b.get("verb", 0)) if b.get("verb", 0) > -60 else 0
        s = (dry + wet) * db(b.get("gain", 0))
        if b.get("eq"):
            s = np.stack([band(s[:, k], *b["eq"]) for k in (0, 1)], 1)
        stems[name] = s[:total]
    for name, b in sheet.get("buses", {}).items():
        if b.get("duck_under") in stems and name in stems:
            e = follow(stems[b["duck_under"]].mean(1))
            depth = 1 - db(-b.get("duck_db", 8))
            stems[name] = stems[name] * (1 - depth * np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1))[:, None]
    mix = sum(stems.values())
    for z in sheet.get("silences", []):  # an authored hole: everything dips, then the next sound owns the space
        t = np.arange(total) / SR
        hole = np.interp(t, [z["from"] - .05, z["from"], z["to"], z["to"] + .004], [1, db(z.get("db", -40)), db(z.get("db", -40)), 1])
        mix = mix * hole[:, None]
    end = min(total, int(SR * sheet.get("fade_out", .05)))
    mix[-end:] *= (np.linspace(1, 0, end) ** 1.5)[:, None]
    return stems, mix


def render(cues: Path, out: Path, stems_dir: Path | None) -> int:
    sheet = json.loads(cues.read_text(encoding="utf-8"))
    stems, mix = build(sheet, cues.parent)
    target, ceiling = sheet.get("target_lufs", -14), sheet.get("ceiling", -1.5)
    gain = 1.0
    for _ in range(3):
        final = limit(mix * gain, ceiling)
        write(out, final)
        got = measure(out).get("lufs")
        if got is None or target is None or abs(got - target) < .3:
            break
        gain *= db(max(-24, min(24, target - got)))
    level = {name: round(20 * math.log10(np.sqrt(np.mean(s[np.abs(s).max(1) > db(-60)] ** 2) or 1e-12) * gain + 1e-9), 1) if np.abs(s).max() > db(-60) else None for name, s in stems.items()}
    if stems_dir:
        for name, s in stems.items():
            write(stems_dir / f"{name}.wav", s * gain)
    print(json.dumps({"out": str(out), "cues": len(sheet["cues"]), "bus_rms_while_active_db": level, "makeup_db": round(20 * math.log10(gain), 1), **measure(out)}))
    return 0


def check(path: Path, cues: Path | None, target: float, picture: Path | None) -> int:
    x = load(path)
    mono, secs = x.mean(1), len(x) / SR
    m, bad = measure(path), []
    if m.get("lufs") is not None and abs(m["lufs"] - target) > 1.5:
        bad.append(f"loudness {m['lufs']} LUFS, target {target}")
    if m.get("true_peak") is not None and m["true_peak"] > -1:
        bad.append(f"true peak {m['true_peak']} dBFS above -1")
    side, mid = np.sqrt(np.mean((x[:, 0] - x[:, 1]) ** 2)), np.sqrt(np.mean((x[:, 0] + x[:, 1]) ** 2))
    if side > mid:
        bad.append("mostly out of phase: it will collapse on a phone speaker")
    run, longest, at = 0, 0, 0
    for i in range(0, len(mono), 480):
        run = run + 1 if np.abs(mono[i:i + 480]).max() < db(-80) else 0
        if run > longest:
            longest, at = run, i / SR
    if longest * .01 > .25:
        bad.append(f"digital silence for {longest * .01:.2f}s ending at {at:.2f}s: a place is never at zero")
    phone = np.stack([band(x[:, k], 350, 9000) for k in (0, 1)], 1)
    kept = 20 * math.log10(np.sqrt(np.mean(phone ** 2)) / (np.sqrt(np.mean(x ** 2)) + 1e-12) + 1e-9)
    if kept < -9:
        bad.append(f"a phone speaker keeps {kept:.0f} dB of the energy: the weight lives where nobody will hear it")
    report = {"seconds": round(secs, 2), **m, "phone_band_db": round(kept, 1)}
    if cues:
        sheet, off, n = json.loads(cues.read_text(encoding="utf-8")), [], 0
        hop = 120
        e = np.log10(np.array([np.mean(mono[i:i + hop] ** 2) for i in range(0, len(mono) - hop, hop)]) + 1e-9)
        for c in sheet["cues"]:
            if not c.get("sync"):
                continue
            n, i = n + 1, int(c["t"] * SR / hop)
            a = max(1, i - 30)
            jump = np.diff(e[a - 1:i + 31])
            if not len(jump) or jump.max() < .12:
                off.append(f"{c['t']:.2f}s: no audible onset")
            elif abs(a + int(jump.argmax()) - i) * hop / SR > .045:
                off.append(f"{c['t']:.2f}s: onset {(a + int(jump.argmax()) - i) * hop / SR * 1000:+.0f} ms")
        report["sync_points"], report["sync_off"] = n, off
        bad += [f"sync {o}" for o in off]
    if picture:
        d = float(subprocess.run([shutil.which("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(picture)],
                                 capture_output=True, text=True).stdout or 0)
        if abs(d - secs) > .08:
            bad.append(f"picture is {d:.2f}s and sound is {secs:.2f}s")
    report["problems"] = bad
    report["not_measured"] = "whether it sounds good, real or right for the scene: someone has to listen"
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("cues", type=Path)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--stems", type=Path)
    c = sub.add_parser("check")
    c.add_argument("mix", type=Path)
    c.add_argument("--cues", type=Path)
    c.add_argument("--target", type=float, default=-14)
    c.add_argument("--picture", type=Path)
    sub.add_parser("voices")
    a = ap.parse_args()
    if a.cmd == "voices":
        for name, f in VOICES.items():
            code = f.__code__
            args = code.co_varnames[:code.co_argcount]
            print(f"{name}({', '.join(f'{k}={v!r}' for k, v in zip(args, f.__defaults__))})\n    {f.__doc__}")
        print("bodies for struck:", ", ".join(BODIES))
        return 0
    return render(a.cues, a.out, a.stems) if a.cmd == "render" else check(a.mix, a.cues, a.target, a.picture)


if __name__ == "__main__":
    sys.exit(main())
