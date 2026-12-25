#!/usr/bin/env python3
"""Get real recordings, with the licence of every file written down beside it. No account, no key.

  python sounds.py find footsteps wood [--place]          recordings whose name has all the words; --place searches field recordings (rain, cafe, street, a town)
  python sounds.py get ID [ID ...] --into audio           download; author, link, licence and hash go to audio/sources.json
  python sounds.py instrument harp --into audio           a sampled instrument, ready for soundkit ("instrument": "audio/harp", "note": "D4")
  python sounds.py instrument                             the list of instruments
  python sounds.py credits audio                          the credit text for the delivery

Only CC0, public domain and CC BY pass; NonCommercial, NoDerivatives and ShareAlike are refused at download, from the licence field at the source.
Sources: Internet Archive (USC / Sunset Editorial film effects, Designer's Choice, radio aporee field recordings), Wikimedia Commons, Versilian VSCO 2 CE
and VCSL. The licence is what the publisher declares: a field recording with audible music or a recognisable voice still needs your judgement.
The first `find` builds a list of names (1-2 min), kept in the user cache. Needs numpy and ffmpeg for instruments.
"""
import argparse
import concurrent.futures as cf
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AGENT = {"User-Agent": "soundkit-sounds/1.0 (open-licence audio fetcher)"}
CACHE = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "soundkit"
SHELVES = "identifier:(Designers-Choice* OR Red_Library* OR SSE_Library*)"
OPEN = re.compile(r"publicdomain|creativecommons\.org/licenses/by/", re.I)
# name: (repository, folder, lowest, highest) - the range is where the real instrument is at home
INSTRUMENTS = {
    "harp": ("VCSL", "Chordophones/Composite Chordophones/Concert Harp/", 36, 91),
    "piano": ("VCSL", "Chordophones/Zithers/Upright Piano, Knight/Sustains/", 33, 91),
    "grand": ("VCSL", "Chordophones/Zithers/Grand Piano, Steinway B/Sus/", 33, 91),
    "marimba": ("VCSL", "Idiophones/Struck Idiophones/Marimba/", 41, 91),
    "vibraphone": ("VCSL", "Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/", 53, 89),
    "glockenspiel": ("VCSL", "Idiophones/Struck Idiophones/Glockenspiel/", 72, 103),
    "handchimes": ("VCSL", "Idiophones/Struck Idiophones/Hand Chimes/", 48, 91),
    "wineglass": ("VCSL", "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/", 60, 86),
    "contrabass-pizz": ("VSCO-2-CE", "Strings/Solo Contrabass/Pizz/", 26, 57),
    "contrabass": ("VSCO-2-CE", "Strings/Solo Contrabass/SusVib/", 26, 60),
    "cello-pizz": ("VSCO-2-CE", "Strings/Cello Section/pizzT/", 36, 69),
    "cello": ("VSCO-2-CE", "Strings/Cello Section/susvib/", 36, 72),
    "viola-pizz": ("VSCO-2-CE", "Strings/Viola Section/pizz/", 48, 79),
    "violin-pizz": ("VSCO-2-CE", "Strings/Violin Section/Pizz/", 55, 91),
    "violins": ("VSCO-2-CE", "Strings/Violin Section/susVib/", 55, 93),
    "violin": ("VSCO-2-CE", "Strings/Solo Violin/Arco Vib/", 55, 93),
    "clarinet": ("VSCO-2-CE", "Woodwinds/Clarinet/susLong/", 50, 86),
    "clarinet-short": ("VSCO-2-CE", "Woodwinds/Clarinet/stac/", 50, 86),
    "bassoon-short": ("VSCO-2-CE", "Woodwinds/Bassoon/stac/", 34, 67),
    "flute": ("VSCO-2-CE", "Woodwinds/Flute/susvib/", 60, 93),
    "horn": ("VSCO-2-CE", "Brass/F Horn/sus/", 41, 74),
}
STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def fetch(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=90) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if k == tries - 1 or getattr(e, "code", 0) in (403, 404):
                raise
            time.sleep(2 * 2 ** k)


def archive(query, rows):
    q = urllib.parse.urlencode({"q": query, "fl[]": ["identifier", "title", "licenseurl"], "rows": rows, "output": "json"}, doseq=True)
    return json.loads(fetch("https://archive.org/advancedsearch.php?" + q)).get("response", {}).get("docs", [])


def item(identifier):
    d = json.loads(fetch("https://archive.org/metadata/" + identifier))
    m, best = d.get("metadata", {}), {}
    for f in d.get("files", []):
        stem, dot, ext = f["name"].rpartition(".")
        rank = {"flac": 0, "wav": 1, "aif": 2, "aiff": 2, "ogg": 3, "mp3": 4}.get(ext.lower())
        if rank is not None and (stem not in best or rank < best[stem][0]):
            best[stem] = (rank, f)
    def secs(v):
        p = [float(x) for x in str(v or 0).split(":")]
        return sum(x * 60 ** i for i, x in enumerate(reversed(p)))
    return m, [{"id": f"archive:{identifier}/{f['name']}", "s": round(secs(f.get("length")), 1), "mb": round(int(f.get("size", 0)) / 1e6, 1)} for _, f in best.values()]


def shelf():
    path = CACHE / "names.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    print("building the list of names once...", file=sys.stderr)
    out, ids = {}, [d["identifier"] for d in archive(SHELVES, 400)]
    def one(i):
        try:
            return item(i)[1]
        except (OSError, ValueError):
            print("  skipped", i, file=sys.stderr)
            return []
    with cf.ThreadPoolExecutor(6) as pool:
        for files in pool.map(one, ids):
            for f in files:  # the same recording sits in a complete set and in its chapter
                out.setdefault((f["id"].rsplit("/", 1)[-1], f["s"]), f)
    out = list(out.values())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out), encoding="utf-8")
    return out


def commons(words, extra=""):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": "filetype:audio " + words, "gsrnamespace": 6, "gsrlimit": 25,
                                "prop": "imageinfo", "iiprop": "url|size|extmetadata"})
    d = json.loads(fetch("https://commons.wikimedia.org/w/api.php?" + (extra or q)))
    if "error" in d:
        raise OSError("Wikimedia Commons: " + d["error"].get("code", "error"))
    return [(p["title"], p["imageinfo"][0]) for p in d.get("query", {}).get("pages", {}).values() if p.get("imageinfo")]


def plain(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def find(words, place, limit):
    rows, low = [], [w.lower() for w in words]
    if place:
        for d in archive(f"mediatype:audio AND identifier:aporee* AND ({' AND '.join(words)})", 12):
            if OPEN.search(d.get("licenseurl", "")):
                for f in item(d["identifier"])[1]:
                    rows.append({**f, "note": d.get("title", "")[:80]})
    else:
        rows = [r for r in shelf() if all(w in r["id"].lower() for w in low)]
    try:
        for title, i in commons(" ".join(words)):
            lic = i["extmetadata"].get("LicenseUrl", {}).get("value", "")
            if OPEN.search(lic) or i["extmetadata"].get("LicenseShortName", {}).get("value", "") == "Public domain":
                rows.append({"id": "commons:" + title, "s": round(i.get("duration") or 0, 1), "mb": round(i["size"] / 1e6, 1)})
    except (OSError, ValueError) as e:
        print("(no Commons results this time:", e, ")", file=sys.stderr)
    for r in rows[:limit]:
        print(f"{r['s']:7.1f}s {r['mb']:6.1f}MB  {r['id']}" + (f"   [{r['note']}]" if r.get("note") else ""))
    print(f"{len(rows)} found" + ("" if rows else ": try one word, in English, or --place"))
    return 0 if rows else 1


def note_down(folder, entry):
    path = folder / "sources.json"
    book = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    book = [e for e in book if e["file"] != entry["file"]] + [{**entry, "seen": datetime.date.today().isoformat()}]
    path.write_text(json.dumps(book, indent=1, ensure_ascii=False), encoding="utf-8")


def short(name):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"_(CS_USC|Nicholas Judy_TDC|TDC)\b|Samsung Galaxy Smartphone|Blue Snowball Microphone", "", name).lower()).strip("-")[:60]


def get(ids, folder, max_mb):
    folder.mkdir(parents=True, exist_ok=True)
    for one in ids:
        kind, _, rest = one.partition(":")
        if kind == "archive":
            identifier, _, name = rest.partition("/")
            m, files = item(identifier)
            hit = next((f for f in files if f["id"] == one), None)
            lic, author = m.get("licenseurl", ""), m.get("creator") or "see link"
            url, page = f"https://archive.org/download/{identifier}/{urllib.parse.quote(name)}", f"https://archive.org/details/{identifier}"
            title, size = Path(name).stem, hit["mb"] if hit else None
        elif kind == "commons":
            q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": rest, "prop": "imageinfo", "iiprop": "url|size|extmetadata"})
            found = commons("", q)
            hit = bool(found)
            if hit:
                i, m = found[0][1], found[0][1]["extmetadata"]
                lic = m.get("LicenseUrl", {}).get("value", "") or ("publicdomain" if m.get("LicenseShortName", {}).get("value") == "Public domain" else "")
                author, url, page, title, size, name = plain(m.get("Artist", {}).get("value")), i["url"], i["descriptionurl"], Path(rest).stem, i["size"] / 1e6, i["url"].split("/")[-1]
        else:
            sys.exit(f"unknown id {one!r}: copy it from `sounds.py find`")
        if not hit:
            sys.exit(f"{one}: not at the source any more")
        if not OPEN.search(lic):
            print(f"REFUSED {title}: licence is {lic or 'not declared'}")
            continue
        if size > max_mb:
            print(f"SKIPPED {title}: {size:.0f} MB, above --max-mb {max_mb}")
            continue
        data = fetch(url)
        out = folder / (short(title) + Path(name).suffix.lower())
        out.write_bytes(data)
        note_down(folder, {"file": out.name, "title": title, "author": author if isinstance(author, str) else ", ".join(author), "page": page, "licence": lic,
                           "credit_required": "/by/" in lic, "mb": round(len(data) / 1e6, 1), "sha256": hashlib.sha256(data).hexdigest()})
        print(f"{out}  {len(data) / 1e6:.1f} MB  {lic}")
    return 0


# ---------------------------------------------------------------- instruments
def read(path, sr=48000):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def true_pitch(x, pitch_class, sr=48000):
    """Libraries number octaves differently, so the name gives the note and the sound gives the octave."""
    import numpy as np
    start = int(np.abs(x).max(1).argmax())
    seg = x.mean(1)[start:start + sr]
    a = np.sqrt(np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)))
    at = lambda f: a[max(0, int(f * .985 / sr * (1 << 18))):int(f * 1.015 / sr * (1 << 18)) + 2].max() if f < sr * .45 else 0
    score = {}
    for m in range(pitch_class + 24, 109, 12):
        f = 440 * 2 ** ((m - 69) / 12)
        score[m] = sum((at(k * f) - at((k - .5) * f)) / k for k in range(1, 7))
    return max(score, key=score.get)


def cents(x, midi):
    """How far a sample is from its note: real libraries are up to a third of a semitone out, which is heard as wrong next to a second instrument."""
    import numpy as np
    x = x.mean(1)
    x = x[int(np.argmax(np.abs(x) > .3 * np.abs(x).max())) + 4800:][:48000]
    if len(x) < 14400:
        return 0.0
    f0, m, f = 440 * 2 ** ((midi - 69) / 12), np.abs(np.fft.rfft(x * np.hanning(len(x)), 2 ** 19)), np.fft.rfftfreq(2 ** 19, 1 / 48000)
    found = []
    for h in (1, 2, 3):
        k = (f > f0 * h * .965) & (f < f0 * h * 1.036)
        j = int(np.argmax(m[k]))
        found.append((m[k][j], 1200 * float(np.log2(f[k][j] / f0 / h))))
    off = max(found)[1]
    return round(off, 1) if abs(off) < 50 else 0.0


def instrument(name, folder, low, high, layers, seconds):
    if name not in INSTRUMENTS:
        print("\n".join(f"{n:16s} {v[0]:10s} MIDI {v[2]}-{v[3]}" for n, v in INSTRUMENTS.items()))
        return 0 if not name else 1
    import numpy as np
    repo, prefix, lo, hi = INSTRUMENTS[name]
    lo, hi = low or lo, high or hi
    tree = CACHE / f"{repo}.json"
    if not tree.is_file():
        tree.parent.mkdir(parents=True, exist_ok=True)
        tree.write_bytes(fetch(f"https://api.github.com/repos/sgossner/{repo}/git/trees/master?recursive=1"))
    groups = {}
    for f in json.loads(tree.read_text(encoding="utf-8"))["tree"]:
        if not f["path"].startswith(prefix) or not f["path"].lower().endswith((".wav", ".flac")):
            continue
        stem = Path(f["path"]).stem
        n = re.search(r"(?:^|[_ -])([A-G])(#|b)?(-?\d)(?=$|[_ -])", stem)
        if n:
            groups.setdefault((int(n[3]) * 12 + STEP[n[1]] + {"#": 1, "b": -1}.get(n[2], 0)), []).append(f["path"])
    out = folder / name
    out.mkdir(parents=True, exist_ok=True)
    raw = f"https://raw.githubusercontent.com/sgossner/{repo}/master/"
    keys, notes, total = sorted(groups), [], 0
    # how far this library's octave numbers are from the sounding ones: ask three notes, take the majority
    votes = []
    def pull(path):
        data = fetch(raw + urllib.parse.quote(path))
        tmp = out / ("raw-" + hashlib.md5(path.encode()).hexdigest()[:8] + Path(path).suffix)
        tmp.write_bytes(data)
        x = read(tmp)
        tmp.unlink()
        return x, len(data)
    held = {}
    for k in {keys[len(keys) // 4], keys[len(keys) // 2], keys[len(keys) * 3 // 4]}:
        held[groups[k][0]] = pull(groups[k][0])
        votes.append(true_pitch(held[groups[k][0]][0], k % 12) - k)
    shift = max(set(votes), key=votes.count)
    want, last = [], -99
    for k in keys:  # a sample every three semitones or so: stretched further it stops sounding like the instrument
        if lo - 2 <= k + shift <= hi + 2 and k - last >= 3:
            want.append(k)
            last = k
    for k in want:
        paths = sorted(groups[k])
        pick = [paths[round(i * (len(paths) - 1) / max(1, layers - 1))] for i in range(min(layers, len(paths)))] if layers > 1 else [paths[len(paths) // 2]]
        for path in dict.fromkeys(pick):
            x, size = held.get(path) or pull(path)
            total += size
            peak = float(np.abs(x).max()) or 1
            on = max(0, int(np.argmax(np.abs(x).max(1) > peak * .03)) - 96)
            x = x[on:on + int(48000 * seconds)].copy()
            tail = min(len(x), 4800)
            x[-tail:] *= np.linspace(1, 0, tail)[:, None]
            file = f"{k + shift}-{len([n for n in notes if n['midi'] == k + shift]) + 1}.flac"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", "-sample_fmt", "s16", str(out / file)], input=(x / peak * .9).astype("<f4").tobytes(), check=True)
            notes.append({"file": file, "midi": k + shift, "cents": cents(x, k + shift), "level": round(peak, 4), "from": path})
    (out / "instrument.json").write_text(json.dumps({"name": name, "notes": notes}, indent=1), encoding="utf-8")
    note_down(folder, {"file": name + "/", "title": f"{repo}: {prefix.rstrip('/')}", "author": "Versilian Studios and contributors", "page": f"https://github.com/sgossner/{repo}",
                       "licence": "https://creativecommons.org/publicdomain/zero/1.0/", "credit_required": False, "mb": round(total / 1e6, 1), "octave_shift_measured": votes})
    print(f"{out}: {len(notes)} samples, MIDI {notes[0]['midi']}-{notes[-1]['midi']}, {total / 1e6:.0f} MB downloaded, octave check {votes}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    f = sub.add_parser("find")
    f.add_argument("words", nargs="+")
    f.add_argument("--place", action="store_true")
    f.add_argument("--max", type=int, default=30)
    g = sub.add_parser("get")
    g.add_argument("ids", nargs="+")
    g.add_argument("--into", type=Path, required=True)
    g.add_argument("--max-mb", type=float, default=25)
    i = sub.add_parser("instrument")
    i.add_argument("name", nargs="?", default="")
    i.add_argument("--into", type=Path, default=Path("audio"))
    i.add_argument("--low", type=int, help="MIDI number")
    i.add_argument("--high", type=int)
    i.add_argument("--layers", type=int, default=2, help="samples per note, soft to loud")
    i.add_argument("--seconds", type=float, default=6)
    c = sub.add_parser("credits")
    c.add_argument("folder", type=Path)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.do == "find":
        return find(a.words, a.place, a.max)
    if a.do == "get":
        return get(a.ids, a.into, a.max_mb)
    if a.do == "instrument":
        return instrument(a.name, a.into, a.low, a.high, a.layers, a.seconds)
    for e in json.loads((a.folder / "sources.json").read_text(encoding="utf-8")):
        print(f"{'CREDIT ' if e['credit_required'] else ''}{e['file']}: \"{e['title']}\", {e['author']}, {e['licence']}, {e['page']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
