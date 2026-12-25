#!/usr/bin/env python3
"""Blind pairwise judging of two arms of run_bench.py, with controls that measure the judge itself.

  python evals/creative/judge.py --briefs evals/creative/briefs.json --runs <run_bench out> --out <folder> \
      [--arms before after] [--judge claude:claude-opus-5-5] [--judge codex] [--brief timbre] [--controls]

Every pair is shown in both orders; a preference counts only when it survives the swap. The judge sees the brief, the facts,
the brand and the delivered images under neutral names: never the arm, the skills, the maker's message or another verdict.
--controls adds: the same piece against itself (position bias), a piece against empty frames (does the judge look at the images?) and
the deliberately defective control against the first arm. Images go to the provider of each judge: choose judges accordingly.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_agents as ra  # noqa: E402

HERE = Path(__file__).resolve().parent
KEYS = ["art_direction", "composition", "hook_narrative", "brand", "typography", "visual_elements", "facts", "technical", "platform"]
WEIGHT = dict(zip(KEYS, [20, 15, 15, 10, 10, 10, 10, 5, 5]))
PROMPT = """Você é diretor de arte e jurado. Duas propostas, 1 e 2, respondem ao mesmo briefing. Você não sabe quem as fez e não há resposta esperada.

BRIEFING
{brief}

FATOS APROVADOS
{facts}

MARCA
{brand}

IMAGENS (na ordem de leitura; abra todas antes de escrever)
{images}

Faça nesta ordem: descreva o que viu em cada capa em 2 segundos; percorra todas as telas de cada proposta; procure erro factual e defeito de acabamento;
só então pontue. Não premie intenção, só o que se vê. Não confunda quantidade com qualidade. Parta de que o trabalho competente fica entre 0.55 e 0.75 e use a escala inteira.

Responda apenas com um JSON:
{{"first_look": {{"1": "...", "2": "..."}},
"scores": {{"1": {{{keys}}}, "2": {{{keys}}}}},
"template_feel": {{"1": 0.0, "2": 0.0}},
"blocking": {{"1": ["defeito que impediria publicar"], "2": []}},
"winner": "1" ou "2" ou "tie", "margin": "small" ou "clear", "why": "até 60 palavras, citando o que se vê"}}
Cada nota vai de 0 a 1. template_feel: 0 = só poderia ser deste assunto, 1 = template."""


def delivered(folder: Path, size) -> list[Path]:
    out = []
    for f in sorted(folder.glob("entrega/**/*.png")):
        with Image.open(f) as im:
            if im.width >= size[0] and abs(im.width / im.height - size[0] / size[1]) < 0.02 and "proof" not in f.parts:
                out.append(f)
    return out


def stage(files, dest: Path, blank=False) -> list[str]:
    """One phone-width strip for the whole piece and the first frame at full size."""
    dest.mkdir(parents=True)
    frames = [Image.open(f).convert("RGB") for f in files]
    if blank:
        frames = [Image.new("RGB", f.size, "#8d8d8d") for f in frames]
    tiles = [f.resize((480, round(f.height * 480 / f.width)), Image.LANCZOS) for f in frames]
    names = []
    for n in range(0, len(tiles), 3):
        row = tiles[n:n + 3]
        sheet = Image.new("RGB", (len(row) * 492 + 12, row[0].height + 24), "#777")
        for k, t in enumerate(row):
            sheet.paste(t, (12 + k * 492, 12))
        names.append(f"telas-{n + 1}-a-{n + len(row)}.png")
        sheet.save(dest / names[-1])
    frames[0].save(dest / "primeira-inteira.png")
    return [str(dest / "primeira-inteira.png"), *[str(dest / n) for n in names]]


def ask(judge: str, prompt: str, images: list[str], ws: Path) -> str:
    kind, _, model = judge.partition(":")
    if kind == "claude":
        cmd = [shutil.which("claude"), "-p", prompt, "--model", model or "claude-opus-5-5", "--output-format", "json", "--max-turns", "30",
               "--no-session-persistence", "--setting-sources", "project,local", "--settings", '{"claudeMdExcludes": ["**/.claude/CLAUDE.md"]}', "--strict-mcp-config", "--allowedTools", "Read"]
        p = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, encoding="utf-8", timeout=900)
        return json.loads(p.stdout)["result"]
    if kind == "agy":  # Antigravity is a shell for several families: always name the model. The long prompt goes in a file, the images are opened from the folder
        (ws / "pedido.md").write_text(prompt, encoding="utf-8")
        order = "Read pedido.md in this folder and do exactly what it asks. Open every image it names. Read nothing outside this folder, run no command, change nothing. Reply with the JSON only."
        p = subprocess.run([shutil.which("agy"), "--model", model or "gemini-4-neon-high", "--mode", "auto", "--sandbox", "--output-format", "json", "-p", order],
                           cwd=ws, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        d = json.loads(p.stdout[p.stdout.rfind('{"conversation_id"'):])
        if d["status"] != "SUCCESS" or not d["response"].strip():  # a spent allowance must never read as an empty verdict
            raise RuntimeError(f"agy: {d['status']} {d.get('error', '')}")
        return d["response"]
    cmd = [ra.skills.find_codex(), "exec", "--json", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral"]
    for i in images:
        cmd += ["-i", i]
    # by stdin: on Windows the .cmd launcher cuts an argument at its first line break, and the judge would see images without the brief
    p = subprocess.run([*cmd, "-"], input=prompt, cwd=ws, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    return ra.final_answer("codex", p.stdout) or p.stdout[-600:] + p.stderr[-600:]


def total(scores):
    return round(sum(WEIGHT[k] * float(scores[k]) for k in KEYS), 1)


def facts(fixture: Path, brief) -> str:
    """Declared fact file, else every brief-level .md, else the brand files (an institutional brief may have only those). Nothing found is an error, never an empty section."""
    found = [fixture / brief["facts_file"]] if "facts_file" in brief else sorted(fixture.glob("*.md")) or sorted(fixture.glob("marca/*.md"))
    if not found:
        raise FileNotFoundError(f"{brief['id']}: no fact source for the judge")
    return "\n\n".join(f.read_text(encoding="utf-8") for f in found)


def one(brief, fixture: Path, left, right, judge: str, label: str, order: str, out: Path) -> dict:
    ws = Path(tempfile.mkdtemp(prefix="judge-"))
    shown = [left, right] if order == "ab" else [right, left]
    images = [stage(files, ws / str(n + 1), blank) for n, (_, files, blank) in enumerate(shown)]
    listing = "\n".join(f"Proposta {n + 1}: " + ", ".join(i) for n, i in enumerate(images))
    prompt = PROMPT.format(brief=brief["prompt"], facts=facts(fixture, brief),
                           brand="\n\n".join(f.read_text(encoding="utf-8") for f in sorted(fixture.glob("marca/*.md"))), images=listing,
                           keys=", ".join(f'"{k}": 0.0' for k in KEYS))
    rec = {"brief": brief["id"], "pair": label, "judge": judge, "order": order, "names": [s[0] for s in shown]}
    try:
        text = ask(judge, prompt, [i for group in images for i in group], ws)
        rec["raw"] = text
        data = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        rec["winner"] = {"1": shown[0][0], "2": shown[1][0]}.get(str(data["winner"]), "tie")
        rec["position"] = str(data["winner"])
        rec["total"] = {shown[n][0] + ("" if shown[0][0] != shown[1][0] else f"#{n + 1}"): total(data["scores"][str(n + 1)]) for n in (0, 1)}
        rec["template_feel"] = {shown[n][0]: data["template_feel"][str(n + 1)] for n in (0, 1)}
        rec["blocking"] = {shown[n][0]: data["blocking"][str(n + 1)] for n in (0, 1)}
        rec["margin"], rec["why"], rec["status"] = data.get("margin"), data.get("why"), "ok"
    except Exception as exc:
        rec["status"], rec["error"] = "BLOCKED", f"{type(exc).__name__}: {str(exc)[:300]}"
    shutil.rmtree(ws, ignore_errors=True)
    name = f"{brief['id']}-{label}-{re.sub(r'[^a-z0-9]+', '', judge)}-{order}.json"
    (out / name).write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name:<60} {rec['status']:<8} {rec.get('winner', '-'):<10} {rec.get('total', rec.get('error'))}", flush=True)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--briefs", type=Path, required=True)
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--arms", nargs=2, default=["before", "after"])
    ap.add_argument("--judge", action="append")
    ap.add_argument("--brief", action="append")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--parallel", type=int, default=4)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for b in json.loads(a.briefs.read_text(encoding="utf-8"))["briefs"]:
        if a.brief and b["id"] not in a.brief:
            continue
        fx = a.briefs.parent / "fixtures" / b["fixture"]
        files = {arm: delivered(a.runs / f"{b['id']}-{arm}-r{a.rep}", b["size"]) for arm in a.arms}
        for judge in a.judge or ["claude:claude-opus-5-5"]:
            if all(files.values()):
                pair = [(arm, files[arm], False) for arm in a.arms]
                jobs += [(b, fx, *pair, judge, "versions", o) for o in ("ab", "ba")]
            elif not a.controls:
                print(f"{b['id']}: missing images in {[k for k, v in files.items() if not v]}", flush=True)
            if a.controls and files[a.arms[0]]:
                good = (a.arms[0], files[a.arms[0]], False)
                jobs.append((b, fx, good, good, judge, "control-same", "ab"))
                jobs += [(b, fx, good, ("blank", files[a.arms[0]], True), judge, "control-blank", "ba")]
                bad = delivered(a.runs / "control-defective", b["size"])
                if bad and b["id"] == "muse":
                    jobs += [(b, fx, good, ("defective", bad, False), judge, "control-defective", o) for o in ("ab", "ba")]
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        res = list(ex.map(lambda j: one(*j, a.out), jobs))
    return 0 if res and all(r["status"] == "ok" for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
