#!/usr/bin/env python3
"""Build the README diagrams in light and dark variants from one layout.

  python scripts/build_readme_assets.py

Writes docs/assets/readme/{lifecycle,architecture}-{light,dark}.svg. The README
switches between them with <picture> and prefers-color-scheme. Text uses system
fonts so GitHub renders it without external requests.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "readme"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": {"card": "#f6f8fa", "edge": "#d0d7de", "node": "#ffffff", "ink": "#1f2328", "muted": "#59636e",
              "line": "#818b98", "accent": "#1a7f37", "tint": "#dafbe1"},
    "dark": {"card": "#161b22", "edge": "#30363d", "node": "#0d1117", "ink": "#e6edf3", "muted": "#9198a1",
             "line": "#6e7681", "accent": "#3fb950", "tint": "#12261e"},
}


def text(x, y, s, t, size=13, weight=400, color="ink", mono=False, anchor="start", spacing=None):
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" '
            f'font-weight="{weight}" fill="{t[color]}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def box(x, y, w, h, t, focal=False, dashed=False):
    stroke, width = (t["accent"], 2) if focal else (t["edge"], 1)
    fill = t["tint"] if focal else t["node"]
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{dash}/>'


def path(d, t, accent=False, dashed=False):
    color = t["accent"] if accent else t["line"]
    marker = "head-accent" if accent else "head"
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{1.75 if accent else 1.25}" '
            f'stroke-linejoin="round"{dash} marker-end="url(#{marker})"/>')


def svg(w, h, title, desc, t, edges, nodes):
    defs = "".join(
        f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{c}"/></marker>'
        for mid, c in (("head", t["line"]), ("head-accent", t["accent"])))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<defs>{defs}</defs>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["card"]}" stroke="{t["edge"]}"/>'
            f'<g class="edges">{"".join(edges)}</g><g class="nodes">{"".join(nodes)}</g></svg>\n')


def lifecycle(t):
    W, H, NW, NH = 880, 344, 150, 84
    cols = [170, 354, 538, 722]
    r1, r2 = 108, 236
    stages = [
        (cols[0], r1, "01", "Criação", "validate_skills"),
        (cols[1], r1, "02", "Instalação", "skills.py install"),
        (cols[2], r1, "03", "Descoberta", "doctor --probe"),
        (cols[0], r2, "04", "Ativação", "activation.json"),
        (cols[1], r2, "05", "Execução", "refs · ferramentas"),
        (cols[2], r2, "06", "Validação", "checagem oculta"),
        (cols[3], r2, "07", "Evolução", "lint · descrições"),
    ]
    edges, nodes = [], []
    mid1, mid2 = r1 + NH / 2, r2 + NH / 2
    for a, b in ((0, 1), (1, 2), (3, 4), (4, 5), (5, 6)):
        xa, ya = stages[a][0] + NW, (mid1 if stages[a][1] == r1 else mid2)
        edges.append(path(f"M{xa} {ya} H{stages[b][0] - 2}", t))
    cx = lambda i: stages[i][0] + NW / 2  # noqa: E731
    gutter = r1 + NH + 20
    edges.append(path(f"M{cx(2)} {r1 + NH} V{gutter - 8} Q{cx(2)} {gutter} {cx(2) - 8} {gutter} "
                      f"H{cx(3) + 8} Q{cx(3)} {gutter} {cx(3)} {gutter + 8} V{r2 - 2}", t))
    top = 84
    edges.append(path(f"M{cx(6)} {r2} V{top + 8} Q{cx(6)} {top} {cx(6) - 8} {top} "
                      f"H{cx(0) + 8} Q{cx(0)} {top} {cx(0)} {top + 8} V{r1 - 2}", t, accent=True))
    label = "a evidência ajusta a próxima versão"
    lx = (cx(0) + cx(6)) / 2
    edges.append(f'<rect x="{lx - 128}" y="{top - 10}" width="256" height="20" fill="{t["card"]}"/>')
    edges.append(text(lx, top + 4, label, t, size=12, color="accent", anchor="middle", weight=600))
    for i, (x, y, num, name, tool) in enumerate(stages):
        nodes.append(box(x, y, NW, NH, t, focal=(i == 5)))
        nodes.append(text(x + 14, y + 22, num, t, size=11, color="muted", mono=True))
        nodes.append(text(x + 14, y + 45, name, t, size=15, weight=600))
        nodes.append(text(x + 14, y + 67, tool, t, size=11, color="muted", mono=True))
    for y, head, l1, l2 in ((r1, "DISPONÍVEL", "determinístico,", "segundos, no CI"),
                            (r2, "MEDIDO", "agentes reais,", "sob demanda")):
        nodes.append(text(24, y + 26, head, t, size=11, weight=700, spacing="0.08em"))
        nodes.append(text(24, y + 46, l1, t, size=12, color="muted"))
        nodes.append(text(24, y + 63, l2, t, size=12, color="muted"))
    nodes.append(text(24, 36, "Uma skill só conta quando o resultado é verificado", t, size=18, weight=700))
    nodes.append(text(24, 58, "Cada etapa tem um portão próprio: uma falha aponta a etapa que a causou.", t,
                      size=13, color="muted"))
    return svg(W, H, "Ciclo de vida de uma skill",
               "Sete etapas. Disponível: criação (validate_skills), instalação (skills.py install), descoberta "
               "(doctor --probe). Medido com agentes reais: ativação (activation.json), execução (referências e "
               "ferramentas), validação (checagem oculta, em destaque) e evolução (lint e descrições), que volta "
               "para a criação.", t, edges, nodes)


def architecture(t):
    W, H = 880, 420
    edges, nodes = [], []
    A, B, C, D = (24, 186), (258, 148), (446, 232), (718, 138)
    src = (A[0], 104, A[1], 100)
    lib = (A[0], 228, A[1], 60)
    cli = (B[0], 146, B[1], 116)
    links = [(C[0], 98, C[1], 52, "~/.claude/skills", "um link por skill"),
             (C[0], 178, C[1], 52, "~/.agents/skills", "um link por skill"),
             (C[0], 258, C[1], 52, "~/.gemini/config/skills.json", "uma entrada de manifesto")]
    agents = [(D[0], 104, "Claude Code"), (D[0], 158, "Codex"), (D[0], 210, "Gemini CLI"), (D[0], 264, "Antigravity")]
    AH = 40
    # source -> cli (fanned on cli's left edge)
    pa, pb = cli[1] + cli[3] / 3, cli[1] + 2 * cli[3] / 3
    gx = (A[0] + A[1] + B[0]) / 2
    edges.append(path(f"M{A[0] + A[1]} {src[1] + 56} H{gx - 8} Q{gx} {src[1] + 56} {gx} {src[1] + 64} "
                      f"V{pa - 8} Q{gx} {pa} {gx + 8} {pa} H{cli[0] - 2}", t, accent=True))
    edges.append(path(f"M{A[0] + A[1]} {lib[1] + 30} H{gx - 8} Q{gx} {lib[1] + 30} {gx} {lib[1] + 22} "
                      f"V{pb + 8} Q{gx} {pb} {gx + 8} {pb} H{cli[0] - 2}", t))
    # cli -> link folders
    ex = cli[0] + cli[2] + 20
    for k, (x, y, w, h, *_rest) in enumerate(links):
        py, ty = cli[1] + cli[3] * (k + 1) / 4, y + h / 2
        if abs(py - ty) < 1:
            edges.append(path(f"M{cli[0] + cli[2]} {py} H{x - 2}", t, accent=True))
            continue
        s = 1 if ty > py else -1
        edges.append(path(f"M{cli[0] + cli[2]} {py} H{ex - 8} Q{ex} {py} {ex} {py + 8 * s} V{ty - 8 * s} "
                          f"Q{ex} {ty} {ex + 8} {ty} H{x - 2}", t, accent=True))
    # link folders -> agents
    fx = C[0] + C[1] + 20
    pairs = [(0, 0, 0.5), (1, 1, 1 / 3), (1, 2, 2 / 3), (2, 3, 0.5)]
    for li, ai, frac in pairs:
        x, y, w, h = links[li][:4]
        sy, ty = y + h * frac, agents[ai][1] + AH / 2
        if abs(sy - ty) < 1:
            edges.append(path(f"M{x + w} {sy} H{D[0] - 2}", t))
            continue
        s = 1 if ty > sy else -1
        r = min(8, abs(ty - sy) / 2)
        edges.append(path(f"M{x + w} {sy} H{fx - r} Q{fx} {sy} {fx} {sy + r * s} V{ty - r * s} "
                          f"Q{fx} {ty} {fx + r} {ty} H{D[0] - 2}", t))
    # agents -> verification
    vy = 344
    vx = D[0] + D[1] / 2
    edges.append(path(f"M{vx} {agents[-1][1] + AH} V{vy - 2}", t, dashed=True))
    edges.append(f'<rect x="{vx + 8}" y="{(agents[-1][1] + AH + vy) / 2 - 9}" width="58" height="18" fill="{t["card"]}"/>')
    edges.append(text(vx + 12, (agents[-1][1] + AH + vy) / 2 + 4, "observa", t, size=11, color="muted"))

    nodes.append(box(*src, t, focal=True))
    nodes.append(text(src[0] + 14, src[1] + 26, "skills/", t, size=15, weight=600, mono=True))
    nodes.append(text(src[0] + 14, src[1] + 48, "fonte única", t, size=12, color="accent", weight=600))
    nodes.append(text(src[0] + 14, src[1] + 68, "SKILL.md + references/", t, size=11, color="muted", mono=True))
    nodes.append(text(src[0] + 14, src[1] + 86, "por pacote", t, size=12, color="muted"))
    nodes.append(box(*lib, t))
    nodes.append(text(lib[0] + 14, lib[1] + 25, "library.json", t, size=13, weight=600, mono=True))
    nodes.append(text(lib[0] + 14, lib[1] + 45, "grupos e perfis", t, size=12, color="muted"))
    nodes.append(box(*cli, t))
    nodes.append(text(cli[0] + 14, cli[1] + 26, "skills.py", t, size=15, weight=600, mono=True))
    for i, cmd in enumerate(("install", "doctor", "route", "catalog")):
        nodes.append(text(cli[0] + 14, cli[1] + 50 + i * 17, cmd, t, size=11, color="muted", mono=True))
    for x, y, w, h, name, sub in links:
        nodes.append(box(x, y, w, h, t))
        nodes.append(text(x + 14, y + 22, name, t, size=12, weight=600, mono=True))
        nodes.append(text(x + 14, y + 40, sub, t, size=12, color="muted"))
    for x, y, name in agents:
        nodes.append(box(x, y, D[1], AH, t))
        nodes.append(text(x + 14, y + 25, name, t, size=13, weight=600))
    nodes.append(box(B[0], vy, W - 24 - B[0], 52, t, dashed=True))
    nodes.append(text(B[0] + 14, vy + 22, "doctor --probe", t, size=12, weight=600, mono=True))
    nodes.append(text(B[0] + 14, vy + 40, "o que cada agente lista de fato", t, size=12, color="muted"))
    nodes.append(text(B[0] + 300, vy + 22, "evals/run_agents.py", t, size=12, weight=600, mono=True))
    nodes.append(text(B[0] + 300, vy + 40, "ativação e execução → docs/evidence", t, size=12, color="muted"))
    nodes.append(text(24, 36, "Uma fonte, vinculada em cada agente, nunca copiada", t, size=18, weight=700))
    nodes.append(text(24, 58, "O instalador só mexe no que é dele. O doctor e os evals mostram o que cada agente vê e usa.",
                      t, size=13, color="muted"))
    return svg(W, H, "Arquitetura de instalação e verificação",
               "skills/ (fonte única, em destaque) e library.json alimentam scripts/skills.py, que cria um link por "
               "skill em ~/.claude/skills (Claude Code) e ~/.agents/skills (Codex e Gemini CLI) e uma entrada de "
               "manifesto em ~/.gemini/config/skills.json (Antigravity). doctor --probe e evals/run_agents.py "
               "observam os agentes e gravam resumos em docs/evidence.", t, edges, nodes)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, build in (("lifecycle", lifecycle), ("architecture", architecture)):
        for theme, t in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(build(t), encoding="utf-8")
    print(f"wrote 4 diagrams to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
