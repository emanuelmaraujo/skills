#!/usr/bin/env python3
"""Advanced OSINT Intelligence, Entity Resolution & Relationship Graph CLI.

Supports three clearly separated OSINT disciplines:
  - general_osint  : public records, provenance, entity resolution, cross-source verification
  - cti            : passive infrastructure pivoting, Diamond Model, shared/historical flags, STIX 2.1
  - forensic_osint : timestamped preservation, SHA-256 capture integrity, anti-doxxing & custody hygiene

Subcommands:
  opsec-check --input <indicators.json>
  enrich      --input <indicators.json> --out <enriched.json> [--live]
  build-graph --input <bundle.json> --out <graph.json> [--svg <graph.svg>] [--stix <bundle.stix.json>]

Safety & OPSEC invariants:
  - Offline by default; `--live` only calls authorized public passive APIs (RDAP, Cloudflare DoH,
    crt.sh CT logs, GitHub/PyPI/npm public metadata) with strict timeouts and zero active scanning.
  - Never queries RFC1918, loopback, link-local, cloud metadata, internal corporate domains
    (.local/.internal/.corp/.lan) or indicators marked `opsec_hold: true` / `sensitivity: "private"`.
  - Standard library + optional NetworkX; no paid API keys required.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import ipaddress
import json
import math
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import networkx as nx  # type: ignore
except ImportError:
    nx = None

INTERNAL_DOMAIN_SUFFIXES = (".local", ".internal", ".corp", ".lan", ".home", ".arpa", ".intranet")
SHARED_INFRA_CUES = (
    "cloudflare", "akamai", "fastly", "cloudfront", "azure front door", "google cloud",
    "amazonaws", "cdn", "shared hosting", "vps pool", "github pages", "vercel", "netlify",
)
ADMIRALTY_SOURCE_SCORE = {"A": 6, "B": 5, "C": 4, "D": 3, "E": 2, "F": 1}
ADMIRALTY_INFO_SCORE = {"1": 6, "2": 5, "3": 4, "4": 3, "5": 2, "6": 1}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def check_opsec_indicator(ind: dict[str, Any]) -> dict[str, Any]:
    """Fail-closed OPSEC gate before any external passive lookup."""
    itype = str(ind.get("type", "")).lower()
    val = str(ind.get("value", "")).strip()
    sensitivity = str(ind.get("sensitivity", "public")).lower()
    opsec_hold = bool(ind.get("opsec_hold", False))
    reasons: list[str] = []

    if opsec_hold or sensitivity in {"private", "confidential", "internal", "restricted"}:
        reasons.append(f"Indicator marked sensitivity={sensitivity!r}/opsec_hold={opsec_hold}; external lookup blocked.")

    if itype in {"ipv4", "ipv6", "ip"}:
        try:
            ip_obj = ipaddress.ip_address(val)
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
                reasons.append(f"IP {val!r} is non-public (private/loopback/link-local/reserved).")
        except ValueError:
            reasons.append(f"Invalid IP format: {val!r}.")

    elif itype in {"domain", "hostname", "url"}:
        host = urllib.parse.urlparse(val).hostname if "://" in val else val
        host = (host or "").lower().rstrip(".")
        if not host or any(host.endswith(suf) for suf in INTERNAL_DOMAIN_SUFFIXES) or "." not in host:
            reasons.append(f"Host {host!r} appears internal/non-routable.")
        if "?" in val and re.search(r"(token|key|secret|auth|session|sig|email)=", val, re.I):
            reasons.append("URL contains query parameters that may leak secrets/PII; sanitize before external query.")

    elif itype in {"sha256", "sha1", "md5", "hash"}:
        if ind.get("internal_corporate_artifact") or ind.get("do_not_upload"):
            reasons.append("Private corporate artifact hash must not be queried on public malware portals (OPSEC).")

    elif itype in {"person", "email_personal", "phone", "cpf", "ssn"}:
        reasons.append(f"Personal sensitive identifier type {itype!r} is blocked from automated external lookup (anti-doxxing).")

    allowed = len(reasons) == 0
    return {
        "indicator": val,
        "type": itype,
        "opsec_status": "ALLOWED_PASSIVE" if allowed else "BLOCKED_OPSEC",
        "reasons": reasons,
    }


def _http_get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 8) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "skills-osint-graph/1.0 (passive-authorized)", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read(262144)
        digest = hashlib.sha256(raw).hexdigest()
        return {
            "url": url,
            "http_status": resp.status,
            "fetched_utc": utc_now(),
            "response_sha256": digest,
            "data": json.loads(raw.decode("utf-8", errors="replace")),
        }


def enrich_indicators(payload: dict[str, Any], live: bool = False) -> dict[str, Any]:
    """OPSEC-gated passive enrichment with custody hashes (offline simulation unless --live)."""
    results = []
    for ind in payload.get("indicators") or []:
        gate = check_opsec_indicator(ind)
        entry: dict[str, Any] = {**gate, "discipline": ind.get("discipline", "cti"), "records": []}
        if gate["opsec_status"] != "ALLOWED_PASSIVE":
            results.append(entry)
            continue
        if not live:
            entry["mode"] = "offline_opsec_verified"
            entry["records"].append({
                "source": "offline_dry_run",
                "note": "Passed OPSEC gate; rerun with --live to query RDAP/DoH/crt.sh/public package APIs.",
            })
            results.append(entry)
            continue

        itype = gate["type"]
        val = gate["indicator"]
        entry["mode"] = "live_passive"
        try:
            if itype in {"ipv4", "ipv6", "ip"}:
                res = _http_get_json(f"https://rdap.org/ip/{urllib.parse.quote(val)}")
                d = res["data"]
                entry["records"].append({
                    "source": "rdap.org", "primary": True, "fetched_utc": res["fetched_utc"],
                    "response_sha256": res["response_sha256"],
                    "summary": {"name": d.get("name"), "country": d.get("country"), "handle": d.get("handle")},
                })
            elif itype in {"domain", "hostname"}:
                doh = _http_get_json(
                    f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(val)}&type=A",
                    headers={"Accept": "application/dns-json"},
                )
                entry["records"].append({
                    "source": "cloudflare-doh", "primary": True, "fetched_utc": doh["fetched_utc"],
                    "response_sha256": doh["response_sha256"],
                    "answers": [a.get("data") for a in (doh["data"].get("Answer") or [])],
                })
                ct = _http_get_json(f"https://crt.sh/?q={urllib.parse.quote(val)}&output=json", timeout=10)
                certs = ct["data"] if isinstance(ct["data"], list) else []
                entry["records"].append({
                    "source": "crt.sh", "primary": True, "fetched_utc": ct["fetched_utc"],
                    "response_sha256": ct["response_sha256"],
                    "cert_count": len(certs),
                    "recent_issuers": sorted({str(c.get("issuer_name", ""))[:80] for c in certs[:15]}),
                })
            elif itype == "github_repo":
                gh = _http_get_json(f"https://api.github.com/repos/{val}")
                d = gh["data"]
                entry["records"].append({
                    "source": "github-api", "primary": True, "fetched_utc": gh["fetched_utc"],
                    "response_sha256": gh["response_sha256"],
                    "summary": {
                        "full_name": d.get("full_name"), "created_at": d.get("created_at"),
                        "pushed_at": d.get("pushed_at"), "stars": d.get("stargazers_count"),
                        "fork": d.get("fork"), "license": (d.get("license") or {}).get("spdx_id"),
                    },
                })
            elif itype == "pypi_package":
                py = _http_get_json(f"https://pypi.org/pypi/{urllib.parse.quote(val)}/json")
                info = py["data"].get("info") or {}
                entry["records"].append({
                    "source": "pypi-json", "primary": True, "fetched_utc": py["fetched_utc"],
                    "response_sha256": py["response_sha256"],
                    "summary": {"name": info.get("name"), "version": info.get("version"), "author": info.get("author")},
                })
            elif itype == "npm_package":
                np = _http_get_json(f"https://registry.npmjs.org/{urllib.parse.quote(val)}")
                d = np["data"]
                entry["records"].append({
                    "source": "npm-registry", "primary": True, "fetched_utc": np["fetched_utc"],
                    "response_sha256": np["response_sha256"],
                    "summary": {"name": d.get("name"), "latest": (d.get("dist-tags") or {}).get("latest")},
                })
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            entry["records"].append({"source": "live_lookup_error", "error": str(exc)[:200]})
        results.append(entry)

    return {"schema_version": 1, "checked_utc": utc_now(), "live": live, "results": results}


def _parse_admiralty(code: str) -> tuple[int, int]:
    m = re.match(r"^([A-F])([1-6])$", str(code or "F6").strip().upper())
    if not m:
        return (1, 1)
    return (ADMIRALTY_SOURCE_SCORE[m.group(1)], ADMIRALTY_INFO_SCORE[m.group(2)])


def build_osint_graph(bundle: dict[str, Any]) -> dict[str, Any]:
    """Entity resolution, circular-reporting detection, chronology, contradictions & relationship graph."""
    raw_entities = bundle.get("entities") or []
    raw_relations = bundle.get("relations") or []
    raw_claims = bundle.get("claims") or []

    # 1. Entity resolution: map aliases -> canonical entity ID
    alias_map: dict[str, str] = {}
    canonical: dict[str, dict[str, Any]] = {}
    resolved_merges: list[dict[str, Any]] = []

    for ent in raw_entities:
        eid = str(ent["id"])
        aliases = [str(a).strip().lower() for a in (ent.get("aliases") or []) if str(a).strip()]
        norm_val = str(ent.get("value", eid)).strip().lower()
        existing = alias_map.get(norm_val) or next((alias_map[a] for a in aliases if a in alias_map), None)
        if existing and existing != eid:
            # Merge into existing canonical entity
            target = canonical[existing]
            merged_aliases = sorted(set(target.get("aliases", [])) | set(aliases) | {norm_val, eid.lower()})
            target["aliases"] = merged_aliases
            target["merged_ids"] = sorted(set(target.get("merged_ids", [])) | {eid})
            alias_map[eid.lower()] = existing
            alias_map[norm_val] = existing
            for a in aliases:
                alias_map[a] = existing
            resolved_merges.append({"merged_id": eid, "into_canonical_id": existing, "matched_on": norm_val})
        else:
            canonical[eid] = {
                "id": eid,
                "type": ent.get("type", "entity"),
                "value": ent.get("value", eid),
                "discipline": ent.get("discipline", "general_osint"),
                "aliases": sorted(set(aliases)),
                "merged_ids": [],
                "shared_infrastructure": False,
                "attributes": ent.get("attributes") or {},
            }
            alias_map[eid.lower()] = eid
            alias_map[norm_val] = eid
            for a in aliases:
                alias_map[a] = eid

    # Flag shared/CDN/historical infrastructure
    shared_flags: list[dict[str, str]] = []
    for eid, ent in canonical.items():
        blob = json.dumps(ent, ensure_ascii=False).lower()
        if any(cue in blob for cue in SHARED_INFRA_CUES) or ent["attributes"].get("shared_infra"):
            ent["shared_infrastructure"] = True
            shared_flags.append({"entity_id": eid, "value": str(ent["value"]), "warning": "Shared/cloud/CDN infrastructure; high false-positive risk for blocking or attribution."})

    # 2. Rewrite relations onto canonical entity IDs and build NetworkX/adjacency graph
    edges: list[dict[str, Any]] = []
    adjacency: dict[str, set[str]] = {eid: set() for eid in canonical}
    for rel in raw_relations:
        src = alias_map.get(str(rel["source"]).strip().lower(), str(rel["source"]))
        dst = alias_map.get(str(rel["target"]).strip().lower(), str(rel["target"]))
        edge = {
            "source": src,
            "target": dst,
            "relation": rel.get("relation", "related_to"),
            "timestamp_utc": rel.get("timestamp_utc"),
            "admiralty": rel.get("admiralty", "F6"),
            "source_ref": rel.get("source_ref", ""),
            "confidence": rel.get("confidence", "low"),
        }
        edges.append(edge)
        adjacency.setdefault(src, set()).add(dst)
        adjacency.setdefault(dst, set()).add(src)

    # Graph analytics (degree centrality & connected components via NetworkX or BFS fallback)
    if nx is not None:
        g = nx.Graph()
        for eid, ent in canonical.items():
            g.add_node(eid, **ent)
        for e in edges:
            g.add_edge(e["source"], e["target"], relation=e["relation"])
        components = [sorted(list(c)) for c in nx.connected_components(g)]
        centrality = {n: round(v, 3) for n, v in nx.degree_centrality(g).items()}
    else:
        seen: set[str] = set()
        components = []
        for n in adjacency:
            if n in seen:
                continue
            comp, stack = [], [n]
            while stack:
                cur = stack.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                comp.append(cur)
                stack.extend(adjacency.get(cur, set()) - seen)
            components.append(sorted(comp))
        denom = max(1, len(adjacency) - 1)
        centrality = {n: round(len(nbrs) / denom, 3) for n, nbrs in adjacency.items()}

    # 3. Circular reporting & contradiction analysis across claims
    root_origin_map: dict[str, list[str]] = {}
    claim_stance: dict[str, dict[str, list[str]]] = {}
    evaluated_claims: list[dict[str, Any]] = []

    for cl in raw_claims:
        cid = str(cl.get("id", f"CL-{len(evaluated_claims)+1}"))
        root = str(cl.get("primary_origin") or cl.get("source_id") or cid).strip().lower()
        root_origin_map.setdefault(root, []).append(cid)
        topic = str(cl.get("topic") or cl.get("entity_id") or "general").strip().lower()
        stance = str(cl.get("stance", "neutral")).strip().lower()
        claim_stance.setdefault(topic, {}).setdefault(stance, []).append(cid)
        s_score, i_score = _parse_admiralty(cl.get("admiralty", "F6"))
        evaluated_claims.append({
            **cl,
            "id": cid,
            "admiralty_numeric": s_score + i_score,
            "independent_primary": bool(cl.get("primary", False)),
        })

    circular_alerts = [
        {
            "primary_origin": origin,
            "echoing_claim_ids": cids,
            "independent_source_count": 1,
            "warning": f"{len(cids)} reports echo the same origin ({origin}); count as 1 independent source, not {len(cids)}.",
        }
        for origin, cids in sorted(root_origin_map.items())
        if len(cids) >= 2
    ]

    contradictions = []
    for topic, stances in sorted(claim_stance.items()):
        if "supports" in stances and "contradicts" in stances:
            contradictions.append({
                "topic": topic,
                "supporting_claims": stances["supports"],
                "contradicting_claims": stances["contradicts"],
                "resolution_rule": "Preserve conflict; prefer primary dated sources (Admiralty A/B) or mark inconclusive.",
            })

    # 4. Chronology reconstruction (sorted UTC timeline from relations + claims)
    chronology = []
    for e in edges:
        if e.get("timestamp_utc"):
            chronology.append({
                "timestamp_utc": e["timestamp_utc"],
                "kind": "relation",
                "summary": f"{e['source']} -[{e['relation']}]-> {e['target']}",
                "admiralty": e["admiralty"],
                "source_ref": e["source_ref"],
            })
    for cl in evaluated_claims:
        if cl.get("timestamp_utc"):
            chronology.append({
                "timestamp_utc": cl["timestamp_utc"],
                "kind": "claim",
                "summary": f"[{cl['id']}] {cl.get('statement', '')}",
                "admiralty": cl.get("admiralty", "F6"),
                "source_ref": cl.get("source_id", ""),
            })
    chronology.sort(key=lambda x: str(x["timestamp_utc"]))

    top_hubs = sorted(centrality.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    return {
        "schema_version": 1,
        "case_id": bundle.get("case_id", "OSINT-CASE"),
        "generated_utc": utc_now(),
        "disciplines_present": sorted({e["discipline"] for e in canonical.values()}),
        "stats": {
            "raw_entities": len(raw_entities),
            "canonical_entities": len(canonical),
            "resolved_merges": len(resolved_merges),
            "relations": len(edges),
            "connected_components": len(components),
            "circular_reporting_alerts": len(circular_alerts),
            "contradictions": len(contradictions),
            "shared_infra_warnings": len(shared_flags),
        },
        "entities": list(canonical.values()),
        "resolved_merges": resolved_merges,
        "relations": edges,
        "components": components,
        "top_hubs": [{"entity_id": k, "degree_centrality": v} for k, v in top_hubs],
        "shared_infrastructure_warnings": shared_flags,
        "circular_reporting_alerts": circular_alerts,
        "contradictions": contradictions,
        "chronology": chronology,
    }


def export_stix_bundle(graph: dict[str, Any]) -> dict[str, Any]:
    """Export analytical OSINT entities & relations to a valid OASIS STIX 2.1 bundle."""
    now = utc_now()
    stix_objects: list[dict[str, Any]] = []
    id_map: dict[str, str] = {}

    type_to_stix = {
        "ipv4": "infrastructure",
        "domain": "infrastructure",
        "asn": "infrastructure",
        "certificate": "infrastructure",
        "malware": "malware",
        "campaign": "campaign",
        "threat_actor": "threat-actor",
        "organization": "identity",
        "repository": "infrastructure",
        "package": "infrastructure",
    }

    for ent in graph.get("entities") or []:
        stype = type_to_stix.get(str(ent.get("type", "")).lower(), "identity")
        h = hashlib.sha256(f"{stype}:{ent['id']}:{ent['value']}".encode("utf-8")).hexdigest()
        uuid_v4_like = f"{h[0:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}"
        sid = f"{stype}--{uuid_v4_like}"
        id_map[ent["id"]] = sid
        obj: dict[str, Any] = {
            "type": stype,
            "spec_version": "2.1",
            "id": sid,
            "created": now,
            "modified": now,
            "name": str(ent.get("value") or ent["id"]),
            "labels": [ent.get("discipline", "cti")] + (["shared-infrastructure"] if ent.get("shared_infrastructure") else []),
        }
        if stype == "malware":
            obj["is_family"] = False
        elif stype == "identity":
            obj["identity_class"] = "organization"
        stix_objects.append(obj)

    for rel in graph.get("relations") or []:
        s_ref = id_map.get(rel["source"])
        t_ref = id_map.get(rel["target"])
        if not s_ref or not t_ref:
            continue
        h = hashlib.sha256(f"{s_ref}:{rel['relation']}:{t_ref}".encode("utf-8")).hexdigest()
        rid = f"relationship--{h[0:8]}-{h[8:12]}-4{h[13:16]}-a{h[17:20]}-{h[20:32]}"
        stix_objects.append({
            "type": "relationship",
            "spec_version": "2.1",
            "id": rid,
            "created": now,
            "modified": now,
            "relationship_type": re.sub(r"[^a-z0-9-]", "-", str(rel["relation"]).lower()),
            "source_ref": s_ref,
            "target_ref": t_ref,
            "description": f"Admiralty={rel.get('admiralty', 'F6')} source={rel.get('source_ref', '')}",
        })

    bh = hashlib.sha256(json.dumps(graph.get("case_id", "osint")).encode("utf-8")).hexdigest()
    return {
        "type": "bundle",
        "id": f"bundle--{bh[0:8]}-{bh[8:12]}-4{bh[13:16]}-a{bh[17:20]}-{bh[20:32]}",
        "objects": stix_objects,
    }


def render_svg_graph(graph: dict[str, Any]) -> str:
    """Render a crisp, dark-slate editorial SVG visualization of the OSINT entity graph."""
    entities = graph.get("entities") or []
    relations = graph.get("relations") or []
    w, h = 960, 560
    cx, cy, rad = w / 2, h / 2 + 12, min(w, h) * 0.34
    palette = {
        "ipv4": "#38bdf8", "domain": "#38bdf8", "asn": "#818cf8", "certificate": "#a78bfa",
        "repository": "#34d399", "package": "#34d399", "campaign": "#f97316",
        "threat_actor": "#ef4444", "organization": "#fbbf24",
    }
    pos: dict[str, tuple[float, float]] = {}
    n = max(1, len(entities))
    for i, ent in enumerate(entities):
        angle = (2 * math.pi * i / n) - math.pi / 2
        pos[ent["id"]] = (cx + rad * math.cos(angle), cy + rad * math.sin(angle))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<rect width="100%" height="100%" fill="#0f172a" rx="12"/>',
        f'<text x="28" y="38" fill="#f8fafc" font-family="Segoe UI,Arial,sans-serif" font-size="18" font-weight="700">OSINT Entity Graph — {html.escape(str(graph.get("case_id", "")))}</text>',
        f'<text x="28" y="58" fill="#94a3b8" font-family="Segoe UI,Arial,sans-serif" font-size="12">Entities: {len(entities)} · Relations: {len(relations)} · Circular alerts: {graph["stats"]["circular_reporting_alerts"]} · Contradictions: {graph["stats"]["contradictions"]}</text>',
    ]
    for rel in relations:
        if rel["source"] in pos and rel["target"] in pos:
            x1, y1 = pos[rel["source"]]
            x2, y2 = pos[rel["target"]]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#475569" stroke-width="1.6"/>')
            lbl = html.escape(f"{rel['relation']} ({rel.get('admiralty', '')})")
            parts.append(f'<text x="{mx:.1f}" y="{my - 4:.1f}" fill="#cbd5e1" font-family="Segoe UI,Arial,sans-serif" font-size="10" text-anchor="middle">{lbl}</text>')

    for ent in entities:
        x, y = pos[ent["id"]]
        color = "#f59e0b" if ent.get("shared_infrastructure") else palette.get(str(ent.get("type", "")).lower(), "#94a3b8")
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="18" fill="#1e293b" stroke="{color}" stroke-width="2.5"/>')
        short_val = html.escape(str(ent.get("value", ent["id"]))[:26])
        etype = html.escape(str(ent.get("type", "")))
        parts.append(f'<text x="{x:.1f}" y="{y + 32:.1f}" fill="#f1f5f9" font-family="Segoe UI,Arial,sans-serif" font-size="11" font-weight="600" text-anchor="middle">{short_val}</text>')
        parts.append(f'<text x="{x:.1f}" y="{y + 45:.1f}" fill="#94a3b8" font-family="Segoe UI,Arial,sans-serif" font-size="9" text-anchor="middle">{etype}</text>')

    parts.append("</svg>\n")
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_op = sub.add_parser("opsec-check")
    p_op.add_argument("--input", type=Path, required=True)

    p_en = sub.add_parser("enrich")
    p_en.add_argument("--input", type=Path, required=True)
    p_en.add_argument("--out", type=Path, required=True)
    p_en.add_argument("--live", action="store_true", help="Query authorized public passive APIs (RDAP/DoH/crt.sh/GitHub/PyPI/npm)")

    p_gr = sub.add_parser("build-graph")
    p_gr.add_argument("--input", type=Path, required=True)
    p_gr.add_argument("--out", type=Path, required=True)
    p_gr.add_argument("--svg", type=Path)
    p_gr.add_argument("--stix", type=Path)

    args = ap.parse_args(argv)

    if args.cmd == "opsec-check":
        payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
        checks = [check_opsec_indicator(ind) for ind in (payload.get("indicators") or [])]
        blocked = sum(1 for c in checks if c["opsec_status"] != "ALLOWED_PASSIVE")
        print(json.dumps({"schema_version": 1, "checked": len(checks), "blocked": blocked, "results": checks}, ensure_ascii=False, indent=2))
        return 0 if blocked == 0 else 2

    if args.cmd == "enrich":
        payload = json.loads(args.input.read_text(encoding="utf-8-sig"))
        res = enrich_indicators(payload, live=args.live)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "OK", "live": args.live, "count": len(res["results"]), "out": str(args.out)}))
        return 0

    if args.cmd == "build-graph":
        bundle = json.loads(args.input.read_text(encoding="utf-8-sig"))
        graph = build_osint_graph(bundle)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.svg:
            args.svg.parent.mkdir(parents=True, exist_ok=True)
            args.svg.write_text(render_svg_graph(graph), encoding="utf-8")
        if args.stix:
            args.stix.parent.mkdir(parents=True, exist_ok=True)
            args.stix.write_text(json.dumps(export_stix_bundle(graph), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "OK", "stats": graph["stats"], "out": str(args.out)}))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
