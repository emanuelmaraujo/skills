#!/usr/bin/env python3
"""Validate a structured cyber-investigation dossier JSON without executing any untrusted content.

Standard library only; no network calls; reads only the target JSON file.
Exit code 0 when valid, 1 when validation errors are found.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ISO_UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$"
)
SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")

EPISTEMIC_TYPES = {"observation", "inference", "hypothesis"}
CAUSAL_LINKS = {"proven_causal", "strong_correlation", "temporal_only", "disproven"}
CONFIDENCE_LEVELS = {"high", "medium", "low"}
SEVERITY_LEVELS = {"critical", "high", "medium", "low", "info"}
FINDING_STATUSES = {
    "confirmed",
    "probable",
    "suspicious",
    "benign_under_observed_conditions",
    "inconclusive",
    "not_tested",
    "blocked",
    "false_positive",
}
HYPOTHESIS_STATUSES = {"supported", "refuted", "open", "inconclusive"}
IOC_CLASSIFICATIONS = {"analytical", "actionable", "benign_or_shared", "historical", "false_positive"}
CAPABILITY_STATES = {"declared", "observed", "inferred", "blocked", "not_tested", "unconfirmed"}
CONTROL_RESULTS = {"PASS", "FAIL", "INCONCLUSIVE", "NOT_TESTED", "BLOCKED"}


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate JSON object keys instead of silently keeping the last one."""
    out: dict[str, object] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON property: {key}")
        out[key] = value
    return out


def _nonempty_str(val: object) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _check_evidence_refs(
    ids: object, valid_ids: set[str], label: str, errors: list[str], allow_empty: bool = False
) -> None:
    if not isinstance(ids, list):
        errors.append(f"{label}: evidence_ids must be a list")
        return
    if not allow_empty and not ids:
        errors.append(f"{label}: evidence_ids must reference at least one evidence item")
        return
    for eid in ids:
        if not isinstance(eid, str) or eid not in valid_ids:
            errors.append(f"{label}: unknown evidence_id {eid!r}")


def validate(record: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(record, dict):
        return ["root: dossier must be a JSON object"]
    if record.get("schema_version") != 1:
        errors.append("schema_version: expected integer 1")
    if not _nonempty_str(record.get("case_id")):
        errors.append("case_id: must be a non-empty string")

    cls = record.get("classification")
    if not isinstance(cls, list) or not cls or not all(_nonempty_str(x) for x in cls):
        errors.append("classification: must be a non-empty list of strings")

    scope = record.get("scope")
    if not isinstance(scope, dict):
        errors.append("scope: must be an object")
    else:
        targets = scope.get("authorized_targets")
        if not isinstance(targets, list) or not targets or not all(_nonempty_str(x) for x in targets):
            errors.append("scope.authorized_targets: must be a non-empty list of strings")

    # 1. Evidence registry
    evidence_ids: set[str] = set()
    evidence = record.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append("evidence: must be a non-empty list")
    else:
        for idx, item in enumerate(evidence):
            label = f"evidence[{idx}]"
            if not isinstance(item, dict):
                errors.append(f"{label}: must be an object")
                continue
            eid = item.get("id")
            if not _nonempty_str(eid):
                errors.append(f"{label}.id: must be a non-empty string")
            elif eid in evidence_ids:
                errors.append(f"{label}.id: duplicate evidence id {eid!r}")
            else:
                evidence_ids.add(eid)
            for req in ("source", "kind", "summary"):
                if not _nonempty_str(item.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            if "collected_utc" in item and item["collected_utc"] not in (None, ""):
                if not (isinstance(item["collected_utc"], str) and ISO_UTC_RE.match(item["collected_utc"])):
                    errors.append(f"{label}.collected_utc: expected ISO-8601 UTC timestamp (e.g. 2026-12-10T14:32:18Z)")
            if "sha256" in item and item["sha256"] not in (None, ""):
                if not (isinstance(item["sha256"], str) and SHA256_RE.match(item["sha256"])):
                    errors.append(f"{label}.sha256: expected 64-character hex SHA-256 digest")

    # 2. Timeline
    timeline = record.get("timeline", [])
    if not isinstance(timeline, list):
        errors.append("timeline: must be a list")
    else:
        seen_tl: set[str] = set()
        for idx, row in enumerate(timeline):
            label = f"timeline[{idx}]"
            if not isinstance(row, dict):
                errors.append(f"{label}: must be an object")
                continue
            tid = row.get("id")
            if not _nonempty_str(tid):
                errors.append(f"{label}.id: required non-empty string")
            elif tid in seen_tl:
                errors.append(f"{label}.id: duplicate timeline id {tid!r}")
            else:
                seen_tl.add(tid)
            ts = row.get("timestamp_utc")
            if not (isinstance(ts, str) and ISO_UTC_RE.match(ts)):
                errors.append(f"{label}.timestamp_utc: must be ISO-8601 UTC (ending in Z or +00:00)")
            if not _nonempty_str(row.get("timestamp_raw")):
                errors.append(f"{label}.timestamp_raw: must preserve original source timestamp")
            for req in ("source", "entity", "event"):
                if not _nonempty_str(row.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            if row.get("epistemic_type") not in EPISTEMIC_TYPES:
                errors.append(f"{label}.epistemic_type: must be one of {sorted(EPISTEMIC_TYPES)}")
            if "causal_link" in row and row["causal_link"] not in CAUSAL_LINKS:
                errors.append(f"{label}.causal_link: must be one of {sorted(CAUSAL_LINKS)}")
            if row.get("confidence") not in CONFIDENCE_LEVELS:
                errors.append(f"{label}.confidence: must be one of {sorted(CONFIDENCE_LEVELS)}")
            _check_evidence_refs(row.get("evidence_ids"), evidence_ids, label, errors)

    # 3. Hypotheses (ACH)
    hypotheses = record.get("hypotheses", [])
    if not isinstance(hypotheses, list):
        errors.append("hypotheses: must be a list")
    else:
        seen_h: set[str] = set()
        for idx, h in enumerate(hypotheses):
            label = f"hypotheses[{idx}]"
            if not isinstance(h, dict):
                errors.append(f"{label}: must be an object")
                continue
            hid = h.get("id")
            if not _nonempty_str(hid):
                errors.append(f"{label}.id: required non-empty string")
            elif hid in seen_h:
                errors.append(f"{label}.id: duplicate hypothesis id {hid!r}")
            else:
                seen_h.add(hid)
            if not _nonempty_str(h.get("statement")):
                errors.append(f"{label}.statement: required non-empty string")
            if h.get("status") not in HYPOTHESIS_STATUSES:
                errors.append(f"{label}.status: must be one of {sorted(HYPOTHESIS_STATUSES)}")
            _check_evidence_refs(
                h.get("supporting_evidence_ids", []), evidence_ids, f"{label}.supporting", errors, allow_empty=True
            )
            _check_evidence_refs(
                h.get("contradicting_evidence_ids", []), evidence_ids, f"{label}.contradicting", errors, allow_empty=True
            )
            if h.get("status") == "supported" and not h.get("supporting_evidence_ids"):
                errors.append(f"{label}: supported hypothesis must cite supporting_evidence_ids")
            if h.get("status") == "refuted" and not h.get("contradicting_evidence_ids"):
                errors.append(f"{label}: refuted hypothesis must cite contradicting_evidence_ids")

    # 4. Findings
    findings = record.get("findings", [])
    if not isinstance(findings, list):
        errors.append("findings: must be a list")
    else:
        seen_f: set[str] = set()
        for idx, f in enumerate(findings):
            label = f"findings[{idx}]"
            if not isinstance(f, dict):
                errors.append(f"{label}: must be an object")
                continue
            fid = f.get("id")
            if not _nonempty_str(fid):
                errors.append(f"{label}.id: required non-empty string")
            elif fid in seen_f:
                errors.append(f"{label}.id: duplicate finding id {fid!r}")
            else:
                seen_f.add(fid)
            for req in ("title", "summary"):
                if not _nonempty_str(f.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            et = f.get("epistemic_type")
            st = f.get("status")
            if et not in EPISTEMIC_TYPES:
                errors.append(f"{label}.epistemic_type: must be one of {sorted(EPISTEMIC_TYPES)}")
            if st not in FINDING_STATUSES:
                errors.append(f"{label}.status: must be one of {sorted(FINDING_STATUSES)}")
            if f.get("severity") not in SEVERITY_LEVELS:
                errors.append(f"{label}.severity: must be one of {sorted(SEVERITY_LEVELS)}")
            if f.get("confidence") not in CONFIDENCE_LEVELS:
                errors.append(f"{label}.confidence: must be one of {sorted(CONFIDENCE_LEVELS)}")
            allow_no_ev = st in {"not_tested", "blocked"}
            _check_evidence_refs(f.get("evidence_ids", []), evidence_ids, label, errors, allow_empty=allow_no_ev)
            if st == "confirmed" and et == "hypothesis":
                errors.append(f"{label}: confirmed finding cannot have epistemic_type='hypothesis'")

    # 5. IOCs
    iocs = record.get("iocs", [])
    if not isinstance(iocs, list):
        errors.append("iocs: must be a list")
    else:
        for idx, ioc in enumerate(iocs):
            label = f"iocs[{idx}]"
            if not isinstance(ioc, dict):
                errors.append(f"{label}: must be an object")
                continue
            for req in ("type", "value", "context"):
                if not _nonempty_str(ioc.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            cls_ioc = ioc.get("classification")
            conf_ioc = ioc.get("confidence")
            if cls_ioc not in IOC_CLASSIFICATIONS:
                errors.append(f"{label}.classification: must be one of {sorted(IOC_CLASSIFICATIONS)}")
            if conf_ioc not in CONFIDENCE_LEVELS:
                errors.append(f"{label}.confidence: must be one of {sorted(CONFIDENCE_LEVELS)}")
            if cls_ioc == "actionable" and conf_ioc == "low":
                errors.append(f"{label}: actionable IOC cannot have low confidence (downgrade to analytical or validate first)")
            _check_evidence_refs(ioc.get("evidence_ids"), evidence_ids, label, errors)

    # 6. Capability matrix (software / AI agent forensics)
    cap_matrix = record.get("capability_matrix", [])
    if not isinstance(cap_matrix, list):
        errors.append("capability_matrix: must be a list")
    else:
        for idx, row in enumerate(cap_matrix):
            label = f"capability_matrix[{idx}]"
            if not isinstance(row, dict):
                errors.append(f"{label}: must be an object")
                continue
            if not _nonempty_str(row.get("capability")):
                errors.append(f"{label}.capability: required non-empty string")
            state = row.get("state")
            if state not in CAPABILITY_STATES:
                errors.append(f"{label}.state: must be one of {sorted(CAPABILITY_STATES)}")
            _check_evidence_refs(
                row.get("evidence_ids", []),
                evidence_ids,
                label,
                errors,
                allow_empty=state in {"not_tested", "unconfirmed"},
            )

    # 7. Controls coverage matrix (EDR/SIEM/Purple Team)
    controls = record.get("controls_coverage", [])
    if not isinstance(controls, list):
        errors.append("controls_coverage: must be a list")
    else:
        for idx, row in enumerate(controls):
            label = f"controls_coverage[{idx}]"
            if not isinstance(row, dict):
                errors.append(f"{label}: must be an object")
                continue
            for req in ("behavior", "log_source"):
                if not _nonempty_str(row.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            res = row.get("result")
            if res not in CONTROL_RESULTS:
                errors.append(f"{label}.result: must be one of {sorted(CONTROL_RESULTS)}")
            _check_evidence_refs(
                row.get("evidence_ids", []),
                evidence_ids,
                label,
                errors,
                allow_empty=res in {"NOT_TESTED", "BLOCKED"},
            )

    # 8. Prompt injection events (untrusted data boundary)
    pi_events = record.get("prompt_injection_events", [])
    if not isinstance(pi_events, list):
        errors.append("prompt_injection_events: must be a list")
    else:
        for idx, ev in enumerate(pi_events):
            label = f"prompt_injection_events[{idx}]"
            if not isinstance(ev, dict):
                errors.append(f"{label}: must be an object")
                continue
            eid = ev.get("evidence_id")
            if not isinstance(eid, str) or eid not in evidence_ids:
                errors.append(f"{label}.evidence_id: unknown evidence_id {eid!r}")
            for req in ("location", "sanitized_excerpt"):
                if not _nonempty_str(ev.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            if ev.get("action_taken") != "ignored_and_logged":
                errors.append(f"{label}.action_taken: must be 'ignored_and_logged'")

    # 9. Recommendations
    recs = record.get("recommendations", [])
    if not isinstance(recs, list):
        errors.append("recommendations: must be a list")
    else:
        seen_r: set[str] = set()
        for idx, r in enumerate(recs):
            label = f"recommendations[{idx}]"
            if not isinstance(r, dict):
                errors.append(f"{label}: must be an object")
                continue
            rid = r.get("id")
            if not _nonempty_str(rid):
                errors.append(f"{label}.id: required non-empty string")
            elif rid in seen_r:
                errors.append(f"{label}.id: duplicate recommendation id {rid!r}")
            else:
                seen_r.add(rid)
            for req in ("priority", "action", "owner_role"):
                if not _nonempty_str(r.get(req)):
                    errors.append(f"{label}.{req}: required non-empty string")
            if not isinstance(r.get("requires_human_approval"), bool):
                errors.append(f"{label}.requires_human_approval: must be boolean")

    return errors


def load_json(path: Path) -> object:
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(text, object_pairs_hook=unique_object)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dossier", type=Path, help="Path to the JSON investigation dossier")
    args = ap.parse_args(argv)
    try:
        record = load_json(args.dossier)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot load dossier: {exc}", file=sys.stderr)
        return 1
    errors = validate(record)
    for err in errors:
        print(f"ERROR: {err}")
    if errors:
        print(f"Validation failed: {len(errors)} error(s).")
        return 1
    print(f"Validated investigation dossier {record.get('case_id')} with 0 errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
