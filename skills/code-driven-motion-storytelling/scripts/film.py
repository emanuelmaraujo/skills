#!/usr/bin/env python3
"""Turn a page that can draw any instant into a film, and look at the film before anyone else does.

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
        self.pw = sync_playwright().start()
        self.browser = launch(self.pw)
        self.page = self.browser.new_page(viewport={"width": 640, "height": 640}, device_scale_factor=scale)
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
        self.page.screenshot(path=str(path), type="png")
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


def render(a) -> int:
    ff = need("ffmpeg")
    s = Stage(a.scene, a.scale)
    info = s.info
    s.still(0, Path(tempfile.gettempdir()) / "film_probe.png")
    s.close()
    fps = a.fps or info["fps"]
    first, last = round((a.start or 0) * fps), round((a.end or info["seconds"]) * fps)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="film_") as d:
        frames = list(range(first, last))
        n = max(1, min(a.workers, len(frames)))
        with ProcessPoolExecutor(n) as pool:  # interleaved, so heavy passages are shared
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


def strip(a) -> int:
    from PIL import Image, ImageDraw
    frames, fps, _ = grab(a.film, a.width, "", a.start, a.end)
    pick = [round(i * (len(frames) - 1) / max(1, a.count - 1)) for i in range(min(a.count, len(frames)))]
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
    return {"shots": shots, "render": render, "events": events, "strip": strip, "check": check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
