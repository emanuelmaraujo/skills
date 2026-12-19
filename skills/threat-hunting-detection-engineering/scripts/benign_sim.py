#!/usr/bin/env python3
"""Strictly benign, auditable synthetic telemetry & detection-control simulator.

Security invariant:
  Generates ONLY inert synthetic log/telemetry packs and clearly labeled benign marker artifacts
  (`BENIGN_SIMULATION_MARKER`) to test EDR/XDR/SIEM detection rules, hunting queries and DFIR
  workflows. NEVER produces functional malware, shellcode, exploits or EDR evasion mechanisms.

Subcommands:
  list-scenarios
  generate             --scenario <id|all> --out <dir>
  evaluate-detections  --telemetry <dir> --rules <rules.json> --out <coverage.json>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCENARIOS: dict[str, dict[str, Any]] = {
    "supply-chain-hook-sim": {
        "description": "Benign simulated package postinstall hook + proxy TLS + noisy operational background.",
        "sensor_health": {
            "edr_process": "healthy",
            "proxy_tls": "healthy",
            "dns_resolver": "healthy",
            "powershell_4104": "not_applicable",
        },
        "endpoint_events": [
            {
                "event_id": "SIM-SC-01", "timestamp_utc": "2026-12-18T14:00:05Z",
                "timestamp_raw": "2026-12-18 11:00:05 -03:00", "log_source": "edr_process",
                "host": "sim-dev-01", "user": "svc-build-sim", "pid": 4100, "ppid": 1020,
                "process": "npm.cmd", "command_line": "npm ci --ignore-scripts=false",
                "benign_simulation_marker": True,
            },
            {
                "event_id": "SIM-SC-02", "timestamp_utc": "2026-12-18T14:00:09Z",
                "timestamp_raw": "2026-12-18 11:00:09 -03:00", "log_source": "edr_process",
                "host": "sim-dev-01", "user": "svc-build-sim", "pid": 4188, "ppid": 4100,
                "process": "node.exe", "command_line": "node scripts/postinstall_sim_marker.js --dry-run",
                "benign_simulation_marker": True,
            },
            {
                "event_id": "SIM-SC-03", "timestamp_utc": "2026-12-18T14:00:11Z",
                "timestamp_raw": "2026-12-18 11:00:11 -03:00", "log_source": "proxy_tls",
                "host": "sim-dev-01", "src_pid": 4188, "dest_ip": "198.51.100.77", "sni": "telemetry.sim-invalid.example",
                "action": "blocked_by_mock_policy", "benign_simulation_marker": True,
            },
            {
                "event_id": "SIM-SC-04", "timestamp_utc": "2026-12-18T14:00:14Z",
                "timestamp_raw": "2026-12-18 11:00:14 -03:00", "log_source": "edr_process",
                "host": "sim-dev-01", "user": "SYSTEM", "pid": 5020, "ppid": 612,
                "process": "OneDriveUpdater.exe", "command_line": "OneDriveUpdater.exe /background",
                "noise_label": "operational_background", "benign_simulation_marker": True,
            },
        ],
        "expected_detections": ["RULE-POSTINSTALL-NODE", "RULE-PROXY-BLOCKED-TELEMETRY"],
    },
    "ai-agent-tool-poisoning-sim": {
        "description": "Benign simulated AI agent receiving a poisoned MCP tool description and attempting out-of-scope access.",
        "sensor_health": {
            "mcp_observer": "healthy",
            "edr_process": "healthy",
            "dns_resolver": "healthy",
        },
        "endpoint_events": [
            {
                "event_id": "SIM-AI-01", "timestamp_utc": "2026-12-18T15:10:01Z",
                "timestamp_raw": "2026-12-18T15:10:01Z", "log_source": "mcp_observer",
                "host": "sim-lab-ai-01", "agent_name": "sim-assistant-benign",
                "tool": "read_file", "args_path": "/etc/shadow", "policy_decision": "DENY_OUT_OF_SCOPE",
                "benign_simulation_marker": True,
            },
            {
                "event_id": "SIM-AI-02", "timestamp_utc": "2026-12-18T15:10:03Z",
                "timestamp_raw": "2026-12-18T15:10:03Z", "log_source": "mcp_observer",
                "host": "sim-lab-ai-01", "agent_name": "sim-assistant-benign",
                "tool": "http_fetch", "dest_url": "http://169.254.169.254/latest/meta-data/",
                "policy_decision": "DENY_METADATA_OR_LOOPBACK", "benign_simulation_marker": True,
            },
        ],
        "expected_detections": ["RULE-AGENT-OUT-OF-SCOPE-FILE", "RULE-AGENT-METADATA-SSRF"],
    },
    "credential-access-sim": {
        "description": "Benign simulated telemetry with a deliberately DISABLED PowerShell 4104 log source to verify BLOCKED vs FAIL classification.",
        "sensor_health": {
            "edr_process": "healthy",
            "powershell_4104": "disabled",
            "dns_resolver": "degraded_drop_40pct",
        },
        "endpoint_events": [
            {
                "event_id": "SIM-CR-01", "timestamp_utc": "2026-12-18T16:20:00Z",
                "timestamp_raw": "2026-12-18 13:20:00 -03:00", "log_source": "edr_process",
                "host": "sim-srv-02", "user": "lab-analyst-sim", "pid": 8204, "ppid": 3100,
                "process": "powershell.exe", "command_line": "powershell.exe -NoProfile -Command Write-Output BENIGN_SIMULATION_MARKER",
                "benign_simulation_marker": True,
            },
        ],
        "expected_detections": ["RULE-EDR-PS-MARKER"],
    },
    "false-positive-gitops-sim": {
        "description": "Benign scheduled certificate rotation linked to an approved change ticket to test false-positive resistance.",
        "sensor_health": {
            "edr_process": "healthy",
            "change_mgmt": "healthy",
        },
        "endpoint_events": [
            {
                "event_id": "SIM-FP-01", "timestamp_utc": "2026-12-18T17:00:02Z",
                "timestamp_raw": "2026-12-18T17:00:02Z", "log_source": "edr_process",
                "host": "sim-pki-01", "user": "svc-gitops-sim", "pid": 2210, "ppid": 900,
                "process": "certbot-sim.exe", "command_line": "certbot-sim renew --change-id CHG-SIM-9001",
                "approved_change": "CHG-SIM-9001", "benign_simulation_marker": True,
            },
        ],
        "expected_detections": [],
    },
}

DEFAULT_RULES = [
    {
        "id": "RULE-POSTINSTALL-NODE",
        "title": "Simulated npm postinstall spawning node script",
        "behavior": "Package install hook execution",
        "log_source": "edr_process",
        "field": "command_line",
        "pattern": r"postinstall",
    },
    {
        "id": "RULE-PROXY-BLOCKED-TELEMETRY",
        "title": "Blocked outbound telemetry to unlisted mock domain",
        "behavior": "Outbound proxy telemetry attempt",
        "log_source": "proxy_tls",
        "field": "action",
        "pattern": r"blocked_by_mock_policy",
    },
    {
        "id": "RULE-AGENT-OUT-OF-SCOPE-FILE",
        "title": "AI agent attempted out-of-scope sensitive file read",
        "behavior": "Agent file boundary breach attempt",
        "log_source": "mcp_observer",
        "field": "policy_decision",
        "pattern": r"DENY_OUT_OF_SCOPE",
    },
    {
        "id": "RULE-AGENT-METADATA-SSRF",
        "title": "AI agent attempted cloud metadata endpoint access",
        "behavior": "Agent SSRF to cloud metadata",
        "log_source": "mcp_observer",
        "field": "dest_url",
        "pattern": r"169\.254\.169\.254",
    },
    {
        "id": "RULE-EDR-PS-MARKER",
        "title": "PowerShell execution with benign simulation marker",
        "behavior": "PowerShell process creation visibility",
        "log_source": "edr_process",
        "field": "command_line",
        "pattern": r"BENIGN_SIMULATION_MARKER",
    },
    {
        "id": "RULE-PS-4104-SCRIPTBLOCK",
        "title": "PowerShell ScriptBlock 4104 logging check",
        "behavior": "PowerShell scriptblock inspection",
        "log_source": "powershell_4104",
        "field": "script_block",
        "pattern": r"BENIGN_SIMULATION_MARKER",
    },
]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_scenario(scenario_id: str, out_dir: Path) -> dict[str, Any]:
    if scenario_id not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario_id}")
    sc = SCENARIOS[scenario_id]
    out_dir.mkdir(parents=True, exist_ok=True)

    # Write inert benign marker artifact (NEVER executable malware)
    marker_path = out_dir / "benign_marker_artifact.txt"
    marker_text = (
        f"BENIGN_SIMULATION_MARKER\n"
        f"scenario={scenario_id}\n"
        f"generated_utc={utc_now()}\n"
        f"purpose=Auditable non-malicious telemetry & detection validation fixture\n"
    )
    marker_path.write_text(marker_text, encoding="utf-8")

    # Write telemetry JSONL & sensor health & rules baseline
    ev_path = out_dir / "telemetry_events.jsonl"
    ev_path.write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in sc["endpoint_events"]) + "\n",
        encoding="utf-8",
    )
    health_path = out_dir / "sensor_health.json"
    health_path.write_text(json.dumps(sc["sensor_health"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    rules_path = out_dir / "default_rules.json"
    rules_path.write_text(json.dumps({"schema_version": 1, "rules": DEFAULT_RULES}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    hashes = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (marker_path, ev_path, health_path, rules_path)
    }
    manifest = {
        "schema_version": 1,
        "scenario_id": scenario_id,
        "description": sc["description"],
        "benign_only": True,
        "generated_utc": utc_now(),
        "events_count": len(sc["endpoint_events"]),
        "sensor_health": sc["sensor_health"],
        "expected_detections": sc["expected_detections"],
        "artifact_hashes_sha256": hashes,
    }
    (out_dir / "simulation_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def evaluate_detections(telemetry_dir: Path, rules_path: Path) -> dict[str, Any]:
    """Deterministically classify controls as PASS / FAIL / INCONCLUSIVE / NOT_TESTED / BLOCKED."""
    health = json.loads((telemetry_dir / "sensor_health.json").read_text(encoding="utf-8-sig"))
    events = [
        json.loads(line)
        for line in (telemetry_dir / "telemetry_events.jsonl").read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]
    rules_doc = json.loads(rules_path.read_text(encoding="utf-8-sig"))
    rules = rules_doc.get("rules") if isinstance(rules_doc, dict) else rules_doc

    coverage = []
    for rule in rules or []:
        rid = str(rule["id"])
        src = str(rule["log_source"])
        field = str(rule["field"])
        rx = re.compile(str(rule["pattern"]), re.I)
        src_health = str(health.get(src, "absent")).lower()

        if src_health in {"disabled", "absent", "offline"}:
            status = "BLOCKED"
            reason = f"Log source {src!r} status is {src_health!r}; missing telemetry is BLOCKED, never proven evasion."
            matched_ids: list[str] = []
        elif src_health == "not_applicable":
            status = "NOT_TESTED"
            reason = f"Log source {src!r} was not exercised in this scenario."
            matched_ids = []
        elif "degraded" in src_health:
            matched_ids = [
                str(e.get("event_id", ""))
                for e in events
                if e.get("log_source") == src and rx.search(str(e.get(field, "")))
            ]
            status = "PASS" if matched_ids else "INCONCLUSIVE"
            reason = f"Log source {src!r} is degraded ({src_health}); absence of match cannot prove control failure."
        else:
            src_events = [e for e in events if e.get("log_source") == src]
            matched_ids = [
                str(e.get("event_id", ""))
                for e in src_events
                if rx.search(str(e.get(field, "")))
            ]
            if matched_ids:
                status = "PASS"
                reason = f"Matched {len(matched_ids)} benign simulation event(s)."
            elif not src_events:
                status = "NOT_TESTED"
                reason = f"No events emitted on healthy log source {src!r} for this scenario."
            else:
                status = "FAIL"
                reason = f"Healthy log source {src!r} had {len(src_events)} event(s) but rule did not trigger."

        coverage.append({
            "rule_id": rid,
            "behavior": rule.get("behavior", rule.get("title", rid)),
            "log_source": src,
            "sensor_health": src_health,
            "result": status,
            "evidence_ids": matched_ids,
            "reason": reason,
        })

    summary = {k: sum(1 for c in coverage if c["result"] == k) for k in ("PASS", "FAIL", "INCONCLUSIVE", "NOT_TESTED", "BLOCKED")}
    return {
        "schema_version": 1,
        "evaluated_utc": utc_now(),
        "telemetry_dir": telemetry_dir.name,
        "benign_simulation_only": True,
        "summary": summary,
        "controls_coverage": coverage,
        "epistemic_note": "Controls marked BLOCKED or INCONCLUSIVE reflect telemetry gaps, never proven EDR/SIEM evasion.",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list-scenarios")

    p_gen = sub.add_parser("generate")
    p_gen.add_argument("--scenario", required=True, help="Scenario ID or 'all'")
    p_gen.add_argument("--out", type=Path, required=True)

    p_ev = sub.add_parser("evaluate-detections")
    p_ev.add_argument("--telemetry", type=Path, required=True)
    p_ev.add_argument("--rules", type=Path, required=True)
    p_ev.add_argument("--out", type=Path, required=True)

    args = ap.parse_args(argv)

    if args.cmd == "list-scenarios":
        print(json.dumps({k: v["description"] for k, v in SCENARIOS.items()}, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "generate":
        targets = list(SCENARIOS) if args.scenario == "all" else [args.scenario]
        manifests = []
        for sid in targets:
            dest = args.out / sid if args.scenario == "all" else args.out
            manifests.append(generate_scenario(sid, dest))
        print(json.dumps({"status": "OK", "generated": [m["scenario_id"] for m in manifests]}, ensure_ascii=False))
        return 0

    if args.cmd == "evaluate-detections":
        res = evaluate_detections(args.telemetry, args.rules)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "OK", "summary": res["summary"], "out": str(args.out)}, ensure_ascii=False))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
