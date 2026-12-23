#!/usr/bin/env python3
"""Make or edit real images (photograph, painting, collage piece, texture, 3D-looking object) with the image model of the person's own Codex login.

  python imagine.py check                                             is there a generator here?
  python imagine.py shot --out foto.png --prompt "..." [--ref a.png ...] [--n 3] [--shape portrait|landscape|square]
  python imagine.py batch shots.json [--parallel 3]                   [{"out": "a.png", "prompt": "...", "refs": ["b.png"], "shape": "portrait"}]

Inside Codex or Antigravity use the native image tool instead; this file exists for agents that have none. --ref passes images to look at: a
subject to keep, a light to match, a picture to edit (say which in the prompt). About one minute an image. Every file is logged as
ai-generated in imagens.json next to it. References are sent to the provider: never a private asset without the person's yes, never a real
person's face to alter. No key, no extra charge: it spends the subscription's allowance. Exit 3 = no generator, so choose another medium.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

LOCK = threading.Lock()
ASK = """Use your built-in image generation tool to make ONE image and save it in this folder as out.png. Do not draw it with code, do not look for other tools, do not improve the idea.
{refs}Shape: {shape}.
DIRECTION (follow it literally; any text not quoted here must not appear in the image):
{prompt}
If you cannot generate images, answer exactly NO IMAGE."""


def codex():
    return shutil.which("codex")


def can() -> bool:
    if not codex():
        return False
    r = subprocess.run([codex(), "features", "list"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return any(l.split()[0] == "image_generation" and l.split()[-1] == "true" for l in r.stdout.splitlines() if l.strip())


def shoot(job: dict) -> bool:
    out = Path(job["out"]).resolve()
    refs = [Path(r).resolve() for r in job.get("refs") or []]
    with tempfile.TemporaryDirectory(prefix="imagine-", ignore_cleanup_errors=True) as tmp:
        cmd = [codex(), "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "--ephemeral"]
        for r in refs:
            cmd += ["-i", str(r)]
        text = ASK.format(refs="".join(f"Attached image {i} is {r.name}.\n" for i, r in enumerate(refs, 1)), shape=job.get("shape", "portrait"), prompt=job["prompt"])
        try:
            p = subprocess.run([*cmd, "-"], input=text, cwd=tmp, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        except subprocess.TimeoutExpired:
            print(f"FAILED {out.name}: no answer in 10 minutes", file=sys.stderr)
            return False
        made = Path(tmp) / "out.png"
        if not made.is_file():
            print(f"FAILED {out.name}: {(p.stdout.strip() or p.stderr.strip())[-300:]}", file=sys.stderr)
            return False
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(made, out)
    with LOCK:
        log = out.parent / "imagens.json"
        data = json.loads(log.read_text(encoding="utf-8")) if log.is_file() else {}
        data[out.name] = {"origin": "ai-generated", "prompt": job["prompt"], "refs": [r.name for r in refs], "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}
        log.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out, flush=True)
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    sub.add_parser("check")
    s = sub.add_parser("shot")
    s.add_argument("--out", required=True)
    s.add_argument("--prompt", required=True, help="text, or @file")
    s.add_argument("--ref", action="append", default=[])
    s.add_argument("--n", type=int, default=1, help="takes, numbered -1, -2...")
    s.add_argument("--shape", default="portrait")
    b = sub.add_parser("batch")
    b.add_argument("file", type=Path)
    for x in (s, b):
        x.add_argument("--parallel", type=int, default=3)
    a = ap.parse_args()
    if not can():
        print("NO GENERATOR: Codex is not installed or its image tool is off. Use a photo, an open archive, 3D or drawing.")
        return 3
    if a.do == "check":
        print("ok: Codex can generate images here")
        return 0
    if a.do == "batch":
        jobs = json.loads(a.file.read_text(encoding="utf-8"))
    else:
        text = Path(a.prompt[1:]).read_text(encoding="utf-8") if a.prompt.startswith("@") else a.prompt
        o = Path(a.out)
        jobs = [{"out": str(o if a.n == 1 else o.with_name(f"{o.stem}-{i}{o.suffix}")), "prompt": text, "refs": a.ref, "shape": a.shape} for i in range(1, a.n + 1)]
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        return 0 if all(list(ex.map(shoot, jobs))) else 1


if __name__ == "__main__":
    sys.exit(main())
