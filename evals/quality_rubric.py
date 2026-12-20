#!/usr/bin/env python3
"""Separate Process Compliance from Delivered Output Quality + build blind paired packets.

  python evals/quality_rubric.py blind-pack --run-a DIR_A --run-b DIR_B --out PACK_DIR [--seed 42]
  python evals/quality_rubric.py score --packet PACK_DIR --scores scores.json

Why this exists:
  Experiments proved that following the right skill sequence does NOT automatically guarantee
  superior aesthetic or functional quality. This tool keeps two scorecards strictly apart:
    1. Process Compliance (skills loaded, references consulted, order, workflow state, review gate)
    2. Output Quality (product-type calibrated: functional, visual/craft, usability, a11y, robustness)
    3. Resource Efficiency (seconds, tokens, tool calls, human interventions)
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
from pathlib import Path

# Product-type calibrated quality rubrics (avoiding one-size-fits-all aesthetics)
RUBRICS = {
    "edu-app": {
        "title": "Educational / Learning Web Application",
        "dimensions": [
            ("functional_fidelity", 1.0, "Active retrieval without answer leakage, real filters/empty/error states, state persistence"),
            ("visual_craft_and_specificity", 1.0, "Coherent semantic tokens, zero card-soup, calm focus hierarchy, typographic clarity"),
            ("usability_and_mobile", 1.0, "Zero horizontal overflow at 390px/1440px, >=44px touch targets, fine-pointer-gated shortcuts"),
            ("accessibility", 1.0, "WCAG AA contrast, keyboard navigation, focus-visible rings, prefers-reduced-motion"),
            ("robustness", 1.0, "Handles 65-char titles, empty filter states, 0 vs missing counts without layout jumps"),
        ],
    },
    "dashboard": {
        "title": "Analytical Dashboard / Operational SaaS",
        "dimensions": [
            ("functional_fidelity", 1.0, "Working filters, sorting, detail inspection, permission/error states"),
            ("visual_craft_and_specificity", 1.0, "Information hierarchy in 1s, tabular-nums, hairline structure without card-soup"),
            ("usability_and_mobile", 1.0, "Full HD 1920px utilization + usable 390px mobile stacking/sheets"),
            ("accessibility", 1.0, "Keyboard triage, accessible names, status color paired with text/icon"),
            ("robustness", 1.0, "HiDPI DPR 2-3 sharp charts, live refresh without layout jump, edge data"),
        ],
    },
    "landing": {
        "title": "Commercial Landing Page / Editorial Showcase",
        "dimensions": [
            ("functional_fidelity", 1.0, "Honest product truth, working primary CTA/form path, zero fake claims"),
            ("visual_craft_and_specificity", 1.0, "Distinctive subject-driven direction, varied rhythm, no generic AI template"),
            ("usability_and_mobile", 1.0, "Thumb-friendly mobile adaptation, clear first-viewport hierarchy"),
            ("accessibility", 1.0, "Readable contrast, semantic landmarks, reduced motion"),
            ("robustness", 1.0, "No clipped text, broken images, or stalled scroll sections"),
        ],
    },
    "backend": {
        "title": "Backend Service / API / Data Change",
        "dimensions": [
            ("functional_fidelity", 1.0, "Passes hidden behavioral checks through public entry points"),
            ("concurrency_and_idempotency", 1.0, "Duplicate events, retries, and partial failures preserve invariants"),
            ("security_and_boundaries", 1.0, "Auth/tenant boundaries enforced on allowed and denied paths"),
            ("maintainability", 1.0, "Minimal scoped diff without dead code or hidden side effects"),
        ],
    },
}


def build_blind_packet(run_a: Path, run_b: Path, out_dir: Path, product_type: str, seed: int) -> dict:
    """Copy deliverables & screenshots into anonymized Candidate_1 / Candidate_2 folders for blind judging."""
    if product_type not in RUBRICS:
        raise SystemExit(f"Unknown product_type {product_type!r}; choose from {', '.join(RUBRICS)}")
    rng = random.Random(seed)
    items = [("A", run_a.resolve()), ("B", run_b.resolve())]
    rng.shuffle(items)
    out_dir.mkdir(parents=True, exist_ok=True)
    key = {"product_type": product_type, "seed": seed, "mapping": {}}

    for idx, (orig_label, src) in enumerate(items, 1):
        cid = f"candidate_{idx}"
        key["mapping"][cid] = {"origin_label": orig_label, "source_path": str(src)}
        dest = out_dir / cid
        if dest.exists():
            shutil.rmtree(dest)
        # Exclude workflow metadata and logs so the blind judge cannot infer which condition ran!
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns(
            ".skills-workflow", ".claude", ".agents", ".git", "__pycache__", "*.jsonl",
        ))

    rubric_md = [
        f"# Blind Evaluation Packet ({RUBRICS[product_type]['title']})",
        "",
        "Score `candidate_1` and `candidate_2` from 0 to 5 on each dimension **without opening `blind_key.json`**.",
        "",
        "| Dimension | Criterion | candidate_1 (0-5) | candidate_2 (0-5) | Evidence / Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for dim, _, desc in RUBRICS[product_type]["dimensions"]:
        rubric_md.append(f"| `{dim}` | {desc} | | | |")
    rubric_md += [
        "",
        "After scoring, save `scores.json` and run `python evals/quality_rubric.py unblind --packet <dir> --scores scores.json`.",
    ]
    (out_dir / "BLIND_RUBRIC.md").write_text("\n".join(rubric_md) + "\n", encoding="utf-8")
    (out_dir / "blind_key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return key


def unblind(packet_dir: Path, scores_path: Path) -> dict:
    key = json.loads((packet_dir / "blind_key.json").read_text(encoding="utf-8"))
    scores = json.loads(scores_path.read_text(encoding="utf-8"))
    out = {"product_type": key["product_type"], "results": {}}
    for cid, meta in key["mapping"].items():
        c_scores = scores.get(cid) or {}
        vals = [v for v in c_scores.values() if isinstance(v, (int, float))]
        out["results"][meta["origin_label"]] = {
            "blind_id": cid,
            "source_path": meta["source_path"],
            "dimension_scores": c_scores,
            "mean_quality_score": round(sum(vals) / len(vals), 2) if vals else None,
        }
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    bp = sub.add_parser("blind-pack", help="create anonymized paired evaluation packet")
    bp.add_argument("--run-a", type=Path, required=True)
    bp.add_argument("--run-b", type=Path, required=True)
    bp.add_argument("--product-type", choices=sorted(RUBRICS), default="edu-app")
    bp.add_argument("--out", type=Path, required=True)
    bp.add_argument("--seed", type=int, default=42)

    ub = sub.add_parser("unblind", help="reveal origin labels for completed blind scores")
    ub.add_argument("--packet", type=Path, required=True)
    ub.add_argument("--scores", type=Path, required=True)

    sub.add_parser("list-rubrics", help="show available product-type quality rubrics")

    a = ap.parse_args(argv)
    if a.cmd == "blind-pack":
        key = build_blind_packet(a.run_a, a.run_b, a.out, a.product_type, a.seed)
        print(f"Blind packet created in {a.out} (blind_key.json written; do not inspect before scoring).")
        return 0
    if a.cmd == "unblind":
        print(json.dumps(unblind(a.packet, a.scores), indent=2, ensure_ascii=False))
        return 0
    if a.cmd == "list-rubrics":
        print(json.dumps({k: v["title"] for k, v in RUBRICS.items()}, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
