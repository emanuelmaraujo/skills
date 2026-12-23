"""Scanned materials, skies and models from Poly Haven (CC0), with the licence written down as they arrive.

  python cc0.py find tex wet cobblestone                 ids whose name, tags or categories hold every word
  python cc0.py get tex cobblestone_floor_04 --into cc0  colour, roughness, height, normal, occlusion (1k|2k|4k)
  python cc0.py get hdri overcast_soil_puresky --into cc0
  python cc0.py get model street_lamp_01 --res 1k --into cc0

Then in the scene: st.pbr("street", "cc0/cobblestone_floor_04"), st.hdri(sc, "cc0/x/x.hdr"), st.model("cc0/x/x.gltf").
"""
import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
KINDS = {"tex": "textures", "hdri": "hdris", "model": "models"}


def fetch(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "generic-client"}), timeout=120).read()
    except urllib.error.URLError as error:
        sys.exit(f"could not read {url}: {error}")


def find(kind, words):
    listing = json.loads(fetch(f"{API}/assets?type={KINDS[kind]}"))
    for name, a in sorted(listing.items()):
        text = " ".join([name, a.get("name", ""), *a.get("tags", []), *a.get("categories", [])]).lower()
        if all(w.lower() in text for w in words):
            print(f"{name:40} {', '.join(a.get('tags', [])[:6])}")


def get(kind, name, res, into):
    files, root = json.loads(fetch(f"{API}/files/{name}")), (into / name).resolve()

    def save(url, relative):
        path = (root / relative).resolve()
        if root not in path.parents:
            sys.exit(f"refused a path outside the folder: {relative}")
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(fetch(url))
        print(path)

    if kind == "hdri":
        save(files["hdri"][res]["hdr"]["url"], f"{name}.hdr")
    elif kind == "tex":
        for key in ("Diffuse", "diffuse", "col1", "Rough", "nor_gl", "Displacement", "AO"):
            if key in files:
                form = "jpg" if "jpg" in files[key][res] else "png"
                save(files[key][res][form]["url"], f"{key.lower()}.{form}")
    else:
        main = files["gltf"][res]["gltf"]
        save(main["url"], f"{name}.gltf")
        for relative, item in main["include"].items():
            save(item["url"], relative)
    with open(into / "LICENCES.txt", "a", encoding="utf-8") as log:
        log.write(f"{name} | {kind} {res} | https://polyhaven.com/a/{name} | CC0\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("find", "get"))
    ap.add_argument("kind", choices=KINDS)
    ap.add_argument("words", nargs="+")
    ap.add_argument("--res", default="2k")
    ap.add_argument("--into", type=Path, default=Path("cc0"))
    a = ap.parse_args()
    if a.do == "find":
        find(a.kind, a.words)
    else:
        a.into.mkdir(parents=True, exist_ok=True)
        for word in a.words:
            get(a.kind, word, a.res, a.into)
