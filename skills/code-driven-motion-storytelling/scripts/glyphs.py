#!/usr/bin/env python3
"""Outlines of a variable font as points that JavaScript can bend, widen and morph.

  python glyphs.py FONT.ttf --text "TRIGO" --axis wdth=50,100,150 --fix wght=900 --out letras.js

Writes window.LETRAS = {em, cap, stops, g: {"T": {adv: [..per stop], c: [[contour points per stop]]}}}. The same letter has the same points at
every stop, so width (or weight) can be animated per letter and every point can be displaced. Font licence stays the font's: use OFL."""
import argparse
import json
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont


def flat(font, name, loc, n):
    gs = font.getGlyphSet(location=loc)
    pen = DecomposingRecordingPen(gs)
    gs[name].draw(pen)
    out, cur, p = [], [], None
    for op, a in pen.value:
        if op == "moveTo":
            cur, p = [a[0]], a[0]
        elif op == "lineTo":
            cur += [((p[0] + (a[0][0] - p[0]) * i / n), (p[1] + (a[0][1] - p[1]) * i / n)) for i in range(1, n + 1)]
            p = a[0]
        elif op == "qCurveTo":
            offs = list(a)
            if offs[-1] is None:
                offs = offs[:-1]
                start = ((offs[-1][0] + offs[0][0]) / 2, (offs[-1][1] + offs[0][1]) / 2)
                cur, p = [start], start
                offs.append(start)
            for i in range(len(offs) - 1):
                c = offs[i]
                e = offs[i + 1] if i == len(offs) - 2 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
                for k in range(1, n + 1):
                    u = k / n
                    cur.append(((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * c[0] + u * u * e[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * c[1] + u * u * e[1]))
                p = e
        elif op == "curveTo":
            c, d, e = a
            for k in range(1, n + 1):
                u, v = k / n, 1 - k / n
                cur.append(tuple(v ** 3 * p[j] + 3 * v * v * u * c[j] + 3 * v * u * u * d[j] + u ** 3 * e[j] for j in (0, 1)))
            p = e
        elif op in ("closePath", "endPath"):
            s = cur[0]                                         # the closing side needs points too, or it stays straight when bent
            cur += [((p[0] + (s[0] - p[0]) * i / n), (p[1] + (s[1] - p[1]) * i / n)) for i in range(1, n)]
            out.append([[round(x), round(-y)] for x, y in cur])
    return out, gs[name].width


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("font", type=Path)
    p.add_argument("--text", required=True)
    p.add_argument("--axis", default="")
    p.add_argument("--fix", default="")
    p.add_argument("--points", type=int, default=6, help="points per segment")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--var", default="LETRAS")
    a = p.parse_args()
    font = TTFont(a.font)
    fix = {k: float(v) for k, v in (x.split("=") for x in a.fix.split(",") if x)}
    ax, stops = (a.axis.split("=")[0], [float(v) for v in a.axis.split("=")[1].split(",")]) if a.axis else (None, [0])
    cmap, g = font.getBestCmap(), {}
    for ch in sorted(set(a.text)):
        got = [flat(font, cmap[ord(ch)], {**fix, **({ax: s} if ax else {})}, a.points) for s in stops]
        g[ch] = {"adv": [w for _, w in got], "c": [c for c, _ in got]}
    d = {"em": font["head"].unitsPerEm, "cap": getattr(font["OS/2"], "sCapHeight", 0), "stops": stops, "g": g}
    a.out.write_text(f"window.{a.var}=" + json.dumps(d, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(a.out, len(g), "letters", a.out.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
