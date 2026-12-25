#!/usr/bin/env python3
"""Cut a film from an edit list: trims, speed, reframing, grade, split audio edits, ducked music, captions, loudness.

  python edit.py probe  FILE...                 streams, duration and measured loudness of each source
  python edit.py cuts   FILE [--threshold 10]   where an existing film already cuts
  python edit.py render cut.json --out film.mp4 [--draft] [--mbps 14]
  python edit.py joins  cut.json --film film.mp4 --out joins.png   six frames around every cut, one row per join

cut.json, times in seconds, paths relative to the file:
{ "width": 1080, "height": 1920, "fps": 24, "lufs": -16,
  "look": "curves=...",                      any ffmpeg filter, applied to every shot after its own grade
  "shots": [
    {"src": "a.mp4", "in": 1.0, "out": 2.5,
     "speed": 1.0,                           0.5 is half speed; sound follows, pitch kept
     "focus": [0.5, 0.4],                    point of the source that stays in frame when the shape changes, 0..1
     "focus_to": [0.6, 0.4],                 optional: the frame travels there during the shot
     "zoom": 1.0,                            above 1 crops in; keep under source width / output width or it goes soft
     "grade": "eq=contrast=1.05",            per-shot correction: make neighbours match here, before the look
     "gain": 0, "mute": false,               dB on the shot's own sound
     "audio_in": -0.3, "audio_out": 0.4,     sound starts 0.3 s before its picture (J) and outlasts it by 0.4 s (L)
     "dissolve": 0}],                        seconds dissolved from the shot before; 0 is a cut
  "music": {"src": "m.wav", "in": 0, "gain": -8, "duck": 6, "fade_out": 1.0},      duck: dB it yields under the shots' sound
  "sounds": [{"src": "hit.wav", "at": 2.0, "gain": -4}],
  "captions": {"file": "words.srt", "font": "Gabarito.ttf", "size": 58, "bottom": 0.18} }

Needs ffmpeg and ffprobe. Captions are drawn with Pillow, so they look the same with any ffmpeg build.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(cmd: list, quiet: bool = True) -> str:
    done = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        sys.exit(f"{Path(str(cmd[0])).name} failed:\n" + "\n".join(done.stderr.strip().splitlines()[-12:]))
    return done.stdout + done.stderr


def probe(path: Path) -> dict:
    data = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout)
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    n, d = (v["avg_frame_rate"].split("/") if v else ("0", "1"))
    return {"seconds": round(float(data["format"]["duration"]), 3), "size": [v["width"], v["height"]] if v else None, "fps": round(int(n) / max(1, int(d)), 3) if v else None,
            "video": v and f"{v['codec_name']} {v.get('pix_fmt')} {v.get('color_space', 'untagged')}", "audio": a and f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch"}


def loudness(path: Path) -> dict:
    text = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = text[text.rfind("Summary:"):]
    pick = lambda k: float(m.group(1)) if (m := re.search(k + r":\s+(-?[\d.]+|-inf)", tail)) else None
    return {"integrated_lufs": pick("I"), "true_peak_dbtp": pick("Peak")}


def tempo(speed: float) -> str:
    """atempo is clean between 0.5 and 2; outside that it is chained."""
    out = []
    while speed < 0.5:
        out.append("atempo=0.5")
        speed /= 0.5
    while speed > 2:
        out.append("atempo=2")
        speed /= 2
    return ",".join(out + [f"atempo={speed:.5f}"])


def layout(cut: dict) -> list[dict]:
    """Place every shot on the timeline, rounded to whole frames."""
    fps, at, out = cut.get("fps", 24), 0.0, []
    for i, s in enumerate(cut["shots"]):
        frames = round((s["out"] - s["in"]) / s.get("speed", 1) * fps)
        if frames < 1:
            sys.exit(f"shot {i + 1}: out must come after in")
        fade = s.get("dissolve", 0) if i else 0
        at -= fade
        out.append({"start": round(at * fps) / fps, "seconds": frames / fps, "dissolve": fade})
        at = out[-1]["start"] + out[-1]["seconds"]
    return out


def picture(s: dict, place: dict, W: int, H: int, fps: float, info: dict, look: str) -> str:
    sw, sh = info["size"]
    k = max(W / sw, H / sh) * s.get("zoom", 1)
    if k > 1.15:
        print(f"note: {Path(s['src']).name} is enlarged {k:.2f}x and will look soft")
    w, h = round(sw * k / 2) * 2, round(sh * k / 2) * 2
    (x0, y0), (x1, y1) = s.get("focus", [.5, .5]), s.get("focus_to", s.get("focus", [.5, .5]))
    n = f"min(1,t/{place['seconds']:.4f})"
    go = f"({n}*{n}*(3-2*{n}))"  # eased at both ends, so a travelling frame does not start with a jerk
    px = lambda a, b, big, small: f"'max(0,min({big - small},({a}+({b}-{a})*{go})*{big}-{small / 2}))'"
    chain = [f"trim={s['in']}:{s['out']}", f"setpts=(PTS-STARTPTS)/{s.get('speed', 1)}", f"fps={fps}", f"scale={w}:{h}:flags=lanczos",
             f"crop={W}:{H}:{px(x0, x1, w, W)}:{px(y0, y1, h, H)}", "setsar=1"]
    chain += [f for f in (s.get("grade"), look) if f]
    return ",".join(chain + ["format=yuv420p", f"trim=duration={place['seconds']:.5f}", "setpts=PTS-STARTPTS"])


def captions(spec: dict, base: Path, W: int, H: int, seconds: float, work: Path) -> list[tuple[Path, float, float]]:
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(base / spec["font"]), spec.get("size", round(W * .052)))
    clock = lambda t: sum(float(x.replace(",", ".")) * m for x, m in zip(t.split(":"), (3600, 60, 1)))
    out = []
    for i, block in enumerate(re.split(r"\n\s*\n", (base / spec["file"]).read_text(encoding="utf-8-sig").strip())):
        rows = block.splitlines()
        when = next(r for r in rows if "-->" in r)
        a, b = (clock(t.strip().split(" ")[0]) for t in when.split("-->"))
        words = rows[rows.index(when) + 1:]
        total = sum(map(len, words))
        for note, bad in ((f"{total / (b - a):.0f} characters a second, 17 is comfortable", total / (b - a) > 17), ("more than two lines", len(words) > 2),
                          ("a line over 42 characters", max(map(len, words)) > 42), ("starts after the film ends", a >= seconds)):
            if bad:
                print(f"note: caption {i + 1}: {note}")
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d, step = ImageDraw.Draw(im), font.size * 1.22
        y = H * (1 - spec.get("bottom", .12)) - step * len(words)
        for line in words:
            wide = d.textlength(line, font=font)
            if wide > W * .92:
                print(f"note: caption {i + 1}: '{line}' is wider than the safe area")
            d.text(((W - wide) / 2, y), line, font=font, fill=(255, 255, 255, 255), stroke_width=max(2, font.size // 14), stroke_fill=(12, 12, 14, 215))
            y += step
        path = work / f"cap{i:03d}.png"
        im.save(path)
        out.append((path, a, b))
    return out


def render(path: Path, out: Path, draft: bool, mbps: int = 14) -> int:
    cut, base = json.loads(path.read_text(encoding="utf-8")), path.resolve().parent
    fps, W, H = cut.get("fps", 24), cut["width"], cut["height"]
    if draft:
        W, H = W // 4 * 2, H // 4 * 2
    places = layout(cut)
    total = places[-1]["start"] + places[-1]["seconds"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="edit-") as tmp:
        work, inputs, graph, voices = Path(tmp), [], [], []
        infos = {}
        for i, (s, p) in enumerate(zip(cut["shots"], places)):
            src = base / s["src"]
            info = infos.setdefault(src, probe(src))
            if s["out"] > info["seconds"] + 1 / fps:
                sys.exit(f"shot {i + 1}: out={s['out']} is past the end of {src.name} ({info['seconds']} s)")
            inputs += ["-i", src]
            graph.append(f"[{i}:v]{picture(s, p, W, H, fps, info, cut.get('look', ''))}[v{i}]")
            if info["audio"] and not s.get("mute"):
                sp = s.get("speed", 1)
                a, b = max(0, s["in"] + s.get("audio_in", 0) * sp), min(info["seconds"], s["out"] + s.get("audio_out", 0) * sp)
                lead = (s["in"] - a) / sp
                start = p["start"] - lead
                if start < 0:
                    a, start = a - start * sp, 0
                long = (b - a) / sp
                soft = min(.02 if not (s.get("audio_in") or s.get("audio_out")) else .12, long / 4)  # never a click at a join
                graph.append(f"[{i}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,{tempo(sp)},aresample=48000,aformat=channel_layouts=stereo,volume={s.get('gain', 0)}dB,"
                             f"afade=t=in:d={soft:.3f},afade=t=out:st={long - soft:.4f}:d={soft:.3f},adelay={round(start * 1000)}:all=1[a{i}]")
                voices.append(f"[a{i}]")
        last = "v0"
        for i, p in enumerate(places[1:], 1):
            if p["dissolve"]:
                graph.append(f"[{last}][v{i}]xfade=transition=fade:duration={p['dissolve']}:offset={p['start']:.5f}[j{i}]")
            else:
                graph.append(f"[{last}][v{i}]concat=n=2:v=1:a=0,fps={fps},settb=AVTB[j{i}]")
            last = f"j{i}"
        n = len(cut["shots"])
        for i, s in enumerate(cut.get("sounds", [])):
            inputs += ["-i", base / s["src"]]
            graph.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s.get('gain', 0)}dB,adelay={round(s['at'] * 1000)}:all=1[s{i}]")
            voices.append(f"[s{i}]")
            n += 1
        bed = f"anullsrc=r=48000:cl=stereo,atrim=duration={total}[quiet]"
        graph.append(bed)
        graph.append(f"[quiet]{''.join(voices)}amix=inputs={len(voices) + 1}:normalize=0:duration=longest,apad,atrim=duration={total}[front]")
        mix = "front"
        if m := cut.get("music"):
            inputs += ["-i", base / m["src"]]
            fade = m.get("fade_out", 1.0)
            graph.append(f"[{n}:a]atrim=start={m.get('in', 0)},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={m.get('gain', -8)}dB,apad,atrim=duration={total},afade=t=out:st={max(0, total - fade)}:d={fade}[bed]")
            n += 1
            if duck := m.get("duck", 0):
                ratio = max(1.5, min(12, 1 + duck / 2))
                graph.append(f"[front]asplit[keep][ear];[bed][ear]sidechaincompress=threshold=0.03:ratio={ratio}:attack=20:release=300[low];[keep][low]amix=inputs=2:normalize=0[mix]")
            else:
                graph.append("[front][bed]amix=inputs=2:normalize=0[mix]")
            mix = "mix"
        if spec := cut.get("captions"):
            spec = {**spec, "size": round(spec.get("size", cut["width"] * .052) * W / cut["width"])}
            for i, (png, a, b) in enumerate(captions(spec, base, W, H, total, work)):
                inputs += ["-i", png]
                graph.append(f"[{last}][{n}:v]overlay=enable='between(t,{a},{b - .5 / fps})'[c{i}]")
                last, n = f"c{i}", n + 1
        graph.append(f"[{last}]format=yuv420p[vout]")
        (work / "graph.txt").write_text(";\n".join(graph), encoding="utf-8")
        rough = work / "rough.mkv"
        crf, preset = (26, "veryfast") if draft else (15, "slow")
        run(["ffmpeg", "-y", "-v", "error", *inputs, "-/filter_complex", work / "graph.txt", "-map", "[vout]", "-map", f"[{mix}]", "-r", fps, "-t", f"{total:.5f}",
             "-c:v", "libx264", "-crf", crf, "-preset", preset, "-maxrate", f"{mbps}M", "-bufsize", f"{mbps * 2}M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "pcm_f32le", rough])
        now, target = loudness(rough), cut.get("lufs", -16)
        gain = 0 if now["integrated_lufs"] in (None, float("-inf")) or now["integrated_lufs"] < -69 else target - now["integrated_lufs"]
        # a fixed gain keeps the mix as it was made; the limiter only catches peaks (it runs at 4x, so peaks between samples count)
        level = f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=disabled,aresample=48000"
        run(["ffmpeg", "-y", "-v", "error", "-i", rough, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", level, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])
    report = {"film": str(out), **probe(out), **loudness(out), "gain_applied_db": round(gain, 1), "cuts_at": [round(p["start"], 3) for p in places[1:]],
              "shot_seconds": [round(p["seconds"], 2) for p in places], "notes": []}
    if abs(report["seconds"] - total) > 1.5 / fps:
        report["notes"].append(f"film is {report['seconds']} s, the edit list says {total:.3f}")
    if report["integrated_lufs"] is not None and gain and abs(report["integrated_lufs"] - target) > 1:
        report["notes"].append("loudness missed the target: peaks are far above the body of the mix, lower them at the source")
    lengths = report["shot_seconds"]
    if len(lengths) > 3 and max(lengths) - min(lengths) < .25 * (sum(lengths) / len(lengths)):
        report["notes"].append("every shot lasts about the same: the cut has a pulse but no phrasing")
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


def joins(path: Path, film: Path, out: Path) -> int:
    from PIL import Image
    cut = json.loads(path.read_text(encoding="utf-8"))
    fps, places = cut.get("fps", 24), layout(cut)
    rows, step = [], [-6, -3, -1, 0, 2, 5]
    with tempfile.TemporaryDirectory(prefix="joins-") as tmp:
        for i, p in enumerate(places[1:]):
            first, row = round(p["start"] * fps), []
            for k in step:
                f = Path(tmp) / f"{i}_{k}.png"
                run(["ffmpeg", "-y", "-v", "error", "-ss", max(0, (first + k - .4) / fps), "-i", film, "-frames:v", 1, "-vf", "scale=-2:360", f])
                row.append(Image.open(f).convert("RGB") if f.exists() else Image.new("RGB", (200, 360)))
            rows.append(row)
    if not rows:
        sys.exit("one shot, no joins")
    w = rows[0][0].width + 6
    sheet = Image.new("RGB", (w * len(step) + 14, 366 * len(rows)), (24, 24, 26))
    for y, row in enumerate(rows):
        for x, im in enumerate(row):
            sheet.paste(im, (x * w + (14 if x > 2 else 0), y * 366))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{out}: {len(rows)} joins, the gap marks the cut")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="do", required=True)
    p = sub.add_parser("probe")
    p.add_argument("files", nargs="+", type=Path)
    p = sub.add_parser("cuts")
    p.add_argument("file", type=Path)
    p.add_argument("--threshold", type=float, default=10)
    p = sub.add_parser("render")
    p.add_argument("cut", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--draft", action="store_true", help="half size, fast encode: for judging rhythm")
    p.add_argument("--mbps", type=int, default=14, help="ceiling: grain and rain can otherwise ask for 40")
    p = sub.add_parser("joins")
    p.add_argument("cut", type=Path)
    p.add_argument("--film", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} is not on PATH")
    if a.do == "probe":
        print(json.dumps({str(f): {**(i := probe(f)), **(loudness(f) if i["audio"] else {})} for f in a.files}, indent=1, ensure_ascii=False))
        return 0
    if a.do == "cuts":
        text = run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.file, "-an", "-vf", f"scdet=threshold={a.threshold}", "-f", "null", "-"])
        print(json.dumps([{"at": round(float(t), 3), "score": float(s)} for s, t in re.findall(r"lavfi\.scd\.score: ([\d.]+), lavfi\.scd\.time: ([\d.]+)", text)], indent=1))
        return 0
    if a.do == "joins":
        return joins(a.cut, a.film, a.out)
    return render(a.cut, a.out, a.draft, a.mbps)


if __name__ == "__main__":
    sys.exit(main())
