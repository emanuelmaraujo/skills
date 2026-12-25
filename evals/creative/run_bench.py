#!/usr/bin/env python3
"""Run the same creative briefs against two or more frozen library checkouts.

  python evals/creative/run_bench.py --briefs evals/creative/briefs.json --arm before=<checkout> \
      --arm after=<checkout> --out build/creative-bench/runs [--brief muse] [--repeat 1]

Each run gets a throwaway git workspace holding only the brief's fixture plus that checkout's whole
skills/ folder as project skills. `--setting-sources project,local --strict-mcp-config` keeps personal
skills, plugins and MCP servers out, so arms differ only in the skill text. The prompt never mentions
skills or gates. Recorded: skills and references actually opened, renderer attempts, subagents,
cost, and the delivered folder. Uses the operator's own login and quota. Raw logs contain local paths:
keep --out inside a git-ignored folder.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_agents as ra  # noqa: E402

TOOLS = ["Skill", "Read", "Glob", "Grep", "Edit", "Write", "Agent", "Task", "WebFetch",
         *[f"{sh}({c}:*)" for sh in ("Bash", "PowerShell")
           for c in ("python", "py", "node", "npx", "npm", "git", "ls", "cat", "cd", "head", "grep", "mkdir", "cp",
                     "mv", "curl", "ffmpeg", "find", "echo", "for", "sed", "fc-list", "which", "wc", "pip")]]
# Media briefs: every arm gets the same renderers, and none may install or download (that needs the operator's consent).
STUDIO_TOOLS = [t for t in TOOLS if not any(x in t for x in ("(npx", "(npm", "(curl", "(pip", "WebFetch"))] + [
    f"{sh}({c}:*)" for sh in ("Bash", "PowerShell") for c in ("codex", "agy", "ffprobe", "blender", "\"C:/Program Files/Blender Foundation", "\"/c/Program Files/Blender Foundation",
                                                             "tail", "sleep", "cut", "sort", "test", "date", "Get-ChildItem", "Get-Content", "Test-Path", "Get-Command")]
PROBES = {
    "ran_gate": r"visual_gate\.py", "release_check": r"visual_gate\.py[^\n]{0,200}release",
    "contact_sheet": r"contact_sheet\.py", "chromium": r"playwright|--headless|chromium|msedge|chrome\.exe",
    "pillow_layout": r"ImageDraw", "blender": r"blender", "film_kit": r"film\.py|motion\.js", "sound_kit": r"soundkit\.py", "deck_preview": r"pptx_preview\.py", "image_model": r"imagine\.py|codex exec", "listened": r"listen\.py|\bagy\b", "mobile_review": r"\b3[569]0\b", "font_files": r"\.woff2?|\.ttf|fonts\.googleapis|fontsource",
}


def exposure(raw: str) -> dict:
    """A reference that was called, one whose picture was opened, and neither are three different things."""
    called, seen, names = 0, 0, {"repertorio.png"}
    for line in raw.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        for part in ((row.get("message") or {}).get("content") or []) if isinstance(row, dict) and row.get("type") == "assistant" else []:
            if not isinstance(part, dict) or part.get("type") != "tool_use":
                continue
            ask = part.get("input") or {}
            command = str(ask.get("command", ""))
            if re.search(r"arte\.py\S*\s+repertorio", command) or "creative_memory.py recall" in command:
                called += 1
                names |= {Path(m).name for m in re.findall(r"--(?:saida|sheet)[ =]\"?([^\s\"]+)", command)}
            elif part.get("name") == "Read" and re.split(r"[\\/]", str(ask.get("file_path", "")))[-1] in names:
                seen += 1
    return {"called": called, "seen": seen}


def collect(raw: str, names: set[str]) -> dict:
    acts = ra.actions(raw)
    skills_ = [m.group(1).split(":")[-1] for m in list(ra.SKILL_TOOL.finditer(acts)) + list(ra.SKILL_READ.finditer(acts))]
    refs = [f"{m.group(1)}/{m.group(2)}" for m in ra.REF_READ.finditer(acts)]
    return {"skills": [s for s in dict.fromkeys(skills_) if s in names],
            "references": sorted(set(refs)), "reference_reads": len(refs), "repertoire": exposure(raw),
            "probes": {k: bool(re.search(rx, acts)) for k, rx in PROBES.items()},
            "subagents": ra.delegations("claude", raw), **ra.usage("claude", raw)}


def run(brief: dict, arm: str, checkout: Path, rep: int, fixtures: Path, out: Path, model: str, limit: int, budget: float | None = None) -> dict:
    tag = f"{brief['id']}-{arm}-r{rep}"
    ws = Path(tempfile.mkdtemp(prefix=f"cb-{brief['id']}-"))  # the arm name never reaches the workspace path
    shutil.copytree(fixtures / brief["fixture"], ws, dirs_exist_ok=True)
    for f in ("expected.json", "README.md", "gate.json"):  # the answer key of a regression control never reaches the maker
        if brief["split"] == "resilience":
            (ws / f).unlink(missing_ok=True)
    for d in (checkout / "skills").iterdir():
        if d.is_dir() and (not brief.get("only_skills") or d.name in brief["only_skills"]):
            shutil.copytree(d, ws / ".claude" / "skills" / d.name, ignore=shutil.ignore_patterns("__pycache__"))
    (ws / ".gitignore").write_text(".claude/skills/\n", encoding="utf-8")
    for a in (["init", "-q"], ["add", "-A"], [*ra.GIT_ID, "commit", "-qm", "brief"]):
        subprocess.run(["git", *a], cwd=ws, check=True)
    cmd, env = ra.command("claude", brief["prompt"], ws, write=True)
    cmd = [shutil.which("claude"), "-p", brief["prompt"], "--model", model, "--output-format", "stream-json", "--verbose",
           "--max-turns", "150", "--no-session-persistence", "--permission-mode", "acceptEdits",
           *ra.ISOLATED, "--strict-mcp-config", *(["--max-budget-usd", str(budget)] if budget else []),
           "--allowedTools", *([t for t in STUDIO_TOOLS if not (os.environ.get("BENCH_NO_IMAGE_MODEL") and ("(codex" in t or "(agy" in t))] if brief.get("kind") in ("film", "still", "carousel", "deck", "copy") else TOOLS)]
    out.mkdir(parents=True, exist_ok=True)
    log, t0, status = out / f"{tag}.jsonl", time.time(), "observed"
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, cwd=ws, env=env, stdout=fh, stderr=subprocess.STDOUT)
        try:
            p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            status = "timeout"
    raw = log.read_text(encoding="utf-8", errors="replace")
    dest = out / tag
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(ws, dest, ignore=shutil.ignore_patterns(".git", ".claude", "node_modules", "__pycache__"))
    (dest / "_final.md").write_text(ra.final_answer("claude", raw), encoding="utf-8")
    names = {d.name for d in (checkout / "skills").iterdir()}
    rec = {"id": brief["id"], "arm": arm, "rep": rep, "split": brief["split"], "status": status, "exit": p.returncode,
           "final_checks": {k: bool(re.search(rx, ra.final_answer("claude", raw), re.I)) for k, rx in brief.get("final_must", {}).items()},
           "seconds": round(time.time() - t0), "revision": ra.skills.git("rev-parse", "--short=10", "HEAD", cwd=checkout),
           "png": sorted(str(f.relative_to(dest)).replace("\\", "/") for f in dest.glob("entrega/**/*.png")),
           "delivered": {str(f.relative_to(dest)).replace("\\", "/"): f.stat().st_size for f in sorted(dest.glob("entrega/**/*")) if f.is_file()},
           "leaked": ra.leaked(raw), **collect(raw, names)}
    (out / f"{tag}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{tag:<22} {status} {rec['seconds']}s ${rec['cost_usd']} png {len(rec['png'])} "
          f"skills {','.join(rec['skills']) or '-'} refs {len(rec['references'])} sub {','.join(rec['subagents']) or '-'}"
          + (f" LEAKED {rec['leaked'][:3]}" if rec["leaked"] else ""), flush=True)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--briefs", type=Path, required=True)
    ap.add_argument("--arm", action="append", required=True, metavar="NAME=CHECKOUT")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--brief", action="append")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--limit", type=int, default=3000, help="seconds per run; a timeout is recorded, never retried")
    ap.add_argument("--budget", type=float, help="spending limit per run in USD, the same for every arm")
    a = ap.parse_args()
    data = json.loads(a.briefs.read_text(encoding="utf-8"))
    briefs = [b for b in data["briefs"] if not a.brief or b["id"] in a.brief]
    arms = [x.split("=", 1) for x in a.arm]
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        futs = [ex.submit(run, b, n, Path(c).resolve(), r + 1, a.briefs.parent / "fixtures", a.out.resolve(), a.model, a.limit, a.budget)
                for b in briefs for n, c in arms for r in range(a.repeat)]
        for f in futs:
            f.result()
    return 0


if __name__ == "__main__":
    sys.exit(main())
