#!/usr/bin/env python3
"""Make or edit real images (photograph, painting, collage piece, texture, 3D-looking object) with the image model behind the person's own Antigravity or Codex login, or one on their own machine.

  python imagine.py check                                             is there a generator here?
  python imagine.py shot --out foto.png --prompt "..." [--ref a.png ...] [--n 3] [--shape portrait|landscape|square]
  python imagine.py batch shots.json [--parallel 3]                   [{"out": "a.png", "prompt": "...", "refs": ["b.png"], "shape": "portrait"}]

Inside Codex or Antigravity use the native image tool instead; this file exists for agents that have none. --ref passes images to look at: a
subject to keep, a light to match, a picture to edit (say which in the prompt). About one minute an image. Every file is logged as
ai-generated in imagens.json next to it. Order: Antigravity (agy), then the local model, then Codex; one that is spent or absent is skipped.
--engine picks one. The local model (IMAGINE_LOCAL = folder with sd-cli, Z-Image-Turbo, Qwen3-4B and the VAE) costs nothing and sends nothing out,
is good at plain photographs and takes no --ref. It gave a slanted view both times a straight overhead one was asked, and it evens out
variety and cutaways: plan the layout for the picture it gives, or use another engine. References are sent to the provider: never a private asset without the person's yes, never a real
person's face to alter. No key, no extra charge: it spends the subscription's allowance. The exception is --engine gemini: it spends money or credits
on the person's own GEMINI_API_KEY, so it runs only when named, never as a fallback, never retries, and stops at IMAGINE_GEMINI_DAY requests a day
(10 by default). It takes --ref and any ratio as --shape 9:16. Exit 3 = no generator, so choose another medium.
Exit 4 = every allowance spent until the hour printed (it is shared with the person's own use): shoot what decides the piece first.
"""
import argparse
import base64
import concurrent.futures as cf
import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

LOCK = threading.Lock()
GPU = threading.Lock()
LIMIT = {}  # engine: when it comes back. A spent engine is not asked again in this run
ASK = """Use your built-in image generation tool to make ONE image and save it in this folder as out.png. Do not draw it with code, do not look for other tools, do not improve the idea.
{refs}Shape: {shape}.
DIRECTION (follow it literally; any text not quoted here must not appear in the image):
{prompt}
If the image tool refuses or is missing, do not try again: answer NO IMAGE and copy its error message word for word, including when the quota resets."""


def codex():
    return shutil.which("codex")


def local() -> dict | None:
    """The parts of the local model, or None. Nothing is ever downloaded from here."""
    root = os.environ.get("IMAGINE_LOCAL")
    if not root or not Path(root).is_dir():
        return None
    files = [p for p in Path(root).rglob("*") if p.is_file()]
    want = {"cli": r"^sd-cli(\.exe)?$", "model": r"z[-_]image.*\.(gguf|safetensors)$", "llm": r"qwen3.*4b.*\.(gguf|safetensors)$", "vae": r"^ae\.safetensors$"}
    got = {k: next((p for p in files if re.search(rx, p.name, re.I)), None) for k, rx in want.items()}
    return got if all(got.values()) else None


def engines() -> list[str]:
    found = (["agy"] if shutil.which("agy") else []) + (["local"] if local() else [])
    if codex():
        r = subprocess.run([codex(), "features", "list"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if any(l.split()[0] == "image_generation" and l.split()[-1] == "true" for l in r.stdout.splitlines() if l.strip()):
            found.append("codex")
    return found


def key() -> str:
    """The person's own key, from the environment only. A key just saved on Windows is not in the programs already open, so look where it was saved."""
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return str(winreg.QueryValueEx(k, "GEMINI_API_KEY")[0]).strip()
    except (ImportError, OSError):
        return ""


def book() -> bool:
    """Count one paid request before it is sent. False = today's ceiling was reached."""
    file = Path(os.environ.get("IMAGINE_GEMINI_LOG") or Path.home() / ".imagine-gemini.json")
    with LOCK:
        days = json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}
        today = time.strftime("%Y-%m-%d")
        if days.get(today, 0) >= int(os.environ.get("IMAGINE_GEMINI_DAY", "10")):
            return False
        days[today] = days.get(today, 0) + 1
        file.write_text(json.dumps(days), encoding="utf-8")
    return True


def gemini(job: dict, refs: list, tmp: Path) -> tuple[list, str]:
    """One paid request to the Gemini API. No retry: a failed one may have been charged."""
    kinds = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
    if any(r.suffix.lower() not in kinds for r in refs):
        return [], "references must be PNG or JPEG"
    shape = job.get("shape", "portrait")
    body = {"model": os.environ.get("IMAGINE_GEMINI_MODEL", "gemini-nano-banana-3"),
            "input": [{"type": "text", "text": job["prompt"]},
                      *({"type": "image", "mime_type": kinds[r.suffix.lower()], "data": base64.b64encode(r.read_bytes()).decode()} for r in refs)],
            "response_format": {"type": "image", "aspect_ratio": {"landscape": "16:9", "square": "1:1", "portrait": "3:4"}.get(shape, shape), "image_size": "2K"}}
    ask_for = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(body).encode(),
                                     {"x-goog-api-key": key(), "Content-Type": "application/json", "Api-Revision": "2026-05-20"})
    if not book():
        LIMIT["gemini"] = "tomorrow (own daily ceiling, IMAGINE_GEMINI_DAY)"
        return [], "today's ceiling of paid requests was reached"
    try:
        with urllib.request.urlopen(ask_for, timeout=300) as answer:
            data = json.load(answer)
    except urllib.error.HTTPError as e:
        return [], f"HTTP {e.code}: " + e.read().decode("utf-8", "replace")[:250]
    except (OSError, ValueError) as e:
        return [], f"no usable answer: {type(e).__name__}"
    made = [c["data"] for s in data.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "image" and c.get("data")]
    if not made:
        return [], "the answer had no image"
    raw = base64.b64decode(made[0])
    (tmp / "out.png").write_bytes(raw)
    if not raw.startswith(b"\x89PNG") and Path(job["out"]).suffix.lower() == ".png":
        try:
            from PIL import Image
            Image.open(tmp / "out.png").save(tmp / "out.png", "PNG")
        except (ImportError, OSError):
            pass  # keep the picture that was paid for, whatever its format
    return [tmp / "out.png"], ""


def ask(engine: str, text: str, refs: list, tmp: Path) -> tuple[list, str]:
    """One request to one engine: where the image may be, and what was said."""
    if engine == "codex":
        cmd = [codex(), "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "--ephemeral"]
        for r in refs:
            cmd += ["-i", str(r)]
        p = subprocess.run([*cmd, "-"], input=text, cwd=tmp, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        session = re.search(r"session id: ([\w-]+)", p.stderr)
        own = sorted((Path.home() / ".codex/generated_images" / session.group(1)).glob("*.png")) if session else []
        return [tmp / "out.png", *own[-1:]], p.stdout + p.stderr  # Codex keeps its own copy of what this session made
    # the Windows launcher cuts an argument at a line break, so the direction travels in a file
    (tmp / "pedido.txt").write_text(text, encoding="utf-8")
    for r in refs:
        shutil.copyfile(r, tmp / r.name)
    said, talk = "", []
    # the image is made in the background, and agy may end its turn before it lands, which cancels it: wake the same conversation and wait again
    for order in ("Read pedido.txt in this folder and do exactly what it asks. The attached images are files in this folder. The image tool runs in the background: "
                  "do not end your turn until you have seen out.png in this folder.",
                  *["out.png is not in this folder yet. Wait for the image tool, or call it again if it stopped, save out.png here, and only then answer."] * 2):
        p = subprocess.run([shutil.which("agy"), "--mode", "auto", "--output-format", "json", *talk, "-p", order],
                           stdin=subprocess.DEVNULL, cwd=tmp, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        said += p.stdout + p.stderr
        ident = re.search(r'"conversation_id":\s*"([\w-]+)"', p.stdout)
        if (tmp / "out.png").is_file() or not ident or re.search(r"NO IMAGE|quota|RESOURCE_EXHAUSTED", said, re.I):
            break
        talk = ["--conversation", ident.group(1)]
    return [tmp / "out.png"], said


@contextlib.contextmanager
def card():
    """One image at a time on the graphics card, across processes too. A lock left by a dead run expires."""
    held = Path(tempfile.gettempdir()) / "imagine-gpu.lock"
    with GPU:
        while True:
            try:
                os.close(os.open(held, os.O_CREAT | os.O_EXCL))
                break
            except OSError:
                try:
                    if time.time() - held.stat().st_mtime > 960:
                        held.unlink()
                        continue
                except OSError:
                    pass
                time.sleep(2)
        try:
            yield
        finally:
            held.unlink(missing_ok=True)


def draw(job: dict, refs: list, tmp: Path) -> tuple[list, str]:
    """The local model: about 80 s an image on a 12 GB card, one at a time."""
    if refs:
        return [], "the local model takes no references"
    has = local()
    w, h = {"landscape": (1536, 1024), "square": (1248, 1248)}.get(job.get("shape", "portrait"), (1024, 1536))
    with card():
        p = subprocess.run([str(has["cli"]), "--diffusion-model", str(has["model"]), "--llm", str(has["llm"]), "--vae", str(has["vae"]), "-p", job["prompt"], "--cfg-scale", "1.0", "--steps", "8",
                            "-W", str(w), "-H", str(h), "--offload-to-cpu", "--diffusion-fa", "--vae-tiling", "-s", "-1", "-o", str(tmp / "out.png")],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    return [tmp / "out.png"], p.stdout + p.stderr


def attempt(engine: str, job: dict, refs: list, out: Path) -> bool:
    # plain mkdir: since Python 3.12.4 tempfile makes owner-only folders on Windows, and what Codex's sandbox user writes there cannot be read back
    tmp = Path(tempfile.gettempdir()) / f"imagine-{uuid.uuid4().hex[:10]}"
    tmp.mkdir()
    try:
        text = ASK.format(refs="".join(f"Attached image {i} is {r.name}.\n" for i, r in enumerate(refs, 1)), shape=job.get("shape", "portrait"), prompt=job["prompt"])
        try:
            places, said = {"local": draw, "gemini": gemini}[engine](job, refs, tmp) if engine in ("local", "gemini") else ask(engine, text, refs, tmp)
        except subprocess.TimeoutExpired:
            places, said = [], "no answer in 10 minutes"
        out.parent.mkdir(parents=True, exist_ok=True)
        for made in places:
            try:
                shutil.copyfile(made, out)
                return True
            except OSError:
                continue
        if engine not in LIMIT and re.search(r"hit your usage limit|quota|RESOURCE_EXHAUSTED", said, re.I):
            back = re.search(r"try again (?:at|in) [^\n.\"]*|reset after \w+", said)
            LIMIT[engine] = back.group(0) if back else "hour unknown"
        print(f"{engine} did not make {out.name}: {said.strip()[-300:]}", file=sys.stderr)
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def shoot(job: dict) -> bool:
    out = Path(job["out"]).resolve()
    refs = [Path(r).resolve() for r in job.get("refs") or []]
    engine = next((e for e in job["engines"] if e not in LIMIT and attempt(e, job, refs, out)), None)
    if not engine:
        return False
    with LOCK:
        log = out.parent / "imagens.json"
        data = json.loads(log.read_text(encoding="utf-8")) if log.is_file() else {}
        data[out.name] = {"origin": "ai-generated", "engine": engine, "prompt": job["prompt"], "refs": [r.name for r in refs], "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}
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
        x.add_argument("--engine", choices=("agy", "local", "codex", "gemini"))
    a = ap.parse_args()
    if getattr(a, "engine", None) == "gemini":
        if not key():
            print("NO KEY: GEMINI_API_KEY is not set on this machine. The person creates and saves it; never ask for it in the chat.")
            return 3
        have = ["gemini"]
    else:
        have = [e for e in engines() if getattr(a, "engine", None) in (None, e)]
    if not have:
        print("NO GENERATOR: no Antigravity, local model or Codex here. Use a photo, an open archive, 3D or drawing.")
        return 3
    if a.do == "check":
        if key():
            print("paid, only with --engine gemini: the person's Gemini key is saved")
        print("ok:", " then ".join(have), "(the allowance left cannot be seen from here)")
        return 0
    if a.do == "batch":
        jobs = json.loads(a.file.read_text(encoding="utf-8"))
    else:
        text = Path(a.prompt[1:]).read_text(encoding="utf-8") if a.prompt.startswith("@") else a.prompt
        o = Path(a.out)
        jobs = [{"out": str(o if a.n == 1 else o.with_name(f"{o.stem}-{i}{o.suffix}")), "prompt": text, "refs": a.ref, "shape": a.shape} for i in range(1, a.n + 1)]
    for j in jobs:
        j["engines"] = have
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        done = list(ex.map(shoot, jobs))
    if LIMIT and not all(done):
        print(f"ALLOWANCE SPENT: {LIMIT}. Still missing: " + ", ".join(j["out"] for j, ok in zip(jobs, done) if not ok), file=sys.stderr)
        return 4
    return 0 if all(done) else 1


if __name__ == "__main__":
    sys.exit(main())
