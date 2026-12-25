"""Turn the painted sheets into cut-outs with alpha, shutters that can open, and the lit glass of the blue house.

  python docs/examples/creative-studio-v6.1/ladeira/prep.py build/v61/3d/ladeira
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

root = Path(sys.argv[1])
art, cut = root / "art", root / "cut"
cut.mkdir(exist_ok=True)
info = {}


def alpha(im, dark=False):
    """flood from the border through the plain ground, then pull the edge in one pixel so no white fringe survives"""
    a = np.asarray(im.convert("RGB")).astype(int)
    plain = (a.max(2) < 26) if dark else (a.min(2) > 236)
    m = Image.fromarray((plain * 255).astype("u1"), "L").convert("L")
    w, h = m.size
    m2 = Image.new("L", (w + 2, h + 2), 255)
    m2.paste(m, (1, 1))
    ImageDraw.floodfill(m2, (0, 0), 128)
    keep = Image.fromarray(((np.asarray(m2)[1:-1, 1:-1] != 128) * 255).astype("u1"), "L")
    return keep.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.8))


SHUT = {"casa1": [(254, 443, 474, 655), (581, 761, 474, 655), (587, 773, 1100, 1312)], "casa3": [(184, 353, 655, 848), (899, 1069, 655, 848)],
        "casa4": [(286, 442, 460, 662), (582, 737, 460, 662), (579, 743, 1004, 1290)]}
for name in ("casa1", "casa2", "casa3", "casa4", "morro", "lua"):
    im = Image.open(art / f"{name}.png").convert("RGB")
    al = alpha(im, name == "lua")
    box = al.getbbox()
    full = im.convert("RGBA")
    full.putalpha(al)
    arr = np.asarray(al).copy()
    rows = np.asarray(al.crop(box))
    ridge = next((r for r in range(rows.shape[0]) if (rows[r] > 128).mean() > .55), 0)
    info[name] = {"size": [box[2] - box[0], box[3] - box[1]], "ridge": int(ridge), "ridge_x": [int(v) for v in np.where(rows[ridge + 6] > 128)[0][[0, -1]]], "shutters": []}
    for k, (x0, x1, y0, y1) in enumerate(SHUT.get(name, [])):
        for s, (a, b) in enumerate(((x0, (x0 + x1) // 2), ((x0 + x1) // 2, x1))):
            im.crop((a, y0, b, y1)).save(cut / f"{name}_s{k}{s}.png")
        arr[y0:y1, x0:x1] = 0
        info[name]["shutters"].append([x0 - box[0], x1 - box[0], y0 - box[1], y1 - box[1]])
    full.putalpha(Image.fromarray(arr, "L"))
    full.crop(box).save(cut / f"{name}.png")
    if name == "casa2":   # the panes only: bluish grey glass inside each window
        a = np.asarray(im).astype(int)
        glass = np.zeros(a.shape[:2], "u1")
        for x0, x1 in ((236, 350), (456, 568), (676, 790)):
            for y0, y1 in ((362, 570), (750, 952)):
                z = a[y0:y1, x0:x1]
                glass[y0:y1, x0:x1] = ((z[..., 0] < 150) & (z.max(2) < 165) & (z[..., 2] - z[..., 0] < 95)) * 255
        g = Image.fromarray(glass, "L").filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1))
        lit = Image.new("RGBA", im.size, (255, 196, 92, 0))
        lit.putalpha(g)
        lit.crop(box).save(cut / "casa2_vidro.png")
(root / "cut/info.json").write_text(json.dumps(info, indent=1))
print(info)
W = Image.new("RGBA", (1500, 560), (40, 60, 90, 255))
x = 0
for n in ("casa1", "casa2", "casa3", "casa4"):
    i = Image.open(cut / f"{n}.png")
    if n == "casa2":
        i.alpha_composite(Image.open(cut / "casa2_vidro.png"))
    i.thumbnail((400, 550))
    W.alpha_composite(i, (x, 5))
    x += i.width + 20
W.save(root / "s.png")
