#!/usr/bin/env python3
"""Turn a page that can draw any instant into a film, and look at the film before anyone else does.

  python film.py new    DIR [--size 1080x1920] [--seconds 10]      START HERE: a running greybox with camera, depth, titles and sound to redraw
  python film.py make   DIR [--draft] [--out film.mp4]             picture + sound from its events + the audits below, in one command
  python film.py shots  scene.html --at 0,1.5,4 --out DIR          stills at given seconds, for looking while you animate
  python film.py render scene.html --out film.mp4 [--audio mix.wav] [--from 2 --to 5] [--scale 0.5] [--workers 4] [--crf 16] [--mbps 16]
  python film.py events scene.html --out events.json               what the scene says happened when (footsteps, hits): cue it
  python film.py strip  film.mp4 --out strip.png [--from 2 --to 3] [--count 24]   consecutive frames, to judge arcs and spacing
  python film.py check  film.mp4                                   freezes, slide-like rhythm, cuts, stream facts

The page defines window.film = {width, height, fps, seconds, seek(t), events?, ready?}. seek(t) must draw the same picture for the
same t whatever was drawn before: no Math.random, no clock, no CSS animation. scripts/motion.js does this bookkeeping.
Needs Python Playwright with Chromium, Pillow, numpy and ffmpeg. Network requests from the page are blocked.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def need(tool: str) -> str:
    found = shutil.which(tool)
    if not found:
        sys.exit(f"{tool} not found on PATH")
    return found


def launch(pw):
    """Playwright's own Chromium, else any Chromium-family browser already on the machine. Never downloads one."""
    args = ["--font-render-hinting=none", "--force-color-profile=srgb"]
    tries = [{}, {"channel": "chromium"}, {"channel": "chrome"}, {"channel": "msedge"}]
    if os.environ.get("FILM_BROWSER"):
        tries.insert(0, {"executable_path": os.environ["FILM_BROWSER"]})
    roots = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), Path.home() / "AppData/Local/ms-playwright", Path.home() / ".cache/ms-playwright", Path.home() / "Library/Caches/ms-playwright"]
    for root in filter(None, roots):
        for name in ("chrome-headless-shell*", "headless_shell*", "chrome.exe", "chrome"):
            tries += [{"executable_path": str(p)} for p in sorted(Path(root).glob(f"chromium*/*/{name}"), reverse=True) if p.is_file()]
    for how in tries:
        try:
            return pw.chromium.launch(args=args, **how)
        except Exception as error:  # noqa: BLE001 - each candidate may be missing or too old
            last = str(error).splitlines()[0]
    sys.exit(f"no usable Chromium, Chrome or Edge found ({last}); set FILM_BROWSER to a browser executable")


class Stage:
    """One browser page showing the scene, with the network shut."""

    def __init__(self, scene: Path, scale: float = 1.0):
        from playwright.sync_api import sync_playwright
        self.scale = scale
        self.pw = sync_playwright().start()
        self.browser = launch(self.pw)
        self.page = self.browser.new_page(viewport={"width": 640, "height": 640}, device_scale_factor=scale)
        self.cdp = self.page.context.new_cdp_session(self.page)
        self.errors: list[str] = []
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("console", lambda m: self.errors.append(m.text) if m.type == "error" else None)
        self.page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "blob:")) else r.abort())
        self.page.goto(scene.resolve().as_uri() + "?capture")
        try:
            self.page.wait_for_function("window.film && typeof window.film.seek === 'function'", timeout=15000)
        except Exception:
            self.close()
            sys.exit("the page never defined window.film.seek\n" + "\n".join(self.errors))
        self.info = self.page.evaluate("""async () => { await document.fonts.ready; await (film.ready || 0);
            return {width: film.width, height: film.height, fps: film.fps || 24, seconds: film.seconds} }""")
        self.page.set_viewport_size({"width": self.info["width"], "height": self.info["height"]})

    def still(self, t: float, path: Path):
        self.page.evaluate("t => film.seek(t)", t)
        # same pixels as page.screenshot, lighter compression: two to three times faster to render
        area = {"x": 0, "y": 0, "width": self.info["width"], "height": self.info["height"], "scale": self.scale}
        shot = self.cdp.send("Page.captureScreenshot", {"format": "png", "optimizeForSpeed": True, "clip": area})
        path.write_bytes(base64.b64decode(shot["data"]))
        if self.errors:
            raise RuntimeError(f"page error at t={t:.3f}: {self.errors[0]}")

    def close(self):
        self.browser.close()
        self.pw.stop()


def _worker(job):
    scene, scale, fps, frames, first, folder = job
    s = Stage(Path(scene), scale)
    try:
        for f in frames:
            s.still(f / fps, Path(folder) / f"f_{f - first:05d}.png")
    finally:
        s.close()
    return len(frames)


def shots(a) -> int:
    a.out.mkdir(parents=True, exist_ok=True)
    s = Stage(a.scene, a.scale)
    made = []
    for t in (float(x) for x in a.at.split(",")):
        p = a.out / f"t{t:06.2f}.png"
        s.still(t, p)
        made.append(str(p))
    s.close()
    print(json.dumps({**s.info, "stills": made}, indent=1))
    return 0


def events(a) -> int:
    s = Stage(a.scene)
    got = s.page.evaluate("() => { const e = film.events; return typeof e === 'function' ? e() : e || [] }")
    s.close()
    a.out.write_text(json.dumps({**s.info, "events": got}, indent=1), encoding="utf-8")
    print(f"{len(got)} events -> {a.out}")
    return 0


def render(a, *, staged_info=None) -> int:
    ff = need("ffmpeg")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="film_") as d:
        # make() already inspected the project. The standalone CLI needs its
        # own metadata, but the same page can draw a single-worker export.
        stage = Stage(a.scene, a.scale) if staged_info is None else None
        try:
            info = stage.info if stage is not None else staged_info
            fps = a.fps or info["fps"]
            first, last = round((a.start or 0) * fps), round((a.end or info["seconds"]) * fps)
            frames = list(range(first, last))
            if not frames:
                raise ValueError("empty frame interval")
            n = max(1, min(a.workers, len(frames)))
            if n == 1:
                if stage is None:
                    stage = Stage(a.scene, a.scale)
                for f in frames:
                    stage.still(f / fps, Path(d) / f"f_{f - first:05d}.png")
                done = len(frames)
        finally:
            if stage is not None:
                stage.close()
        if n > 1:
            with ProcessPoolExecutor(n) as pool:  # interleave heavy passages
                done = sum(pool.map(_worker, [(str(a.scene), a.scale, fps, frames[k::n], first, d) for k in range(n)]))
        cmd = [ff, "-v", "error", "-y", "-framerate", str(fps), "-i", f"{d}/f_%05d.png"]
        if a.audio:
            cmd += ["-ss", str(first / fps), "-i", str(a.audio)]
        cmd += ["-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-maxrate", f"{a.mbps}M", "-bufsize", f"{2 * a.mbps}M",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]
        cmd += ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", str(len(frames) / fps)] if a.audio else []
        subprocess.run([*cmd, str(a.out)], check=True)
    print(json.dumps({"out": str(a.out), "frames": done, "fps": fps, "seconds": round(done / fps, 3), "sound": bool(a.audio)}))
    return 0


def probe(path: Path) -> dict:
    return json.loads(subprocess.run([need("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                                     capture_output=True, text=True, check=True).stdout)


def grab(path: Path, width: int, vf: str = "", start=None, end=None):
    import numpy as np
    v = next(x for x in probe(path)["streams"] if x["codec_type"] == "video")
    h = round(width * v["height"] / v["width"] / 2) * 2
    cmd = [need("ffmpeg"), "-v", "error"] + (["-ss", str(start)] if start else []) + (["-to", str(end)] if end else [])
    raw = subprocess.run([*cmd, "-i", str(path), "-vf", f"{vf}scale={width}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, width, 3), eval_rate(v["avg_frame_rate"]), v


def eval_rate(r: str) -> float:
    a, b = r.split("/")
    return float(a) / float(b or 1)


def new(a) -> int:
    w, h = (int(x) for x in a.size.lower().split("x"))
    here = Path(__file__).resolve().parent
    if (a.dir / "scene.html").exists():
        sys.exit(f"{a.dir / 'scene.html'} already exists")
    a.dir.mkdir(parents=True, exist_ok=True)
    page = (here / "starter/scene.html").read_text(encoding="utf-8")
    shutil.copy(here / "motion.js", a.dir)
    ink = here.parents[1] / "graphic-design-production/scripts/ink.js"
    if ink.exists():
        shutil.copy(ink, a.dir)
    else:
        page = page.replace('<script src="ink.js"></script>', "")
    for k, v in (("__W__", w), ("__H__", h), ("__S__", a.seconds)):
        page = page.replace(k, f"{v:g}")
    (a.dir / "scene.html").write_text(page, encoding="utf-8")
    shutil.copy(here / "starter/score.json", a.dir)
    print(f"{a.dir}/scene.html and score.json run as they are: python {Path(__file__).name} make {a.dir} --draft\n"
          "Fix the story and the timing in grey first, look at it, then draw. Nothing grey is deliverable.")
    return 0


def score(sheet: Path, seconds: float, happened: list, out: Path) -> list[str]:
    """score.json + the events of the scene -> a cue sheet for soundkit. Returns events nobody gave a sound to."""
    d = json.loads(sheet.read_text(encoding="utf-8"))
    cues = [{**c, "seconds": seconds} if c.get("seconds") == "all" else dict(c) for c in d.get("beds", [])]
    for e in happened:
        for c in d.get("on", {}).get(e["kind"], []):
            c = dict(c)
            cues.append({**c, "t": round(e["t"] + c.pop("late", 0), 4)})
    for c in cues:
        c.pop("late", None)
        if "file" in c:
            c["file"] = str((sheet.parent / c["file"]).resolve())
    keep = {k: v for k, v in d.items() if k not in ("beds", "on", "about")}
    out.write_text(json.dumps({**keep, "seconds": seconds, "cues": sorted(cues, key=lambda c: c["t"])}, indent=1), encoding="utf-8")
    return sorted({e["kind"] for e in happened} - set(d.get("on", {})))


def staging(scene: Path) -> tuple[dict, list, list[str]]:
    """Walk the film and ask the scene where its words and its important things are."""
    s = Stage(scene)
    info = s.info
    happened = s.page.evaluate("() => { const e = film.events; return typeof e === 'function' ? e() : e || [] }")
    seen = s.page.evaluate("""([fps, n]) => { const all = []; if (!film.ledger) return all;
        for (let i = 0; i < n; i += 3) { film.seek(i / fps); all.push([i / fps, JSON.parse(JSON.stringify(film.ledger()))]); } return all }""", [info["fps"], round(info["seconds"] * info["fps"])])
    s.close()
    w, h = info["width"], info["height"]
    found, shown = {}, {}

    def note(key, t):
        found.setdefault(key, [t, t])[1] = t
    for t, led in seen:
        read = [x for x in led["words"] if x["alpha"] > .15]
        for i, a in enumerate(read):
            shown.setdefault(a["text"], [t, t])[1] = t
            hit = lambda b: min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) > 2 and min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) > 2
            for b in read[i + 1:]:
                if hit(b):
                    note(f'words over words: "{a["text"][:30]}" and "{b["text"][:30]}"', t)
            for b in led["keep"]:
                if hit(b):
                    note(f'"{a["text"][:30]}" crosses {b["id"]}', t)
            if a["x"] < w * .03 or a["x"] + a["w"] > w * .97 or a["y"] < h * .03 or a["y"] + a["h"] > h * .97:
                note(f'"{a["text"][:30]}" touches the edge of the picture', t)
            if h > w and (a["y"] < h * .08 or a["y"] + a["h"] > h * .82):
                note(f'"{a["text"][:30]}" sits where phone apps put their own buttons', t)
            if a["size"] < min(w, h) * .032:
                note(f'"{a["text"][:30]}" is too small for a phone ({a["size"]:.0f}px)', t)
    out = [f"{k} at {a:.2f}-{b:.2f}s" for k, (a, b) in found.items()]
    for text, (a, b) in shown.items():
        need_s = .5 + .28 * len(text.split())
        if b - a + 3 / info["fps"] < need_s and b < info["seconds"] - .3:
            out.append(f'"{text[:30]}" stays {b - a:.1f}s; reading it takes about {need_s:.1f}s')
    if seen and not shown:
        out.append("no words drawn with M.words, so nothing here checked them")
    return info, happened, out


def make(a) -> int:
    scene = a.dir / "scene.html"
    info, happened, notes = staging(scene)
    out = a.out or a.dir / ("draft.mp4" if a.draft else "film.mp4")
    mix = None
    kit = Path(__file__).resolve().parents[2] / "sound-design-and-audio-production/scripts/soundkit.py"
    if (a.dir / "score.json").exists() and kit.exists():
        silent = score(a.dir / "score.json", info["seconds"], happened, a.dir / "cues.json")
        if silent:
            notes.append("events without a sound: " + ", ".join(silent) + " (right if they are silent in the world)")
        mix = a.dir / "mix.wav"
        done = subprocess.run([sys.executable, str(kit), "render", str(a.dir / "cues.json"), "--out", str(mix)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode:
            sys.exit("sound: " + (done.stderr or done.stdout)[-800:])
    elif not kit.exists():
        notes.append("sound-design-and-audio-production is not installed beside this skill: the film is silent")
    ns = argparse.Namespace(scene=scene, out=out, audio=mix, fps=None, start=None, end=None, scale=.5 if a.draft else 1, workers=a.workers, crf=26 if a.draft else 16, mbps=a.mbps)
    render(ns, staged_info=info)
    sheet = out.with_name(out.stem + "-frames.png")
    strip(argparse.Namespace(film=out, events=happened, out=sheet, start=None, end=None, count=24, cols=8 if info["height"] > info["width"] else 6, width=220 if info["height"] > info["width"] else 320))
    if "GREYBOX = true" in scene.read_text(encoding="utf-8"):
        notes.append("still the greybox: judge the timing, then redraw it")
    print(json.dumps({"staging": notes or "words are clear of each other, of what you marked and of the edges"}, indent=1, ensure_ascii=False))
    check(argparse.Namespace(film=out))
    print(f"now open {sheet}")
    return 0


def sample_indices(total, fps, count, events=()):
    """Keep a timeline overview and catch brief action on its first visible frame."""
    n = min(count, total)
    def spaced(size, limit):
        return [round(i * (size - 1) / max(1, limit - 1)) for i in range(limit)]
    uniform = spaced(total, n)
    if not events or n < 3:
        return uniform
    chosen = set(spaced(total, (n + 1) // 2))
    hits = sorted({math.ceil(e["t"] * fps - 1e-8) for e in events
                   if isinstance(e.get("t"), (int, float)) and 0 <= e["t"] <= (total - 1) / fps} - chosen)
    if not hits:
        return uniform
    chosen.update(hits[i] for i in spaced(len(hits), min(len(hits), n - len(chosen))))
    while len(chosen) < n:
        seq = sorted(chosen)
        left, right = max(zip(seq, seq[1:]), key=lambda pair: pair[1] - pair[0])
        chosen.add((left + right) // 2)
    return sorted(chosen)


def strip(a) -> int:
    from PIL import Image, ImageDraw
    frames, fps, _ = grab(a.film, a.width, "", a.start, a.end)
    pick = sample_indices(len(frames), fps, a.count, getattr(a, "events", ()))
    cols = min(len(pick), a.cols)
    h, w = frames.shape[1:3]
    sheet = Image.new("RGB", (cols * (w + 6), math.ceil(len(pick) / cols) * (h + 22)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(pick):
        x, y = i % cols * (w + 6), i // cols * (h + 22)
        sheet.paste(Image.fromarray(frames[f]), (x, y + 18))
        d.text((x + 3, y + 3), f"{(a.start or 0) + f / fps:.2f}s", fill=(230, 230, 230))
    sheet.save(a.out)
    print(f"{len(pick)} frames -> {a.out}")
    return 0


def check(a) -> int:
    import numpy as np
    frames, fps, v = grab(a.film, 160)
    x = frames.astype(np.float32).mean(3)
    diff = np.abs(np.diff(x, axis=0))
    move = diff.mean((1, 2))
    area = (diff > 6).mean((1, 2))  # how much of the picture is doing something
    cuts = [i + 1 for i in range(len(move)) if move[i] > 18 and move[i] > 4 * (np.median(move[max(0, i - 6):i + 7]) + .3)]
    still, runs, k = area < .002, [], 0
    for i, s in enumerate([*still, False]):
        if s:
            k += 1
        else:
            if k / fps >= .5:
                runs.append((round((i - k) / fps, 2), round(k / fps, 2)))
            k = 0
    secs, streams = len(frames) / fps, probe(a.film)["streams"]
    notes = []
    bounds = [0, *cuts, len(frames)]
    front = []
    for s, e in zip(bounds, bounds[1:]):
        if e - s > fps * 1.2:
            act = area[s:e - 1]
            q = max(1, len(act) // 4)
            front.append(float(act[:q].sum() / (act.sum() + 1e-9)))
    if front and sum(f > .7 for f in front) / len(front) > .5:
        notes.append("slide rhythm: in most shots everything happens in the first quarter and then the picture waits")
    held = sum(d for _t, d in runs)
    if held / secs > .35:
        notes.append(f"{held:.1f}s of {secs:.1f}s is frozen: fine for a held title, a slideshow if it is the film")
    if not any(s["codec_type"] == "audio" for s in streams):
        notes.append("no audio stream")
    print(json.dumps({"seconds": round(secs, 3), "size": f"{v['width']}x{v['height']}", "fps": fps, "codec": v["codec_name"], "pix_fmt": v["pix_fmt"], "color": v.get("color_space"),
                      "audio": next((f"{s['codec_name']} {s['sample_rate']} Hz {s['channels']}ch" for s in streams if s["codec_type"] == "audio"), None),
                      "cuts_at": [round(c / fps, 2) for c in cuts], "frozen": runs, "median_active_area": round(float(np.median(area)), 3),
                      "action_in_first_quarter_of_shot": [round(f, 2) for f in front], "notes": notes,
                      "not_measured": "whether the movement has weight, the story reads or the picture is good: open strip and the film"}, indent=1))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("new")
    q.add_argument("dir", type=Path)
    q.add_argument("--size", default="1080x1920")
    q.add_argument("--seconds", type=float, default=10)
    q = s.add_parser("make")
    q.add_argument("dir", type=Path)
    q.add_argument("--draft", action="store_true", help="half size, quick")
    q.add_argument("--out", type=Path)
    q.add_argument("--workers", type=int, default=4)
    q.add_argument("--mbps", type=float, default=16)
    for name in ("shots", "render", "events"):
        q = s.add_parser(name)
        q.add_argument("scene", type=Path)
        q.add_argument("--out", type=Path, required=True)
        if name != "events":
            q.add_argument("--scale", type=float, default=1)
        if name == "shots":
            q.add_argument("--at", default="0")
        if name == "render":
            q.add_argument("--audio", type=Path)
            q.add_argument("--fps", type=float)
            q.add_argument("--from", dest="start", type=float)
            q.add_argument("--to", dest="end", type=float)
            q.add_argument("--workers", type=int, default=4)
            q.add_argument("--crf", type=int, default=16)
            q.add_argument("--mbps", type=float, default=16, help="ceiling: film grain is expensive to encode")
    q = s.add_parser("strip")
    q.add_argument("film", type=Path)
    q.add_argument("--out", type=Path, required=True)
    q.add_argument("--from", dest="start", type=float)
    q.add_argument("--to", dest="end", type=float)
    q.add_argument("--count", type=int, default=24)
    q.add_argument("--cols", type=int, default=8)
    q.add_argument("--width", type=int, default=220)
    q = s.add_parser("check")
    q.add_argument("film", type=Path)
    a = p.parse_args()
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    return {"new": new, "make": make, "shots": shots, "render": render, "events": events, "strip": strip, "check": check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
