#!/usr/bin/env python3
"""Compare baseline vs candidate agent runs across Process, Quality, and Efficiency.

  python evals/efficiency.py compare --baseline BASE.json --candidate CAND.json [--blind UNBLIND.json] [--json]
  python evals/efficiency.py inspect-log RUN.jsonl [--json]

Strictly separates three axes so higher token spend or process compliance is never
mistaken for superior delivered quality:
  1. Process Compliance (skills loaded, references read, delegations, workflow gate)
  2. Output Quality (hidden check pass fraction, defects, blind quality score if provided)
  3. Operational Efficiency (wall time, tokens, rework edits, tool calls, incremental cost)

Explicitly guards sample size: groups by (runner, task_id, condition), excludes
skipped-budget / blocked-api / unscored runs from quality n, and tags n<2 cells as
observations (never MEASURED_GAIN). Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path


def _norm_edit_path(raw: str) -> str:
    s = raw.replace("\\", "/")
    if s.startswith("./"):
        s = s[2:]
    return os.path.normcase(os.path.normpath(s))


def parse_log_efficiency(log_path: Path) -> dict:
    """Extract tool call count and normalized file rework edits from a Claude/Codex/Agy JSONL log."""
    if not log_path.is_file():
        return {"log_present": False, "tool_calls": None, "unique_files_edited": None, "rework_edits": None}
    tool_calls = 0
    edited_files: Counter = Counter()

    def walk(node) -> None:
        nonlocal tool_calls
        if isinstance(node, dict):
            if node.get("type") == "tool_use":
                tool_calls += 1
                name = str(node.get("name") or "")
                inp = node.get("input") or {}
                if isinstance(inp, dict) and name in (
                    "Edit", "Write", "write_to_file", "replace_file_content", "multi_replace_file_content"
                ):
                    target = inp.get("file_path") or inp.get("path") or inp.get("TargetFile") or inp.get("Path")
                    if target:
                        edited_files[_norm_edit_path(str(target))] += 1
                return
            if node.get("type") == "item.completed":
                item = node.get("item") or {}
                if isinstance(item, dict):
                    itype = item.get("type")
                    if itype in ("command_execution", "file_change", "mcp_tool_call", "collab_tool_call"):
                        tool_calls += 1
                    if itype == "file_change":
                        for ch in item.get("changes") or []:
                            if isinstance(ch, dict) and ch.get("path"):
                                edited_files[_norm_edit_path(str(ch["path"]))] += 1
                return
            if isinstance(node.get("tool_name"), str):
                tool_calls += 1
                return
            for k, v in node.items():
                if k not in ("command", "parameters", "changes", "aggregated_output", "output", "content", "result", "response", "message"):
                    walk(v)
            if node.get("type") == "assistant":
                msg = node.get("message")
                if isinstance(msg, dict):
                    walk(msg.get("content"))
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            walk(json.loads(line))
        except ValueError:
            continue

    rework_edits = sum(max(0, c - 1) for c in edited_files.values())
    return {
        "log_present": True,
        "tool_calls": tool_calls,
        "unique_files_edited": len(edited_files),
        "rework_edits": rework_edits,
    }


def _mean(vals: list[float]) -> float | None:
    return round(sum(vals) / len(vals), 3) if vals else None


def aggregate_cell(runs: list[dict], base_dir: Path | None = None) -> dict:
    # Exclude provider cuts and budget-skipped runs so they never inflate n or zero-bias means
    excluded_statuses = {"blocked-api", "skipped-budget"}
    valid = [r for r in runs if r.get("status") not in excluded_statuses]
    excluded = len(runs) - len(valid)
    if not valid:
        return {"n": 0, "n_scored": 0, "excluded": excluded, "sample_note": "no valid runs"}

    qual_fracs: list[float] = []
    proc_passes: list[float] = []
    refs_counts: list[float] = []
    skills_counts: list[float] = []
    deleg_counts: list[float] = []
    seconds: list[float] = []
    tokens: list[float] = []
    costs: list[float] = []
    reworks: list[float] = []
    tool_calls: list[float] = []

    for r in valid:
        chk = r.get("check") or {}
        if "output_quality" in chk and isinstance(chk["output_quality"], dict):
            oq = chk["output_quality"]
            if oq.get("total"):
                qual_fracs.append((oq.get("passed") or 0) / oq["total"])
            pc = chk.get("process_compliance") or {}
            proc_passes.append(1.0 if pc.get("passed") else 0.0)
        elif chk.get("total"):
            qual_fracs.append((chk.get("passed") or 0) / chk["total"])
        refs_counts.append(len(r.get("references_read") or []))
        skills_counts.append(len(r.get("activated") or []))
        deleg_counts.append(len(r.get("delegated") or []))
        if r.get("seconds") is not None:
            seconds.append(float(r["seconds"]))
        if r.get("tokens") is not None:
            tokens.append(float(r["tokens"]))
        if r.get("cost_usd") is not None:
            costs.append(float(r["cost_usd"]))
        if base_dir and r.get("log"):
            le = parse_log_efficiency(base_dir / r["log"])
            if le["log_present"]:
                reworks.append(float(le["rework_edits"]))
                tool_calls.append(float(le["tool_calls"]))

    n_scored = len(qual_fracs)
    return {
        "n": len(valid),
        "n_scored": n_scored,
        "excluded": excluded,
        "sample_note": "n<2 observation (not a statistical rate)" if n_scored < 2 else f"n_scored={n_scored} runs",
        "process": {
            "compliance_pass_rate": _mean(proc_passes),
            "mean_skills_loaded": _mean(skills_counts),
            "mean_references_read": _mean(refs_counts),
            "mean_delegations": _mean(deleg_counts),
        },
        "quality": {
            "mean_quality_fraction": _mean(qual_fracs),
            "min_quality_fraction": round(min(qual_fracs), 3) if qual_fracs else None,
            "max_quality_fraction": round(max(qual_fracs), 3) if qual_fracs else None,
        },
        "efficiency": {
            "mean_seconds": _mean(seconds),
            "mean_tokens": round(sum(tokens) / len(tokens)) if tokens else None,
            "mean_cost_usd": round(sum(costs) / len(costs), 4) if costs else None,
            "mean_tool_calls": _mean(tool_calls),
            "mean_rework_edits": _mean(reworks),
        },
    }


def compare_runs(baseline_path: Path, candidate_path: Path, blind_path: Path | None = None,
                 condition: str | None = None) -> dict:
    base_data = json.loads(baseline_path.read_text(encoding="utf-8"))
    cand_data = json.loads(candidate_path.read_text(encoding="utf-8"))
    blind_data = json.loads(blind_path.read_text(encoding="utf-8")) if blind_path and blind_path.is_file() else None

    def group(data: dict) -> dict[tuple[str, str, str], list[dict]]:
        g: dict[tuple[str, str, str], list[dict]] = {}
        for r in data.get("results") or []:
            cond = r.get("condition", "base")
            if condition and cond != condition:
                continue
            g.setdefault((r["runner"], r["id"], cond), []).append(r)
        return g

    gb, gc = group(base_data), group(cand_data)
    keys = sorted(set(gb) | set(gc))
    rows = []
    for runner, tid, cond in keys:
        b = aggregate_cell(gb.get((runner, tid, cond), []), baseline_path.parent)
        c = aggregate_cell(gc.get((runner, tid, cond), []), candidate_path.parent)
        bq = (b.get("quality") or {}).get("mean_quality_fraction")
        cq = (c.get("quality") or {}).get("mean_quality_fraction")
        bt = (b.get("efficiency") or {}).get("mean_seconds")
        ct = (c.get("efficiency") or {}).get("mean_seconds")
        bc = (b.get("efficiency") or {}).get("mean_cost_usd")
        cc = (c.get("efficiency") or {}).get("mean_cost_usd")
        btok = (b.get("efficiency") or {}).get("mean_tokens")
        ctok = (c.get("efficiency") or {}).get("mean_tokens")

        dq = round(cq - bq, 3) if (bq is not None and cq is not None) else None
        dc = round(cc - bc, 4) if (bc is not None and cc is not None) else None
        dt = round(ct - bt, 1) if (bt is not None and ct is not None) else None
        dtok = (ctok - btok) if (btok is not None and ctok is not None) else None
        cost_per_q = round(dc / dq, 4) if (dc is not None and dq is not None and dq > 0) else None

        # Gate verdict strictly on SCORED runs per cell (never count skipped-budget or pooled conditions!)
        min_scored = min(b.get("n_scored", 0), c.get("n_scored", 0))
        if min_scored == 0:
            verdict = "INCOMPLETE"
        elif dq is None:
            verdict = "UNSCORED"
        elif min_scored < 2:
            verdict = "OBSERVATION_GAIN" if dq > 0 else ("OBSERVATION_REGRESSION" if dq < 0 else "OBSERVATION_TIE")
        else:
            verdict = "MEASURED_GAIN" if dq > 0 else ("MEASURED_REGRESSION" if dq < 0 else "MEASURED_TIE")

        rows.append({
            "runner": runner,
            "task_id": tid,
            "condition": cond,
            "baseline": b,
            "candidate": c,
            "deltas": {
                "quality_delta": dq,
                "seconds_delta": dt,
                "tokens_delta": dtok,
                "incremental_cost_usd": dc,
                "incremental_cost_per_quality_unit": cost_per_q,
                "references_delta": (
                    round((c["process"]["mean_references_read"] or 0) - (b["process"]["mean_references_read"] or 0), 2)
                    if b.get("n") and c.get("n") else None
                ),
            },
            "verdict": verdict,
        })

    out: dict = {
        "schema_version": 1,
        "baseline_label": base_data.get("label"),
        "candidate_label": cand_data.get("label"),
        "comparisons": rows,
    }
    if blind_data is not None:
        out["blind_summary"] = {
            "product_type": blind_data.get("product_type"),
            "trials": blind_data.get("trials"),
            "inference_guard": blind_data.get("inference_guard"),
            "results": blind_data.get("results"),
        }
    return out


def print_table(rep: dict) -> None:
    print(f"Comparison: {rep['baseline_label']} -> {rep['candidate_label']}\n")
    print("| Runner | Task | Cond | n_scored (B/C) | Quality Δ | Refs Δ | Time Δ | Tokens Δ | Cost Δ | Verdict |")
    print("| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |")
    for row in rep["comparisons"]:
        d = row["deltas"]
        bn, cn = row["baseline"].get("n_scored", 0), row["candidate"].get("n_scored", 0)
        q = f"{d['quality_delta']:+.3f}" if d["quality_delta"] is not None else "n/a"
        rf = f"{d['references_delta']:+.2f}" if d["references_delta"] is not None else "n/a"
        tm = f"{d['seconds_delta']:+.1f}s" if d["seconds_delta"] is not None else "n/a"
        tk = f"{d['tokens_delta']:+,}" if d["tokens_delta"] is not None else "n/a"
        cs = f"${d['incremental_cost_usd']:+.3f}" if d["incremental_cost_usd"] is not None else "n/a"
        print(f"| {row['runner']} | `{row['task_id']}` | {row['condition']} | {bn}/{cn} | {q} | {rf} | {tm} | {tk} | {cs} | {row['verdict']} |")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cp = sub.add_parser("compare", help="compare baseline and candidate run_agents JSON records")
    cp.add_argument("--baseline", type=Path, required=True)
    cp.add_argument("--candidate", type=Path, required=True)
    cp.add_argument("--blind", type=Path, help="optional unblinded quality_rubric JSON")
    cp.add_argument("--condition", help="optional condition filter (default: group by condition)")
    cp.add_argument("--json", action="store_true")

    il = sub.add_parser("inspect-log", help="extract tool calls and file rework edits from a JSONL event log")
    il.add_argument("log", type=Path)
    il.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)
    if a.cmd == "compare":
        rep = compare_runs(a.baseline, a.candidate, a.blind, condition=a.condition)
        if a.json:
            print(json.dumps(rep, indent=2, ensure_ascii=False))
        else:
            print_table(rep)
        return 0
    if a.cmd == "inspect-log":
        rep = parse_log_efficiency(a.log)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
