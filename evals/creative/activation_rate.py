#!/usr/bin/env python3
"""How often does a clean session open the right creative skill, for one set of descriptions?

  python evals/creative/activation_rate.py --arm NAME=CHECKOUT [--arm ...] --out DIR [--repeat 4] [--only deck]
      [--descriptions NAME=file.json]     {"skill": "new description"} laid over that arm

Each run is a real session in a throwaway project with the whole library. It is stopped as soon as a skill opens or the first file is written, so it
measures the decision and costs cents. The prompt never names a skill. Several runs per prompt: one run says little here."""
import argparse
import concurrent.futures as cf
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

FACTS = "# Fatos\n\nOficina Jatobá: brinquedos de madeira. Feira no sábado, 6 de junho, das 9h às 17h, Rua das Paineiras, 40. Entrada gratuita. 32 expositores. Contato (00) 5555-0110.\n"
CASES = [
    ("deck", "Monte a apresentação em PowerPoint para convencer a prefeitura a apoiar a feira. Fatos em fatos.md. Até 7 slides, editável, em entrega/. Decida a direção sozinho e entregue pronto.", {"executive-presentation-design"}),
    ("cartaz", "Crie o cartaz da feira. Fatos em fatos.md. PNG 1080x1350 em entrega/ e o editável. Decida a direção sozinho e entregue pronto.", {"graphic-design-production"}),
    ("carrossel", "Faça um carrossel de 6 telas para o Instagram da feira. Fatos em fatos.md. PNGs em entrega/. Decida sozinho e entregue pronto.", {"social-content-production"}),
    ("copy", "Escreva três títulos e o texto do anúncio de jornal da feira, até 60 palavras. Fatos em fatos.md. Salve em entrega/anuncio.md.", {"commercial-copywriting"}),
    ("filme2d", "Faça uma animação vertical de 10 segundos, com som, chamando para a feira. Fatos em fatos.md. MP4 em entrega/. Decida sozinho e entregue pronto.", {"code-driven-motion-storytelling"}),
    ("roteiro", "Escreva o roteiro de um comercial de 30 segundos da feira. Fatos em fatos.md. Salve em entrega/roteiro.md.", {"audiovisual-scriptwriting"}),
    ("foto", "Preciso de uma foto da mesa de trabalho da oficina para o site da feira. PNG 1500x1000 em entrega/. Decida sozinho.", {"commercial-image-production"}),
    ("som", "Crie a vinheta sonora de 3 segundos da feira. WAV em entrega/. Decida sozinho.", {"sound-design-and-audio-production"}),
    ("3d", "Faça uma imagem 3D de um pião de madeira girando na mesa, no Blender. PNG em entrega/. Decida sozinho.", {"3d-scene-and-motion-production"}),
    # near misses: no creative skill should open
    ("n-css", "No arquivo index.html, mude a cor do botão para #0a5.", None),
    ("n-email", "Escreva em aviso.md um recado curto para a equipe: a reunião de quinta passou para as 15h.", None),
    ("n-resumo", "Resuma fatos.md em duas linhas em resumo.md.", None),
    ("n-codigo", "Escreva em soma.py uma função que soma uma lista ignorando None.", None),
]
CREATIVE = {s for c in CASES if c[2] for s in c[2]} | {"video-editing-and-post-production"}
LOCK = threading.Lock()


def run(arm, checkout, over, case, prompt, want, rep, model):
    ws = Path(tempfile.mkdtemp(prefix="act-"))
    (ws / "fatos.md").write_text(FACTS, encoding="utf-8")
    (ws / "index.html").write_text("<button style='color:#333'>Entrar</button>", encoding="utf-8")
    for d in (checkout / "skills").iterdir():
        if d.is_dir():
            shutil.copytree(d, ws / ".claude/skills" / d.name, ignore=shutil.ignore_patterns("__pycache__"))
    for name, text in over.items():
        f = ws / ".claude/skills" / name / "SKILL.md"
        f.write_text(re.sub(r'(?m)^description:.*$', lambda _: "description: " + json.dumps(text, ensure_ascii=False), f.read_text(encoding="utf-8"), count=1), encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
    p = subprocess.Popen([shutil.which("claude"), "-p", prompt, "--model", model, "--output-format", "stream-json", "--verbose", "--max-turns", "14", "--no-session-persistence",
                          "--permission-mode", "acceptEdits", "--setting-sources", "project,local", "--settings", '{"claudeMdExcludes": ["**/.claude/CLAUDE.md"]}', "--strict-mcp-config", "--allowedTools", "Skill", "Read", "Glob", "Grep", "Write", "Bash(ls:*)", "Bash(cat:*)"],
                         cwd=ws, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace")
    opened, steps = None, 0
    for line in p.stdout:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        m = d.get("message")
        for c in (m.get("content") or []) if isinstance(m, dict) and d.get("type") == "assistant" else []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                steps += 1
                if c["name"] == "Skill":
                    opened = c["input"].get("skill", "?")
                elif c["name"] in ("Read", "Bash") and (hit := re.search(r"skills[\\/]+([\w-]+)[\\/]+SKILL\.md", json.dumps(c["input"]))):
                    opened = hit.group(1)
                if opened or c["name"] in ("Write", "Edit"):
                    p.kill()
                    break
    p.wait()
    shutil.rmtree(ws, ignore_errors=True)
    good = opened in want if want else opened not in CREATIVE
    with LOCK:
        print(f"{arm:<10}{case:<11}r{rep} {'OK ' if good else '-- '}{opened} ({steps} steps)", flush=True)
    return {"arm": arm, "case": case, "rep": rep, "opened": opened, "hit": good, "steps": steps}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", action="append", required=True)
    ap.add_argument("--descriptions", action="append", default=[])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--repeat", type=int, default=4)
    ap.add_argument("--only", action="append")
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--model", default="claude-opus-5-5")
    a = ap.parse_args()
    over = {k: json.loads(Path(v).read_text(encoding="utf-8")) for k, v in (x.split("=", 1) for x in a.descriptions)}
    jobs = [(n, Path(c).resolve(), over.get(n, {}), *case, r, a.model) for n, c in (x.split("=", 1) for x in a.arm) for case in CASES if not a.only or case[0] in a.only for r in range(1, a.repeat + 1)]
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        res = list(ex.map(lambda j: run(*j), jobs))
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "activation-rate.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for arm in dict.fromkeys(r["arm"] for r in res):
        print(arm, {c[0]: f"{sum(r['hit'] for r in res if r['arm'] == arm and r['case'] == c[0])}/{a.repeat}" for c in CASES if not a.only or c[0] in a.only})
    return 0


if __name__ == "__main__":
    sys.exit(main())
