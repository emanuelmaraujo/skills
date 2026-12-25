#!/usr/bin/env python3
"""Find Blender and run a scene script headless, with the studio library importable and the result checked.

  python blender_run.py where
  python blender_run.py new DIR [--size 1920x1080] [--seconds 8]    START HERE: a running grey block-out to redraw
  python blender_run.py run scene.py [--limit SECONDS] [-- args for the scene script]
  python blender_run.py sheet FRAMES_DIR_OR_VIDEO --out sheet.png [--count 12]    contact sheet, plus how much moves in each half second
  python blender_run.py encode FRAMES_DIR --fps 24 --out film.mp4 [--audio mix.wav]

Blender is often installed and not on PATH: looking only there is how a usable renderer gets reported as missing.
The scene script does `import studio`. Exit code is non-zero when the script raised, which Blender alone hides.
Standard library only; `sheet` and `encode` need ffmpeg.
"""
from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACES = [r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
          r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
          "/Applications/Blender*.app/Contents/MacOS/Blender", "/usr/bin/blender", "/snap/bin/blender",
          "/opt/blender*/blender", str(Path.home() / "blender*/blender")]


def find_blender() -> str | None:
    if os.environ.get("BLENDER"):
        return os.environ["BLENDER"]
    found = shutil.which("blender")
    if found:
        return found
    hits = [h for p in PLACES for h in glob.glob(p)]

    def version(path: str) -> list[int]:
        digits = "".join(c if c.isdigit() else " " for c in Path(path).parent.name).split()
        return [int(d) for d in digits]
    return max(hits, key=version) if hits else None


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        sys.exit(f"{tool} not found on PATH")
    return path


def frames_of(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.png"))


def run(script: Path, extra: list[str], limit: int) -> int:
    exe = find_blender()
    if not exe:
        print("BLOCKED: Blender not found (PATH, usual folders, $BLENDER). Nothing was installed.")
        return 3
    env = dict(os.environ, PYTHONPATH=str(HERE), PYTHONDONTWRITEBYTECODE="1")
    cmd = [exe, "--background", "--factory-startup", "--python-use-system-env", "--python-exit-code", "7",
           "--python", str(script.resolve()), "--", *extra]
    t0 = time.time()
    p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace")
    noisy = ("Fra:", "Time:", "Read prefs", "Sample ", "Blender quit")
    try:
        for line in p.stdout:  # type: ignore[union-attr]
            if line.strip() and not line.lstrip().startswith(noisy) and not any(w in line for w in ("| Mem:", "| Saved:", "HIPEW")):
                print(line.rstrip(), flush=True)
            if time.time() - t0 > limit:
                raise TimeoutError
        p.wait()
    except (TimeoutError, KeyboardInterrupt):
        p.kill()
        p.wait()
        print(f"stopped after {time.time() - t0:.0f}s (limit {limit}s)")
        return 4
    print(f"blender exit {p.returncode} in {time.time() - t0:.0f}s")
    return p.returncode


def sheet(source: Path, out: Path, count: int) -> int:
    if not source.exists():
        sys.exit(f"nothing at {source}: render first")
    ff = need("ffmpeg")
    out.parent.mkdir(parents=True, exist_ok=True)
    cols = 4
    rows = -(-count // cols)
    tail = f"scale=480:-2,tile={cols}x{rows}:padding=6:color=gray"
    if source.is_dir():
        files = frames_of(source)
        if not files:
            sys.exit(f"no PNG frames in {source}")
        picks = [files[round(i * (len(files) - 1) / max(count - 1, 1))] for i in range(count)]
        listing = out.with_suffix(".txt")
        listing.write_text("".join(f"file '{p.resolve().as_posix()}'\nduration 1\n" for p in picks), encoding="utf-8")
        cmd = [ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-vf", tail, "-frames:v", "1", str(out)]
        code = subprocess.run(cmd).returncode
        listing.unlink()
        return code
    seconds = float(subprocess.run([need("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(source)],
                                   capture_output=True, text=True).stdout)
    return subprocess.run([ff, "-v", "error", "-y", "-i", str(source), "-vf", f"fps={count / seconds:.5f},{tail}", "-frames:v", "1", str(out)]).returncode


def motion(source: Path, fps: int) -> None:
    """How much the picture changes in each half second. A contact sheet cannot show a frozen opening: twelve stills over fourteen
    seconds look the same whether the first one holds for two frames or for forty."""
    if source.is_dir():
        files = frames_of(source)
        stem = files[0].stem
        digits = len(stem) - len(stem.rstrip("0123456789"))
        numbers = [int(f.stem[-digits:]) for f in files]
        if numbers != list(range(numbers[0], numbers[0] + len(files))):
            return print("motion: skipped, these are chosen frames and not a sequence")
        read = ["-framerate", str(fps), "-start_number", str(numbers[0]), "-i", str(source / f"{stem[:-digits]}%0{digits}d.png")]
    else:
        read = ["-i", str(source)]
    w, h = 96, 54
    raw = subprocess.run([need("ffmpeg"), "-v", "error", *read, "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = [raw[i:i + w * h] for i in range(0, len(raw) - w * h + 1, w * h)]
    step = [sum(abs(a - b) for a, b in zip(x, y)) / (w * h) for x, y in zip(fr, fr[1:])]
    half = max(1, fps // 2)
    level = [sum(step[i:i + half]) / len(step[i:i + half]) for i in range(0, len(step), half)]
    print("motion per half second:", " ".join(f"{v:.2f}" for v in level))
    still = [f"{i / 2:g}s" for i, v in enumerate(level) if v < 0.3]
    if level and level[0] < 0.6:
        print("OPENING: almost nothing changes in the first half second. Start inside the action: the first event before 0.5 s.")
    if still:
        print("nearly frozen at", ", ".join(still), "- keep only the holds you chose")


def encode(folder: Path, fps: int, out: Path, audio: Path | None, crf: int) -> int:
    files = frames_of(folder)
    if not files:
        sys.exit(f"no PNG frames in {folder}")
    stem = files[0].stem
    digits = len(stem) - len(stem.rstrip("0123456789"))
    prefix, start = stem[:-digits], int(stem[-digits:])
    gaps = [i for i, f in enumerate(files) if f.stem != f"{prefix}{start + i:0{digits}d}"]
    if gaps:
        sys.exit(f"frame sequence breaks at {files[gaps[0]].name}: a dropped frame would shift every sound cue")
    cmd = [need("ffmpeg"), "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(start),
           "-i", str(folder / f"{prefix}%0{digits}d.png")]
    if audio:
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "256k", "-shortest"]
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", str(crf), "-preset", "slow",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(out)]
    out.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(cmd).returncode


def new(folder: Path, size: str, seconds: float) -> int:
    page = folder / "scene.py"
    if page.exists():
        sys.exit(f"{page} already exists")
    w, h = size.lower().split("x")
    folder.mkdir(parents=True, exist_ok=True)
    text = (HERE / "starter/scene.py").read_text(encoding="utf-8")
    page.write_text(text.replace("__W__", w).replace("__H__", h).replace("__S__", f"{seconds:g}"), encoding="utf-8")
    print(f"{page} runs as it is: python {Path(__file__).name} run {page} -- draft {folder / 'draft'}\n"
          "Fix size, camera and timing in grey, look at the frames, then materials and light. Nothing grey is deliverable.")
    return 0


def main() -> int:
    sys.stdout.reconfigure(errors="replace")  # an object name in another script must not kill a render
    argv = sys.argv[1:]
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    argv = argv[:argv.index("--")] if "--" in argv else argv
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("where")
    n = sub.add_parser("new")
    n.add_argument("dir", type=Path)
    n.add_argument("--size", default="1920x1080")
    n.add_argument("--seconds", type=float, default=8)
    r = sub.add_parser("run")
    r.add_argument("script", type=Path)
    r.add_argument("--limit", type=int, default=7200)
    s = sub.add_parser("sheet")
    s.add_argument("source", type=Path)
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("--count", type=int, default=12)
    s.add_argument("--fps", type=int, default=24)
    e = sub.add_parser("encode")
    e.add_argument("folder", type=Path)
    e.add_argument("--fps", type=int, default=24)
    e.add_argument("--out", type=Path, required=True)
    e.add_argument("--audio", type=Path)
    e.add_argument("--crf", type=int, default=16)
    a = ap.parse_args(argv)
    if a.cmd == "where":
        exe = find_blender()
        print(exe or "BLOCKED: Blender not found")
        return 0 if exe else 3
    if a.cmd == "new":
        return new(a.dir, a.size, a.seconds)
    if a.cmd == "run":
        return run(a.script, extra, a.limit)
    if a.cmd == "sheet":
        code = sheet(a.source, a.out, a.count)
        if a.count > 1:
            motion(a.source, a.fps)
        return code
    return encode(a.folder, a.fps, a.out, a.audio, a.crf)


if __name__ == "__main__":
    sys.exit(main())
