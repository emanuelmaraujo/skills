#!/usr/bin/env python3
"""Forensic Threat Attribution & Dual-Graph ACH Correlator with Anti-Doxxing & Authority Handoff Pack.

Correlates incident forensic evidence (IOCs, code/build artifacts, TTPs, infrastructure, timing)
against public/authorized threat intelligence using competing attribution hypotheses (ACH),
explicit confidence ceilings, false-flag/shared-tooling penalties, PII/anti-doxxing hygiene,
and automatic generation of a legal/authority handoff pack when protected records are required.

Subcommands:
  correlate --case <attribution_case.json> --out <attribution_report.json>
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Attribution epistemic ceiling ladder (never jumps straight to legal identification from OSINT alone)
ATTRIBUTION_LEVELS = (
    "insufficient_evidence",
    "activity_cluster",
    "known_campaign_overlap",
    "documented_actor_hypothesis",
)

# Patterns that must never leak into attribution claims (anti-doxxing / sensitive PII guard)
SENSITIVE_PII_PATTERNS = {
    "brazil_cpf": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    "us_ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "personal_phone": re.compile(r"(?:\+?55\s?)?\(?\d{2}\)?\s?9\d{4}-\d{4}"),
    "residential_address_cue": re.compile(r"\b(?:rua|avenida|av\.|apartamento|apto|cep\s*\d{5}-?\d{3})\b", re.I),
}

PROTECTED_RECORD_TYPES = {
    "isp_subscriber_logs",
    "registrar_billing_records",
    "hosting_kyc_payment",
    "exchange_kyc_records",
    "telecom_cdr",
    "platform_private_audit_logs",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def scan_anti_doxxing(case: dict[str, Any]) -> list[dict[str, str]]:
    """Detect any sensitive personal PII present in attribution inputs or hypotheses."""
    alerts: list[dict[str, str]] = []
    sections = {
        "hypotheses": case.get("attribution_hypotheses") or [],
        "evidence": case.get("forensic_evidence") or [],
        "notes": case.get("notes") or [],
    }
    for sec_name, content in sections.items():
        blob = json.dumps(content, ensure_ascii=False)
        for pii_kind, rx in SENSITIVE_PII_PATTERNS.items():
            if rx.search(blob):
                alerts.append({
                    "section": sec_name,
                    "pii_kind": pii_kind,
                    "action": "REDACT_AND_EXCLUDE_FROM_ATTRIBUTION",
                    "detail": "Sensitive personal identifier detected; strip from public/analytical report and route strictly via authorized legal channel if relevant.",
                })
    return alerts


def evaluate_attribution(case: dict[str, Any]) -> dict[str, Any]:
    """Run dual-graph ACH attribution correlation with confidence ceilings and legal handoff pack."""
    evidence_list = case.get("forensic_evidence") or []
    ev_by_id = {str(e["id"]): e for e in evidence_list if "id" in e}
    hypotheses = case.get("attribution_hypotheses") or []
    pii_alerts = scan_anti_doxxing(case)

    # Dual-graph compact digest (ARTEX coldgraph pattern)
    asset_nodes = sorted({
        f"{e.get('artifact_type', 'artifact')}:{e.get('indicator', e['id'])}"
        for e in evidence_list
    })
    anchor_links = []
    scored_hypotheses = []

    for h in hypotheses:
        hid = str(h.get("id", "AH-?"))
        sup_ids = [str(x) for x in (h.get("supporting_evidence_ids") or [])]
        con_ids = [str(x) for x in (h.get("contradicting_evidence_ids") or [])]
        missing_ev = [str(x) for x in (h.get("missing_evidence") or [])]
        unknown_refs = [eid for eid in sup_ids + con_ids if eid not in ev_by_id]

        # Weight supporting evidence by diagnosticity (high/medium/low), penalize contradictions heavily (Heuer ACH)
        diag_weight = {"high": 3.0, "medium": 2.0, "low": 1.0}
        support_score = 0.0
        shared_tooling_hits = 0
        false_flag_hits = 0
        for eid in sup_ids:
            ev = ev_by_id.get(eid)
            if not ev:
                continue
            anchor_links.append({"hypothesis_id": hid, "evidence_id": eid, "stance": "consistent"})
            w = diag_weight.get(str(ev.get("diagnosticity", "low")).lower(), 1.0)
            if ev.get("shared_or_commodity_tooling"):
                w *= 0.35
                shared_tooling_hits += 1
            if ev.get("false_flag_suspected"):
                w *= 0.25
                false_flag_hits += 1
            support_score += w

        contradiction_penalty = 0.0
        for eid in con_ids:
            ev = ev_by_id.get(eid)
            if not ev:
                continue
            anchor_links.append({"hypothesis_id": hid, "evidence_id": eid, "stance": "inconsistent"})
            contradiction_penalty += diag_weight.get(str(ev.get("diagnosticity", "medium")).lower(), 2.0) * 1.5

        net_score = round(support_score - contradiction_penalty, 2)

        # Enforce strict attribution confidence ceiling
        requested_level = str(h.get("proposed_level", "activity_cluster")).lower()
        if contradiction_penalty >= 3.0 or unknown_refs:
            ach_status = "weakened_or_disfavored"
            confidence = "low"
            effective_level = "insufficient_evidence"
        elif support_score >= 6.0 and contradiction_penalty == 0 and shared_tooling_hits == 0 and false_flag_hits == 0:
            ach_status = "leading_hypothesis"
            confidence = "medium"  # High confidence for named actor requires corroborated multi-layer non-commodity proof
            effective_level = requested_level if requested_level in ATTRIBUTION_LEVELS else "documented_actor_hypothesis"
        elif support_score >= 3.0 and net_score > 0:
            ach_status = "plausible_open"
            confidence = "low" if (shared_tooling_hits or false_flag_hits or contradiction_penalty > 0) else "medium"
            effective_level = "known_campaign_overlap" if requested_level == "documented_actor_hypothesis" else (
                requested_level if requested_level in ATTRIBUTION_LEVELS else "activity_cluster"
            )
        else:
            ach_status = "inconclusive"
            confidence = "low"
            effective_level = "insufficient_evidence"

        # Never permit legal/individual attribution from technical/OSINT overlap alone
        ceiling_notes = []
        if requested_level not in ATTRIBUTION_LEVELS:
            ceiling_notes.append(f"Requested level {requested_level!r} downgraded: technical/OSINT correlation never establishes legal individual attribution.")
        if shared_tooling_hits:
            ceiling_notes.append(f"{shared_tooling_hits} supporting item(s) involve commodity/shared tooling or infrastructure (diagnostic weight reduced).")
        if false_flag_hits:
            ceiling_notes.append(f"{false_flag_hits} supporting item(s) carry false-flag/spoofing risk (e.g. language strings, compile timestamps).")
        if unknown_refs:
            ceiling_notes.append(f"Broken evidence_id references: {unknown_refs}")

        scored_hypotheses.append({
            "id": hid,
            "actor_or_cluster": h.get("actor_or_cluster", "unattributed_cluster"),
            "statement": h.get("statement", ""),
            "ach_status": ach_status,
            "effective_attribution_level": effective_level,
            "confidence": confidence,
            "support_score": round(support_score, 2),
            "contradiction_penalty": round(contradiction_penalty, 2),
            "net_score": net_score,
            "supporting_evidence_ids": sup_ids,
            "contradicting_evidence_ids": con_ids,
            "missing_evidence": missing_ev,
            "ceiling_notes": ceiling_notes,
        })

    scored_hypotheses.sort(key=lambda x: (-x["net_score"], x["id"]))
    has_benign_or_alternative = len(scored_hypotheses) >= 2

    # Authority handoff pack when protected legal records are needed
    legal_gaps = [str(g) for g in (case.get("protected_records_needed") or [])]
    handoff_required = bool(legal_gaps) or bool(pii_alerts)
    preserved = [
        {
            "evidence_id": e["id"],
            "source": e.get("source", ""),
            "sha256": e.get("sha256"),
            "collected_utc": e.get("collected_utc"),
        }
        for e in evidence_list
        if "id" in e
    ]
    authority_handoff = {
        "required": handoff_required,
        "legal_boundary_statement": (
            "Technical and passive OSINT correlation stops at activity-cluster / documented-campaign hypotheses. "
            "Identifying natural persons behind infrastructure or accounts requires formal legal process via competent authorities."
        ),
        "protected_records_needed": legal_gaps,
        "recognized_legal_record_categories": sorted(set(legal_gaps) & PROTECTED_RECORD_TYPES),
        "preserved_evidence_manifest": preserved,
        "recommended_recipients": case.get("competent_authorities") or ["CSIRT / CERT nacional", "Autoridade policial / Ministério Público especializado em crimes cibernéticos", "DPO / Jurídico interno"],
        "chain_of_custody_checklist": [
            "Preservar cópias imutáveis com SHA-256 e carimbo UTC de todos os logs e artefatos.",
            "Documentar fuso horário original (timestamp_raw), ferramenta de coleta e operador responsável.",
            "Não realizar acesso intrusivo, desanonimização invasiva ou contato direto com infraestrutura suspeita.",
            "Saneamento de PII irrelevante antes de circulação interna; compartilhamento integral apenas sob cadeia formal.",
        ],
    }

    return {
        "schema_version": 1,
        "case_id": case.get("case_id", "ATTR-CASE"),
        "generated_utc": utc_now(),
        "dual_graph_digest": {
            "asset_nodes_count": len(asset_nodes),
            "asset_nodes": asset_nodes,
            "hypothesis_anchors": anchor_links,
        },
        "ach_guardrails": {
            "competing_hypotheses_present": has_benign_or_alternative,
            "anti_doxxing_alerts": pii_alerts,
            "anti_doxxing_clean": len(pii_alerts) == 0,
        },
        "attribution_hypotheses": scored_hypotheses,
        "authority_handoff_pack": authority_handoff,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("correlate")
    p.add_argument("--case", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)

    if args.cmd == "correlate":
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        report = evaluate_attribution(case)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({
            "status": "OK",
            "hypotheses": len(report["attribution_hypotheses"]),
            "anti_doxxing_clean": report["ach_guardrails"]["anti_doxxing_clean"],
            "handoff_required": report["authority_handoff_pack"]["required"],
            "out": str(args.out),
        }))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
