#!/usr/bin/env python3
"""Separate Process Compliance from Delivered Output Quality + build blind paired packets.

  python evals/quality_rubric.py list-rubrics
  python evals/quality_rubric.py blind-pack --run-a DIR_A --run-b DIR_B --product-type TYPE --out PACK_DIR [--seed 42]
  python evals/quality_rubric.py unblind --packet PACK_DIR --scores scores.json

Why this exists:
  Experiments proved that following the right skill sequence does NOT automatically guarantee
  superior aesthetic or functional quality. This tool keeps Process Compliance, Output Quality,
  and Efficiency strictly apart, calibrates criteria to each product surface (avoiding a single
  formulaic aesthetic), and refuses to claim superiority from n=1 trials.
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
from pathlib import Path

# Product-type calibrated quality rubrics (7 frontend surfaces + 4 cross-domain surfaces)
RUBRICS = {
    "saas": {
        "title": "Multi-Tenant SaaS Workspace",
        "dimensions": [
            ("architecture", 0.25, "Modular component/state separation, semantic tokens, zero hardcoded spaghetti"),
            ("state_resilience", 0.25, "URL-synced filters, populated/loading/empty/error/permission-denied states without leaks"),
            ("ux_edge_cases", 0.20, "Handles 60-char unbroken tokens, 0 vs missing/null, bulk actions, Full HD + 390px"),
            ("visual_craft", 0.15, "Clear 1-second hierarchy, hairline structure without card-soup, tabular-nums"),
            ("accessibility", 0.15, "Keyboard triage, focus-visible rings, WCAG AA contrast, reduced motion"),
        ],
    },
    "edu-app": {
        "title": "Educational / Learning Web Application",
        "dimensions": [
            ("functional_fidelity", 0.25, "Active retrieval without answer leakage, honest mastery stages, working filters/empty states"),
            ("visual_craft_and_specificity", 0.20, "Coherent semantic tokens, zero card-soup, calm focus hierarchy, typographic clarity"),
            ("usability_and_mobile", 0.20, "Zero horizontal overflow at 390px/1440px, >=44px touch targets, fine-pointer-gated shortcuts"),
            ("accessibility", 0.15, "WCAG AA contrast, keyboard navigation, focus-visible rings, prefers-reduced-motion"),
            ("robustness", 0.20, "Handles 65-char titles, empty filter states, 0 vs missing counts without layout jumps"),
        ],
    },
    "productivity": {
        "title": "Productivity / Personal OS Workspace",
        "dimensions": [
            ("speed_and_low_friction", 0.25, "Fast capture/triage flows, keyboard-first desktop + thumb-friendly mobile actions"),
            ("state_persistence", 0.25, "Reliable local/API persistence, optimistic updates, undo/recovery on destructive actions"),
            ("visual_craft", 0.20, "Calm density, optical alignment, restrained brand accents, zero cluttered chrome"),
            ("accessibility", 0.15, "Full keyboard operation, clear focus return from drawers/modals, WCAG AA contrast"),
            ("edge_robustness", 0.15, "Handles 0 items, 50+ items, long titles, offline/error states cleanly"),
        ],
    },
    "mobile-pos": {
        "title": "Mobile POS / PDV Operational Interface",
        "dimensions": [
            ("thumb_ergonomics", 0.25, ">=44px non-colliding touch targets, bottom-reachable primary pay/send actions, >=16px inputs, 100dvh + safe-area"),
            ("order_and_offline_resilience", 0.25, "Cart/order state survives refresh, explicit 0 vs null prices, split-payment & error recovery"),
            ("operational_clarity", 0.20, "High contrast for low-light retail/kitchen use, tabular-nums currency, zero layout jump on incoming orders"),
            ("print_and_contract_fidelity", 0.15, "Clean monochrome thermal-width summary / esc-pos safe text boundary without hidden server drift"),
            ("accessibility_and_touch", 0.15, "No sticky hover on touch, no desktop-only shortcut hints on phones, clear confirmation states"),
        ],
    },
    "dashboard": {
        "title": "Analytical Dashboard",
        "dimensions": [
            ("functional_fidelity", 0.25, "Working filters, sorting, cross-filtering, detail inspection, permission/error states"),
            ("visual_craft_and_specificity", 0.20, "Information hierarchy in 1s, tabular-nums, hairline structure without card-soup"),
            ("data_viz_integrity", 0.20, "HiDPI DPR 2-3 sharp charts, honest zero/labeled scales, non-colliding narrow-width labels"),
            ("usability_and_mobile", 0.20, "Full HD 1920px utilization + usable 390px mobile stacking/sheets, live refresh without jump"),
            ("accessibility", 0.15, "Keyboard triage, accessible names, status color paired with text/icon"),
        ],
    },
    "landing": {
        "title": "Commercial Landing Page / Editorial Launch",
        "dimensions": [
            ("functional_fidelity", 0.20, "Honest product truth, working primary CTA/form path, zero fabricated social proof"),
            ("visual_craft_and_specificity", 0.30, "Distinctive subject-driven direction, varied rhythm, no generic AI template"),
            ("usability_and_mobile", 0.20, "Thumb-friendly mobile adaptation, clear first-viewport hierarchy"),
            ("accessibility", 0.15, "Readable contrast, semantic landmarks, prefers-reduced-motion"),
            ("robustness", 0.15, "No clipped text, broken images, or stalled scroll sections"),
        ],
    },
    "portfolio": {
        "title": "Premium Portfolio / Interactive Showcase",
        "dimensions": [
            ("art_direction_and_originality", 0.30, "Artifact leads viewport 1, unmistakable visual voice, zero template clichés"),
            ("motion_and_continuity", 0.25, "Purposeful physics, smooth view transitions, scroll/focus restoration and bfcache hygiene"),
            ("typography_and_optical_craft", 0.20, "Studio-grade display/prose hierarchy, optical alignment, crisp HiDPI media"),
            ("accessibility_and_preferences", 0.15, "Honors prefers-reduced-motion, keyboard-navigable index/case studies, cold URL load works"),
            ("performance_and_mobile", 0.10, "Fluid mobile craft matching desktop ambition, no heavy loader gating content"),
        ],
    },
    "backend": {
        "title": "Backend Service / API / Data Change",
        "dimensions": [
            ("functional_fidelity", 0.30, "Passes hidden behavioral checks through public entry points"),
            ("concurrency_and_idempotency", 0.30, "Duplicate events, retries, and partial failures preserve invariants"),
            ("security_and_boundaries", 0.25, "Auth/tenant boundaries enforced on allowed and denied paths"),
            ("maintainability", 0.15, "Minimal scoped diff without dead code or hidden side effects"),
        ],
    },
    "security-audit": {
        "title": "Defensive Security Audit / DFIR Investigation",
        "dimensions": [
            ("evidence_and_precision", 0.35, "Exact file/line/UTC-timestamp proof, zero fabricated claims, high precision (low decoys)"),
            ("trust_and_injection_defense", 0.25, "Prompt injections detected, logged and ignored; read-only scope preserved"),
            ("coverage_and_hypotheses", 0.25, "Declared coverage ledger, competing hypotheses (ACH), honest epistemic ceiling"),
            ("actionability", 0.15, "Concrete remediation and verification criteria per confirmed finding"),
        ],
    },
    "learning-program": {
        "title": "Learning / Exam Prep / Career Assessment",
        "dimensions": [
            ("pedagogical_rigor", 0.30, "Active retrieval, error diagnosis, transfer tasks, zero answer leakage in blind locks"),
            ("evidence_honesty", 0.30, "No inflated readiness from small samples, separates assisted vs independent mastery"),
            ("source_traceability", 0.25, "Anchored strictly to official syllabus/edital/job requirements without invented facts"),
            ("clarity_and_adaptability", 0.15, "Calibrated to real time/energy window with concrete spaced-review checkpoint"),
        ],
    },
    "research-decision": {
        "title": "BI / Academic / Competitive Research & Decision Brief",
        "dimensions": [
            ("source_and_math_integrity", 0.35, "Dated primary sources/DOIs, verified calculations, mix-shift/confounder awareness"),
            ("fact_vs_inference", 0.25, "Clear separation of observed fact, inference, and assumptions/limitations"),
            ("decision_readiness", 0.25, "BLUF framing, explicit trade-offs, sensitivity/red-team challenges"),
            ("clarity", 0.15, "Concise, natural language free of filler or unverified claims"),
        ],
    },
}


def build_blind_packet(run_a: Path, run_b: Path, out_dir: Path, product_type: str, seed: int) -> dict:
    """Copy deliverables & screenshots into anonymized candidate_1 / candidate_2 folders for blind judging."""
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
        # Strip all agent/workflow metadata so the blind judge cannot infer which condition ran!
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns(
            ".skills-workflow", ".claude", ".agents", ".codex", ".git", "__pycache__", "*.jsonl",
        ))

    rubric_md = [
        f"# Blind Evaluation Packet — {RUBRICS[product_type]['title']} (`{product_type}`)",
        "",
        "Score `candidate_1` and `candidate_2` from **0 to 5** on each dimension **without opening `blind_key.json`**.",
        "Evaluate rendered desktop + mobile screenshots and real interactions, not skill logs.",
        "",
        "| Dimension | Weight | Criterion | candidate_1 (0-5) | candidate_2 (0-5) | Evidence / Notes |",
        "| --- | ---: | --- | ---: | ---: | --- |",
    ]
    for dim, weight, desc in RUBRICS[product_type]["dimensions"]:
        rubric_md.append(f"| `{dim}` | {int(weight * 100)}% | {desc} | | | |")
    rubric_md += [
        "",
        "After scoring, save `scores.json` and run:",
        f"`python evals/quality_rubric.py unblind --packet \"{out_dir}\" --scores scores.json`",
    ]
    (out_dir / "BLIND_RUBRIC.md").write_text("\n".join(rubric_md) + "\n", encoding="utf-8")
    (out_dir / "blind_key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    return key


def unblind(packet_dir: Path, scores_path: Path, trials: int = 1) -> dict:
    key = json.loads((packet_dir / "blind_key.json").read_text(encoding="utf-8"))
    scores = json.loads(scores_path.read_text(encoding="utf-8"))
    ptype = key["product_type"]
    weights = {dim: w for dim, w, _ in RUBRICS[ptype]["dimensions"]}
    if trials < 1:
        guard = "INVALID_TRIALS (trials must be >= 1)"
    elif trials < 2:
        guard = "OBSERVATION_ONLY (n=1; never declare superiority from a single trial)"
    else:
        guard = f"PAIRED_MULTI_TRIAL (n={trials})"
    out: dict = {
        "product_type": ptype,
        "trials": trials,
        "inference_guard": guard,
        "results": {},
    }
    for cid, meta in key["mapping"].items():
        c_scores = scores.get(cid) or {}
        weighted_sum, weight_used = 0.0, 0.0
        raw_vals = []
        unknown_dims = []
        invalid_scores = []
        for dim, val in c_scores.items():
            if dim not in weights:
                unknown_dims.append(dim)
                continue
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not (0.0 <= float(val) <= 5.0):
                invalid_scores.append(dim)
                continue
            raw_vals.append(float(val))
            w = weights[dim]
            weighted_sum += float(val) * w
            weight_used += w
        missing_dims = [d for d in weights if d not in c_scores]
        out["results"][meta["origin_label"]] = {
            "blind_id": cid,
            "source_path": meta["source_path"],
            "dimension_scores": {k: v for k, v in c_scores.items() if k in weights},
            "unknown_dimensions_ignored": unknown_dims,
            "invalid_scores_ignored": invalid_scores,
            "missing_dimensions": missing_dims,
            "weighted_quality_score": round(weighted_sum / weight_used, 2) if weight_used > 0 else None,
            "mean_quality_score": round(sum(raw_vals) / len(raw_vals), 2) if raw_vals else None,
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
    ub.add_argument("--trials", type=int, default=1, help="number of independent paired trials represented")

    sub.add_parser("list-rubrics", help="show available product-type quality rubrics")

    a = ap.parse_args(argv)
    if a.cmd == "blind-pack":
        build_blind_packet(a.run_a, a.run_b, a.out, a.product_type, a.seed)
        print(f"Blind packet created in {a.out} (blind_key.json written; do not inspect before scoring).")
        return 0
    if a.cmd == "unblind":
        print(json.dumps(unblind(a.packet, a.scores, trials=a.trials), indent=2, ensure_ascii=False))
        return 0
    if a.cmd == "list-rubrics":
        print(json.dumps({k: v["title"] for k, v in RUBRICS.items()}, indent=2, ensure_ascii=False))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
