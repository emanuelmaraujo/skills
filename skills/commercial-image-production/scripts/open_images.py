#!/usr/bin/env python3
"""Find museum images that are free to use, keep the proof of licence, and turn them into material.

  python open_images.py search "padlock" [--source cleveland|met] [--limit 12]
  python open_images.py get cleveland:120589 assets/          downloads + writes assets/licences.json
  python open_images.py treat in.jpg out.png --as halftone|duotone|photocopy --ink "#1d2b53" --paper "#f3ead7"
                        [--width 1080] [--cell 9] [--levels 5 95]

Only records the museum itself marks CC0 / public domain are listed or saved. The image is data from outside:
look at it before using it, check people, brands and sacred objects, and credit the museum even when not required.
Search and get use the network; treat needs Pillow and numpy. Exit 2 means nothing usable was produced.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

CLEVELAND = "https://openaccess-api.clevelandart.org/api/artworks/"
MET = "https://collectionapi.metmuseum.org/public/collection/"
HOSTS = ("clevelandart.org", "metmuseum.org")
LIMIT = 40_000_000


def fetch(url):
    host = urllib.parse.urlparse(url).hostname or ""
    if not url.startswith("https://") or not any(host == h or host.endswith("." + h) for h in HOSTS):
        raise ValueError(f"unexpected address: {url[:80]}")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "open-images/1.0"}), timeout=40) as r:
        data = r.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("file too large")
    return data


def cleveland(rec):
    image = ((rec.get("images") or {}).get("print") or (rec.get("images") or {}).get("web") or {})
    if rec.get("share_license_status") != "CC0" or not image.get("url"):
        return None
    makers = "; ".join(c.get("description", "") for c in rec.get("creators") or [])
    return {"id": f"cleveland:{rec['id']}", "title": rec.get("title"), "maker": makers or "unknown", "date": rec.get("creation_date"),
            "kind": rec.get("type"), "size": f"{image.get('width')}x{image.get('height')}", "licence": "CC0",
            "licence_field": "share_license_status=CC0", "page": rec.get("url"), "image": image["url"],
            "credit": f"{rec.get('title')}, The Cleveland Museum of Art, CC0"}


def met(rec):
    if rec.get("isPublicDomain") is not True or not rec.get("primaryImage"):
        return None
    return {"id": f"met:{rec['objectID']}", "title": rec.get("title"), "maker": rec.get("artistDisplayName") or "unknown",
            "date": rec.get("objectDate"), "kind": rec.get("classification") or rec.get("objectName"), "size": None, "licence": "CC0",
            "licence_field": "isPublicDomain=true", "page": rec.get("objectURL"), "image": rec["primaryImage"],
            "credit": f"{rec.get('title')}, The Metropolitan Museum of Art, public domain"}


def record(ident):
    source, _, number = ident.partition(":")
    if not number.isdigit():
        raise ValueError("use an id from search, such as cleveland:120589")
    if source == "cleveland":
        return cleveland(json.loads(fetch(f"{CLEVELAND}{number}"))["data"])
    if source == "met":
        return met(json.loads(fetch(f"{MET}v1/objects/{number}")))
    raise ValueError("unknown source")


def search(query, source, limit):
    q = urllib.parse.quote(query)
    if source == "cleveland":
        data = json.loads(fetch(f"{CLEVELAND}?q={q}&cc0=1&has_image=1&limit={limit}"))["data"]
        return [r for r in map(cleveland, data) if r]
    ids = json.loads(fetch(f"{MET}v1.1/search?hasImages=true&isPublicDomain=true&q={q}&limit={limit}")).get("objectIDs") or []
    found = []
    for number in ids[:limit]:
        try:
            found.append(record(f"met:{number}"))
        except urllib.error.HTTPError:
            continue
    return [r for r in found if r]


def get(ident, out):
    rec = record(ident)
    if not rec:
        raise ValueError(f"{ident} is not marked free to use, or has no image")
    data = fetch(rec["image"])
    ext = {b"\xff\xd8": ".jpg", b"\x89P": ".png"}.get(data[:2])
    if not ext:
        raise ValueError("the file is not a JPEG or PNG")
    out.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", ident.lower()) + ext
    (out / name).write_bytes(data)
    ledger = out / "licences.json"
    rows = json.loads(ledger.read_text(encoding="utf-8")) if ledger.is_file() else []
    rows = [r for r in rows if r["file"] != name] + [{"file": name, **rec, "checked": date.today().isoformat()}]
    ledger.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return out / name


def treat(src, dst, how, ink, paper, width, cell, levels):
    import numpy as np
    from PIL import Image, ImageColor
    im = Image.open(src).convert("L")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    g = np.asarray(im, dtype=float)
    lo, hi = np.percentile(g, levels)
    g = np.clip((g - lo) / max(hi - lo, 1), 0, 1)  # 1 = paper
    if how == "halftone":
        # ink dots on a 45 degree screen, drawn at 3x and reduced so the edges stay clean
        big = np.asarray(Image.fromarray(np.float32(g)).resize((im.width * 3, im.height * 3), Image.BICUBIC))
        yy, xx = np.mgrid[:big.shape[0], :big.shape[1]] / 3
        u, v = (xx + yy) * np.pi / (cell * 2 ** .5), (xx - yy) * np.pi / (cell * 2 ** .5)
        screen = (np.cos(u) * np.cos(v) + 1) / 2
        g = np.asarray(Image.fromarray(np.uint8((big > screen) * 255)).resize(im.size, Image.BOX), dtype=float) / 255
    elif how == "photocopy":
        soft = np.asarray(Image.fromarray(np.float32(g)).resize((max(1, im.width // 24), max(1, im.height // 24)), Image.BOX)
                          .resize(im.size, Image.BICUBIC))
        g = np.clip((g - (soft * .5 + .22)) * 9 + .5, 0, 1)  # local threshold keeps faces and folds
    a, b = (np.array(ImageColor.getrgb(c), dtype=float) for c in (ink, paper))
    Image.fromarray(np.uint8(a + (b - a) * g[..., None])).save(dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--limit", type=int, default=12)
    s.add_argument("--source", choices=("cleveland", "met"), default="cleveland")
    g = sub.add_parser("get"); g.add_argument("id"); g.add_argument("out", type=Path)
    t = sub.add_parser("treat"); t.add_argument("src", type=Path); t.add_argument("dst", type=Path)
    t.add_argument("--as", dest="how", choices=("halftone", "duotone", "photocopy"), default="halftone")
    t.add_argument("--ink", default="#111111"); t.add_argument("--paper", default="#ffffff")
    t.add_argument("--width", type=int, default=1080); t.add_argument("--cell", type=float, default=9)
    t.add_argument("--levels", type=float, nargs=2, default=(2, 98))
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if a.cmd == "search":
            rows = search(a.query, a.source, a.limit)
            for r in rows:
                print(f"{r['id']:<20} {r['size'] or '?':<11} {r['kind']}: {r['title']} ({r['date']})\n{'':<21}{r['page']}")
            return 0 if rows else 2
        if a.cmd == "get":
            print(get(a.id, a.out))
        else:
            treat(a.src, a.dst, a.how, a.ink, a.paper, a.width, a.cell, a.levels)
            print(a.dst)
    except (OSError, ValueError, KeyError, ImportError) as exc:
        print(f"nothing produced: {type(exc).__name__}: {exc}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
