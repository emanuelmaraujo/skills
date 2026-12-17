#!/usr/bin/env python3
"""Turn agent eval runs into the committed evidence summaries.

  python evals/summarize.py --runs <dir with activation/ and execution/>

Reads <runs>/activation/<label>.json and <runs>/execution/<label>.json written
by run_agents.py. When the raw logs sit next to them, process signals are
re-derived with the current parser so every label is scored the same way.
Writes docs/evidence/{activation,execution}.json without local paths or log
names, and the README block between the evidence markers.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import run_agents as ra

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs" / "evidence"
RUNNERS = {"claude": "Claude Code", "codex": "Codex", "agy": "Antigravity"}
LABELS = {"none": "Sem a biblioteca", "current": "Atual (main)", "improved": "Aprimorada"}
START, END = "<!-- evidence:start -->", "<!-- evidence:end -->"
SIGNALS = {"ran_tests": "rodou os testes", "rendered_in_browser": "verificou em navegador real"}
RERUNS: dict = {}  # label -> results of confirmation reruns (runs/rerun/<label>-rerun.json)


def load(folder: Path) -> dict:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))}


def rescore(runs: dict, folder: Path, suite: dict) -> None:
    tasks = {t["id"]: t for t in suite["tasks"]}
    names = set(ra.skills.library_skills())
    for rec in runs.values():
        for r in rec["results"]:
            log = folder / r["log"]
            if not log.exists():
                continue
            acts = ra.actions(log.read_text(encoding="utf-8", errors="replace"))
            found = []
            for m in list(ra.SKILL_TOOL.finditer(acts)) + list(ra.SKILL_READ.finditer(acts)):
                n = m.group(1).split(":")[-1]
                if n in names and n not in found:
                    found.append(n)
            r["activated"] = found
            r["references_read"] = sorted({f"{a}/{b}" for a, b in ra.REF_READ.findall(acts) if a in names})
            r["evidence"] = {k: bool(re.search(rx, acts, re.I)) for k, rx in tasks[r["id"]].get("evidence", {}).items()}


def clean(rec: dict) -> dict:
    out = {k: v for k, v in rec.items() if k not in ("installed_from",)}
    out["results"] = [{k: v for k, v in r.items() if k != "log"} for r in rec["results"]]
    return out


def activation_rows(act: dict) -> list[str]:
    labels = [l for l in ("current", "improved") if l in act]
    rows = ["| Agente | " + " | ".join(LABELS[l] for l in labels) + " |", "| --- |" + " ---: |" * len(labels)]
    for rk, name in RUNNERS.items():
        cells = []
        for l in labels:
            rs = [r for r in act[l]["results"] if r["runner"] == rk and r["status"] != "blocked-api"]
            if not rs:
                cells.append("não executado")
                continue
            wrong = sum(bool(r["wrong"]) for r in rs)
            cells.append(f"{sum(r['correct'] for r in rs)}/{len(rs)} corretas · {wrong} "
                         + ("ativação indevida" if wrong == 1 else "ativações indevidas"))
        rows.append(f"| {name} | " + " | ".join(cells) + " |")
    return rows


def execution_rows(exe: dict) -> list[str]:
    labels = [l for l in ("none", "current", "improved") if l in exe]
    rows = ["| Tarefa | Agente | " + " | ".join(LABELS[l] for l in labels) + " |",
            "| --- | --- |" + " --- |" * len(labels)]
    tasks = sorted({r["id"] for rec in exe.values() for r in rec["results"]})
    for tid in tasks:
        for rk, name in RUNNERS.items():
            cells = []
            for l in labels:
                r = next((x for x in exe[l]["results"] if x["runner"] == rk and x["id"] == tid), None)
                if r is None:
                    cells.append("não executado")
                    continue
                c = r["check"]
                signals = [SIGNALS.get(k, k) for k, v in r["evidence"].items() if v]
                skills = ", ".join(f"`{s}`" for s in r["activated"]) or "nenhuma skill"
                status = "" if r["status"] == "observed" else f" ({r['status']})"
                again = next((x for x in RERUNS.get(l, []) if x["runner"] == rk and x["id"] == tid
                              and x["status"] != "blocked-api"), None)
                cells.append(f"**{c.get('passed')}/{c.get('total')}**{status} · {skills}"
                             + (f" · {', '.join(signals)}" if signals else "") + f" · {round(r['seconds'])} s"
                             + (f" · repetição: **{again['check']['passed']}/{again['check']['total']}**"
                                f" em {round(again['seconds'])} s" if again else ""))
            rows.append(f"| `{tid}` | {name} | " + " | ".join(cells) + " |")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=Path, required=True)
    a = ap.parse_args()
    act = load(a.runs / "activation")
    exe = load(a.runs / "execution")
    reruns = load(a.runs / "rerun") if (a.runs / "rerun").exists() else {}
    rescore(reruns, a.runs / "rerun", json.loads((ROOT / "evals/execution.json").read_text(encoding="utf-8")))
    for label, rec in reruns.items():
        RERUNS[label.removesuffix("-rerun")] = rec["results"]
    rescore(exe, a.runs / "execution", json.loads((ROOT / "evals/execution.json").read_text(encoding="utf-8")))
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    if RERUNS:
        exe = {**exe, **reruns}
    for name, data in (("activation", act), ("execution", exe)):
        (EVIDENCE / f"{name}.json").write_text(
            json.dumps({k: clean(v) for k, v in data.items()}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    block = [START, "", "**Seleção (nível 4)**: 16 pedidos que nunca citam a skill e 2 que não deveriam ativar nenhuma.", ""]
    block += activation_rows(act)
    block += ["", "**Execução (níveis 5–7)**: cópia gravável de um projeto e checagem oculta do comportamento entregue. "
              "Cada célula traz critérios aprovados, skills carregadas, sinais de processo e tempo.", ""]
    block += execution_rows(exe)
    block += ["", END]
    detail = ["<!-- results:start -->"] + block[1:-1]
    if {"current", "improved"} <= set(act):
        cur = {(r["runner"], r["id"]): r for r in act["current"]["results"]}
        changes = []
        for r in act["improved"]["results"]:
            c = cur.get((r["runner"], r["id"]))
            if c and "blocked-api" not in (c["status"], r["status"]) and (c["correct"], c["activated"]) != (r["correct"], r["activated"]):
                changes.append(f"- `{r['id']}` · {RUNNERS[r['runner']]}: {', '.join(c['activated']) or 'nenhuma'}"
                               f" ({'certa' if c['correct'] else 'falha'}) → {', '.join(r['activated']) or 'nenhuma'}"
                               f" ({'certa' if r['correct'] else 'falha'})")
        detail += ["", "**Casos de seleção que mudaram entre as revisões**", ""] + (changes or ["- nenhum"])
    detail += ["", "**Custo por execução** (tokens informados por cada fornecedor; compare só dentro do mesmo agente)", "",
               "| Tarefa | Agente | " + " | ".join(LABELS[l] for l in ("none", "current", "improved") if l in exe) + " |",
               "| --- | --- |" + " ---: |" * len([l for l in ("none", "current", "improved") if l in exe])]
    for tid in sorted({r["id"] for rec in exe.values() for r in rec["results"]}):
        for rk, name in RUNNERS.items():
            cells = []
            for l in [l for l in ("none", "current", "improved") if l in exe]:
                r = next((x for x in exe[l]["results"] if x["runner"] == rk and x["id"] == tid), None)
                cells.append("—" if r is None else f"{r['tokens']:,}".replace(",", ".")
                             + (f" (US$ {r['cost_usd']:.2f})" if r.get("cost_usd") else ""))
            detail.append(f"| `{tid}` | {name} | " + " | ".join(cells) + " |")
    detail += ["", "<!-- results:end -->"]
    ev = EVIDENCE / "README.md"
    ev.write_text(re.sub(r"<!-- results:start -->.*?<!-- results:end -->", lambda _: "\n".join(detail),
                         ev.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8", newline="\n")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: "\n".join(block), text, flags=re.S)
    readme.write_text(text, encoding="utf-8", newline="\n")
    print("\n".join(block))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
