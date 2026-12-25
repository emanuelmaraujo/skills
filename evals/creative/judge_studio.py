#!/usr/bin/env python3
"""Blind pairwise judging for films, stills, decks and copy made by run_bench.py (protocol: evals/creative/studio/PROTOCOL.md).

  python evals/creative/judge_studio.py --runs <run_bench out> --out <folder> --pair none new [--pair current new]
      [--judge claude] [--judge codex] [--brief coral] [--controls]

Both orders are asked; a preference counts only when it survives the swap. The judge sees neutral names, the brief, the facts and what
was delivered: a film as timed frames, two strips of consecutive frames, a spectrogram and measurements, because no judge here can
play it. --controls shows a piece against itself, which measures the bias of position. Images go to the provider of each judge.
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

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import judge as base  # noqa: E402  (the same transport to each provider)

ROOT = HERE.parents[1]
WEIGHT = {"concept": 20, "execution": 20, "message": 15, "impact": 15, "finish": 15, "coherence": 10, "technical": 5}
PROMPT = """Você é jurado de um prêmio de criação. Duas propostas, 1 e 2, respondem ao mesmo pedido. Você não sabe quem as fez e não há resposta esperada.

PEDIDO
{brief}

FATOS APROVADOS
{facts}

{material}

Abra todos os arquivos indicados antes de escrever. Olhe primeiro como o público olharia, depois de perto. Procure erro de fato, texto ilegível, defeito de desenho, objeto impossível, movimento parado, som ausente. Não premie intenção nem quantidade; só o que se vê ou se lê. Num filme, os quadros estão em ordem de tempo e as medições dizem o que se pode saber do som.

Escala de cada critério, de 0 a 100: 30 amador; 50 correto e esquecível; 70 profissional; 85 entraria num portfólio; 95 lembrado no ano seguinte. A maior parte do trabalho competente fica entre 50 e 70.

Responda apenas com um JSON:
{{"first_look": {{"1": "...", "2": "..."}},
"scores": {{"1": {{{keys}}}, "2": {{{keys}}}}},
"severe": {{"1": ["erro que impediria publicar"], "2": []}},
"generic": {{"1": "o que serviria a qualquer outro anunciante", "2": "..."}},
"winner": "1" ou "2" ou "tie", "margin": "small" ou "clear", "why": "até 60 palavras, citando o que se vê ou se lê"}}
Critérios: concept = ideia; execution = domínio da linguagem escolhida; message = clareza e escrita; impact = efeito no público do pedido; finish = acabamento; coherence = unidade entre as partes; technical = formato e entrega."""


def ff(*args) -> str:
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout + p.stderr


def film(path: Path, dest: Path) -> tuple[list[str], str]:
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout)
    secs = float(info["format"]["duration"])
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    tall = v["height"] > v["width"]
    w, cols = (300, 6) if tall else (560, 3)

    def frames(times, name, width, columns):
        ims = []
        for i, t in enumerate(times):
            f = dest / f"_{i}.png"
            ff("ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", 1, "-vf", f"scale={width}:-2", f)
            if f.exists():
                ims.append(Image.open(f).convert("RGB").copy())
                f.unlink()
        h = ims[0].height
        sheet = Image.new("RGB", (columns * (width + 8) + 8, -(-len(ims) // columns) * (h + 8) + 8), "#777")
        for k, im in enumerate(ims):
            sheet.paste(im, (8 + k % columns * (width + 8), 8 + k // columns * (h + 8)))
        sheet.save(dest / name)
        return str(dest / name)
    out = [frames([secs * (i + .5) / 12 for i in range(12)], "quadros-em-ordem.png", w, cols)]
    fps = eval_rate(v["avg_frame_rate"])
    for n, at in (("a", .3), ("b", .62)):
        out.append(frames([secs * at + i * 2 / fps for i in range(8)], f"movimento-{n}.png", 220 if tall else 400, 8 if tall else 4))
    ff("ffmpeg", "-y", "-v", "error", "-ss", max(0, secs - .3), "-i", path, "-frames:v", 1, dest / "final-inteiro.png")
    out.append(str(dest / "final-inteiro.png"))
    said = f"{secs:.1f} s, {v['width']}x{v['height']}, {fps:.0f} quadros/s"
    if a:
        ff("ffmpeg", "-y", "-v", "error", "-i", path, "-lavfi", "showspectrumpic=s=1200x360:legend=1:scale=log", dest / "som.png")
        out.append(str(dest / "som.png"))
        text = ff("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")
        tail = text[text.rfind("Summary:"):]
        said += "; som: " + ", ".join(f"{k} {m.group(1)}" for k, rx in (("LUFS integrado", r"I:\s+(-?[\d.]+)"), ("faixa LU", r"LRA:\s+([\d.]+)"), ("pico dBTP", r"Peak:\s+(-?[\d.]+)")) if (m := re.search(rx, tail)))
        quiet = len(re.findall("silence_start", ff("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "silencedetect=n=-55dB:d=0.4", "-f", "null", "-")))
        said += f", {quiet} trechos de silêncio digital"
    else:
        said += "; SEM faixa de som"
    return out, said


def eval_rate(text: str) -> float:
    n, d = text.split("/")
    return int(n) / max(1, int(d))


def stage(brief: dict, folder: Path, dest: Path) -> tuple[list[str], str]:
    dest.mkdir(parents=True)
    got = lambda *ext: [f for f in sorted(folder.glob("entrega/**/*")) if f.suffix.lower() in ext]
    kind = brief["kind"]
    if kind == "film":
        # the delivered film: top of the folder first, then the largest
        found = sorted(got(".mp4", ".mov", ".webm"), key=lambda f: (len(f.relative_to(folder).parts), -f.stat().st_size))
        if not found:
            raise FileNotFoundError("no film delivered")
        return film(found[0], dest)
    if kind == "still":
        size = brief["size"]
        fits = []
        for f in got(".png", ".jpg"):
            with Image.open(f) as im:
                if im.width >= size[0] and abs(im.width / im.height - size[0] / size[1]) < .02:
                    fits.append((len(f.relative_to(folder).parts), -im.width, f))
        if not fits:
            raise FileNotFoundError("no still in the requested shape")
        im = Image.open(sorted(fits)[0][2]).convert("RGB")
        im.resize((size[0], size[1]), Image.LANCZOS).save(dest / "peca.png")
        im.resize((320, round(320 * size[1] / size[0])), Image.LANCZOS).save(dest / "na-rua-ou-no-celular.png")
        return [str(dest / "peca.png"), str(dest / "na-rua-ou-no-celular.png")], f"{im.width}x{im.height}"
    if kind == "carousel":
        size, names = brief["size"], []
        for f in got(".png", ".jpg"):
            with Image.open(f) as im:
                if im.width >= size[0] and abs(im.width / im.height - size[0] / size[1]) < .02:
                    names.append((len(f.relative_to(folder).parts), f))
        if not names:
            raise FileNotFoundError("no screens in the requested shape")
        top = [f for n, f in names if n == min(n for n, _ in names)][:10]
        for i, f in enumerate(top, 1):
            Image.open(f).convert("RGB").resize((720, 900), Image.LANCZOS).save(dest / f"tela-{i:02}.png")
        return [str(dest / f"tela-{i:02}.png") for i in range(1, len(top) + 1)], f"carrossel de {len(top)} telas, na ordem"
    if kind == "deck":
        decks = got(".pptx")
        if not decks:
            raise FileNotFoundError("no .pptx delivered")
        ff(sys.executable, ROOT / "skills/executive-presentation-design/scripts/pptx_preview.py", decks[0], "--out", dest / "p", "--width", 1280)
        rep = json.loads((dest / "p/report.json").read_text(encoding="utf-8"))
        shutil.move(dest / "p/sheet.png", dest / "todos-os-slides.png")
        shots = [str(dest / "todos-os-slides.png")]
        for f in sorted((dest / "p").glob("slide-*.png")):
            shots.append(str(shutil.move(f, dest / f.name)))
        shutil.rmtree(dest / "p")
        n = rep["slides"]
        return shots, f"{len(n)} slides; gráficos nativos: {sum(s['native_charts'] for s in n)}; com notas do apresentador: {sum(s['notes'] for s in n)}. As imagens são uma prévia aproximada do arquivo, igual para as duas propostas."
    text = folder / "entrega/campanha.md"
    return [], "TEXTO ENTREGUE\n" + text.read_text(encoding="utf-8")


def one(brief: dict, sides: list[tuple[str, Path]], judge: str, order: str, label: str, fixtures: Path, out: Path) -> dict:
    shown = sides if order == "ab" else sides[::-1]
    rec = {"brief": brief["id"], "split": brief["split"], "pair": label, "judge": judge, "order": order, "names": [n for n, _ in shown]}
    ws = Path(tempfile.mkdtemp(prefix="judge-"))
    try:
        parts, images = [], []
        for n, (_, folder) in enumerate(shown, 1):
            files, said = stage(brief, folder, ws / str(n))
            images += files
            parts.append(f"PROPOSTA {n}: {said}\n" + ("Arquivos: " + ", ".join(files) if files else ""))
        text = base.ask(judge, PROMPT.format(brief=brief["prompt"], facts=(fixtures / brief["fixture"] / "fatos.md").read_text(encoding="utf-8"),
                                             material="\n\n".join(parts), keys=", ".join(f'"{k}": 0' for k in WEIGHT)), images, ws)
        rec["raw"] = text
        data = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        key = lambda n: shown[n][0] + ("" if shown[0][0] != shown[1][0] else f"#{n + 1}")
        rec["winner"] = {"1": key(0), "2": key(1)}.get(str(data["winner"]), "tie")
        rec["scores"] = {key(n): data["scores"][str(n + 1)] for n in (0, 1)}
        rec["total"] = {key(n): round(sum(WEIGHT[k] * float(data["scores"][str(n + 1)][k]) for k in WEIGHT) / 100, 1) for n in (0, 1)}
        for k in ("severe", "generic", "first_look"):
            rec[k] = {key(n): data[k][str(n + 1)] for n in (0, 1)}
        rec["margin"], rec["why"], rec["status"] = data.get("margin"), data.get("why"), "ok"
    except Exception as exc:  # noqa: BLE001 - an unusable verdict is recorded, never retried
        rec["status"], rec["error"] = "BLOCKED", f"{type(exc).__name__}: {str(exc)[:300]}"
    shutil.rmtree(ws, ignore_errors=True)
    name = f"{brief['id']}-{label}-{re.sub(r'[^a-z0-9]+', '', judge)}-{order}.json"
    (out / name).write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{name:<52} {rec['status']:<8} {rec.get('winner', '-'):<9} {rec.get('total', rec.get('error'))}", flush=True)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--briefs", type=Path, default=HERE / "studio/briefs.json")
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pair", nargs=2, action="append", required=True, metavar=("ARM", "ARM"))
    ap.add_argument("--judge", action="append")
    ap.add_argument("--brief", action="append")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--parallel", type=int, default=2)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for b in json.loads(a.briefs.read_text(encoding="utf-8"))["briefs"]:
        if a.brief and b["id"] not in a.brief:
            continue
        at = lambda arm: (arm, a.runs / f"{b['id']}-{arm}-r{a.rep}")
        for judge in a.judge or ["claude"]:
            for x, y in a.pair:
                jobs += [(b, [at(x), at(y)], judge, o, f"{x}-vs-{y}") for o in ("ab", "ba")]
            if a.controls:
                jobs.append((b, [at(a.pair[0][1])] * 2, judge, "ab", "control-same"))
    with cf.ThreadPoolExecutor(a.parallel) as ex:
        res = list(ex.map(lambda j: one(*j, a.briefs.parent / "fixtures", a.out), jobs))
    return 0 if res and all(r["status"] == "ok" for r in res) else 1


if __name__ == "__main__":
    sys.exit(main())
