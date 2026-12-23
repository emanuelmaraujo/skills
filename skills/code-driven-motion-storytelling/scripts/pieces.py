#!/usr/bin/env python3
"""Cut a generated sheet on a flat colour into transparent pieces ready to be hinged, stacked or swapped.

  python pieces.py cut sheet.png --out DIR [--names a,b,c]      one trimmed .webp per separate piece, in reading order, + pieces.json (x, y, w, h in the sheet)
  python pieces.py cut pose.png  --out DIR --whole --names rest   keep the full frame: poses that must stay in register

The background colour is read from the border. Ask the generator for one flat colour that the art does not use (#00A8FF, #00FF00), pieces well
separated and no cast shadow. Colour that the background leaked into the edges is removed. Needs Pillow and numpy.
"""
import argparse
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def key(im: Image.Image, lo=.16, hi=.42):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    b = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]), 0)
    d = np.linalg.norm(a - b, axis=2)
    alpha = np.clip((d - lo) / (hi - lo), 0, 1)
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))).astype(np.float32) / 255
    f = np.clip((a - (1 - alpha[..., None]) * b) / np.maximum(alpha[..., None], .05), 0, 1)
    main, rest = int(b.argmax()), [i for i in range(3) if i != int(b.argmax())]     # spill: the background channel may not lead near an edge
    near = np.asarray(Image.fromarray(((alpha < .98) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    cap = f[..., rest].max(2)
    f[..., main] = np.where(near, np.minimum(f[..., main], cap), f[..., main])
    return Image.fromarray((np.dstack([f, alpha]) * 255).round().astype(np.uint8), "RGBA")


def blobs(alpha, k=4, least=.0008):
    m = np.asarray(Image.fromarray(((alpha > 90) * 255).astype(np.uint8)).resize((alpha.shape[1] // k, alpha.shape[0] // k), Image.BOX).filter(ImageFilter.MaxFilter(3))) > 40
    seen, out = np.zeros_like(m), []
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]:
            continue
        q, cells = deque([(y, x)]), []
        seen[y, x] = True
        while q:
            c, r = q.popleft()
            cells.append((c, r))
            for i, j in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if 0 <= i < m.shape[0] and 0 <= j < m.shape[1] and m[i, j] and not seen[i, j]:
                    seen[i, j] = True
                    q.append((i, j))
        if len(cells) > least * m.size:
            out.append(np.array(cells))
    rows, out = [], sorted(out, key=lambda c: c[:, 0].mean())                      # reading order: rows, then left to right
    for c in out:
        if rows and c[:, 0].mean() < rows[-1][0][:, 0].max():
            rows[-1].append(c)
        else:
            rows.append([c])
    return [c for r in rows for c in sorted(r, key=lambda c: c[:, 1].mean())], m.shape


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["cut"])
    p.add_argument("sheet", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--names", default="")
    p.add_argument("--whole", action="store_true")
    p.add_argument("--scale", type=float, default=1)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    im, names = key(Image.open(a.sheet)), [n for n in a.names.split(",") if n]
    log = a.out / "pieces.json"
    book = json.loads(log.read_text()) if log.exists() else {}

    def save(piece, name, box):
        if a.scale != 1:
            piece = piece.resize((round(piece.width * a.scale), round(piece.height * a.scale)), Image.LANCZOS)
        piece.save(a.out / f"{name}.webp", quality=92, method=4)
        book[name] = dict(zip("xywh", map(int, box)))
        print(name, box)
    if a.whole:
        save(im, names[0] if names else a.sheet.stem, (0, 0, *im.size))
    else:
        al = np.asarray(im)[..., 3]
        found, _ = blobs(al)
        for i, c in enumerate(found):
            mask = Image.new("L", (al.shape[1] // 4, al.shape[0] // 4))
            mk = np.zeros((mask.height, mask.width), np.uint8)
            mk[c[:, 0], c[:, 1]] = 255
            mk = np.asarray(Image.fromarray(mk).filter(ImageFilter.MaxFilter(5)).resize(im.size, Image.NEAREST))
            x0, y0, x1, y1 = (max(0, c[:, 1].min() * 4 - 8), max(0, c[:, 0].min() * 4 - 8), min(im.width, c[:, 1].max() * 4 + 12), min(im.height, c[:, 0].max() * 4 + 12))
            one = np.asarray(im).copy()
            one[..., 3] = np.where(mk > 0, one[..., 3], 0)
            save(Image.fromarray(one).crop((x0, y0, x1, y1)), names[i] if i < len(names) else f"{a.sheet.stem}-{i + 1}", (x0, y0, x1 - x0, y1 - y0))
    log.write_text(json.dumps(book, indent=1))


if __name__ == "__main__":
    main()
