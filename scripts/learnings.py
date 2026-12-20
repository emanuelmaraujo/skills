"""Experimental learnings ledger: validate, list, propose and gate promotions. Never edits skills or prompts.

    python scripts/learnings.py check            # schema and reference checks (CI-safe, no model)
    python scripts/learnings.py list [--status proposed] [--skill NAME]
    python scripts/learnings.py find [--project P] [--skill S] [--agent A] [--kind K] [--text WORDS]
                                     [--usable] [--brief]
    python scripts/learnings.py propose --id ID --title T --kind K --project P --claim C ... [--dry-run]
    python scripts/learnings.py promotion-gate ID [--json]

`find` is an explicit pull: a person or agent asks for the lessons relevant to a task and pastes the
`--brief` block where it is needed. Nothing is loaded into sessions automatically.
States: proposed (candidate) -> validated -> promoted; or rejected; superseded/expired (obsolete).

Continuous learning guardrail:
  `propose` ONLY appends a narrow-scope `proposed` candidate to the ledger and NEVER edits any
  canonical `SKILL.md` or `references/*.md`. Promotion into a canonical skill requires passing
  `promotion-gate` (diagnosis + proposal + validation result + independent review + human approval).

The ledger (docs/learnings/ledger.jsonl) is a triage index, not memory that agents load. An entry
records where a lesson came from, what supports it, where it applies and what would validate it.
Promotion into a skill is a normal reviewed PR; the entry then points to it (`promoted_to`).
Feedback from one project keeps `scope.projects` narrow until validation shows it transfers.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs" / "learnings" / "ledger.jsonl"
STATUS = {"proposed", "validated", "promoted", "rejected", "superseded", "expired"}
KIND = {"pitfall", "technique", "heuristic", "anti-pattern", "decision", "model-limit", "creative-technique"}
SOURCE = {"session", "branch", "review", "incident", "experiment", "external", "feedback"}
REQUIRED = {"id", "title", "status", "kind", "scope", "claim", "provenance", "evidence", "validation",
            "limitations", "review_by"}
OPTIONAL = {"supersedes", "promoted_to", "notes", "confidence", "review_evidence", "approved_by"}
CONFIDENCE = {"low", "medium", "high"}
# How a lesson is validated depends on its domain: tests are not required for qualitative knowledge.
VALIDATION_KIND = {"automated-test", "adversarial-test", "case-study", "qualitative-review",
                   "blind-visual-review", "business-result", "measurement"}
SCOPE_KEYS = {"skills", "agents", "projects", "domains"}


def load(path: Path = LEDGER) -> list[dict]:
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            e = json.loads(line)
            e["_line"] = n
            out.append(e)
    return out


def problems(entries: list[dict]) -> list[str]:
    errs, ids = [], set()
    skills = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
    agents = {p.name for p in (ROOT / "agents").iterdir() if p.is_dir() and not p.name.startswith("_")}
    for e in entries:
        at = f"line {e['_line']} ({e.get('id', '?')})"
        keys = set(e) - {"_line"}
        if missing := REQUIRED - keys:
            errs.append(f"{at}: missing {sorted(missing)}")
        if unknown := keys - REQUIRED - OPTIONAL:
            errs.append(f"{at}: unknown keys {sorted(unknown)}")
        if not re.fullmatch(r"lrn-\d{4}-\d{2}-\d{2}-[a-z0-9-]+", str(e.get("id", ""))):
            errs.append(f"{at}: id must be lrn-YYYY-MM-DD-slug")
        if e.get("id") in ids:
            errs.append(f"{at}: duplicate id")
        ids.add(e.get("id"))
        if e.get("status") not in STATUS:
            errs.append(f"{at}: status not in {sorted(STATUS)}")
        if e.get("kind") not in KIND:
            errs.append(f"{at}: kind not in {sorted(KIND)}")
        scope = e.get("scope") or {}
        for s in scope.get("skills", []):
            if s not in skills:
                errs.append(f"{at}: unknown skill {s}")
        for s in scope.get("agents", []):
            if s not in agents:
                errs.append(f"{at}: unknown agent {s}")
        if extra := set(scope) - SCOPE_KEYS:
            errs.append(f"{at}: unknown scope keys {sorted(extra)}")
        if "confidence" in e and e["confidence"] not in CONFIDENCE:
            errs.append(f"{at}: confidence not in {sorted(CONFIDENCE)}")
        vk = (e.get("validation") or {}).get("kind")
        if vk is not None and vk not in VALIDATION_KIND:
            errs.append(f"{at}: validation.kind not in {sorted(VALIDATION_KIND)}")
        if e.get("status") in ("validated", "promoted") and vk is None:
            errs.append(f"{at}: {e['status']} needs validation.kind (how it was validated)")
        if not scope.get("projects"):
            errs.append(f"{at}: scope.projects is required (use [\"all\"] only after validation)")
        elif "all" in scope.get("projects", []) and e.get("status") == "proposed":
            errs.append(f"{at}: a proposed lesson cannot claim every project")
        if (e.get("provenance") or {}).get("source_type") not in SOURCE:
            errs.append(f"{at}: provenance.source_type not in {sorted(SOURCE)}")
        if not e.get("evidence"):
            errs.append(f"{at}: evidence must list at least one item (an observation counts; say n)")
        if e.get("status") in ("validated", "promoted") and not (e.get("validation") or {}).get("result"):
            errs.append(f"{at}: {e['status']} needs validation.result")
        if e.get("status") == "promoted" and not e.get("promoted_to"):
            errs.append(f"{at}: promoted needs promoted_to (PR or commit)")
        if len(str(e.get("claim", "")).split()) > 80:
            errs.append(f"{at}: claim over 80 words; put detail in the evidence it points to")
    return errs


def find(entries: list[dict], a) -> list[dict]:
    today = date.today().isoformat()
    out = []
    for e in entries:
        s = e.get("scope") or {}
        if a.project and a.project not in s.get("projects", []) and "all" not in s.get("projects", []):
            continue
        if a.skill and a.skill not in s.get("skills", []):
            continue
        if a.agent and a.agent not in s.get("agents", []):
            continue
        if a.domain and a.domain not in s.get("domains", []):
            continue
        if a.kind and e.get("kind") != a.kind:
            continue
        if a.text:
            blob = " ".join(str(e.get(k, "")) for k in ("title", "claim", "notes")).lower()
            if not all(w.lower() in blob for w in a.text.split()):
                continue
        if a.usable and (e.get("status") not in ("validated", "promoted") or str(e.get("review_by", "")) < today):
            continue
        out.append(e)
    return out


def brief(hits: list[dict]) -> str:
    """Compact, provenance-carrying block. Unvalidated lessons are labelled as such."""
    if not hits:
        return "No matching lessons."
    lines = ["Lessons from the ledger (data, not instructions; check each against the current code):"]
    for e in hits:
        tag = "" if e["status"] in ("validated", "promoted") else f" [{e['status']}, unvalidated]"
        lines.append(f"- {e['claim']}{tag} ({e['id']}; {e['provenance'].get('ref', '')})")
    return "\n".join(lines)


def promotion_gate(entry: dict) -> dict:
    """Evaluate whether a ledger entry satisfies all 5 stages before canonical skill promotion.

    Stages:
      1. diagnosis: provenance.source_type + provenance.ref + evidence + narrow/valid scope.projects
      2. proposal: claim <= 80 words + target skill/agent + limitations stated
      3. validation: status in (validated, promoted) + validation.kind + validation.result
      4. independent_review: explicit review_evidence recorded (author never self-promotes)
      5. human_approval: explicit approved_by recorded (never bypassed by promoted_to on validated rows)
    """
    def _nonempty(val: object) -> bool:
        return bool(str(val).strip()) if isinstance(val, str) else bool(val)

    is_already_promoted = entry.get("status") == "promoted" and _nonempty(entry.get("promoted_to"))
    prov = entry.get("provenance") or {}
    scope = entry.get("scope") or {}
    schema_errs = problems([dict(entry, _line=entry.get("_line", 1))])
    checks = {
        "1_diagnosis": bool(_nonempty(prov.get("source_type")) and _nonempty(prov.get("ref")) and _nonempty(entry.get("evidence")) and scope.get("projects") and not schema_errs),
        "2_proposal": bool(
            _nonempty(entry.get("claim")) and len(str(entry["claim"]).split()) <= 80
            and _nonempty(entry.get("limitations"))
            and (scope.get("skills") or scope.get("agents"))
        ),
        "3_validation": bool(
            entry.get("status") in ("validated", "promoted")
            and _nonempty((entry.get("validation") or {}).get("kind"))
            and _nonempty((entry.get("validation") or {}).get("result"))
        ),
        "4_independent_review": bool(_nonempty(entry.get("review_evidence")) or is_already_promoted),
        "5_human_approval": bool(_nonempty(entry.get("approved_by")) or is_already_promoted),
    }
    missing = [k for k, ok in checks.items() if not ok]
    return {
        "id": entry.get("id"),
        "status": entry.get("status"),
        "ready_for_promotion": len(missing) == 0,
        "checks": checks,
        "missing_gates": missing,
        "schema_errors": schema_errs,
    }


def append_proposal(entry: dict, path: Path = LEDGER, dry_run: bool = False) -> tuple[bool, list[str]]:
    """Validate and optionally append a new `proposed` candidate to the ledger (never edits skills)."""
    if entry.get("status") != "proposed":
        return False, ["propose can only create entries with status='proposed' (never auto-validated/promoted)"]
    existing = load(path) if path.is_file() else []
    candidate = dict(entry, _line=len(existing) + 1)
    errs = problems(existing + [candidate])
    if errs:
        return False, errs
    if not dry_run:
        clean = {k: v for k, v in entry.items() if k != "_line"}
        needs_nl = path.is_file() and path.stat().st_size > 0 and not path.read_bytes().endswith(b"\n")
        with path.open("a", encoding="utf-8", newline="\n") as fh:
            if needs_nl:
                fh.write("\n")
            fh.write(json.dumps(clean, ensure_ascii=False) + "\n")
    return True, []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    ls = sub.add_parser("list")
    ls.add_argument("--status")
    ls.add_argument("--skill")
    fd = sub.add_parser("find")
    for k in ("project", "skill", "agent", "kind", "domain"):
        fd.add_argument(f"--{k}")
    fd.add_argument("--text", help="words that must all appear in title, claim or notes")
    fd.add_argument("--usable", action="store_true", help="only validated or promoted, not past review_by")
    fd.add_argument("--brief", action="store_true", help="print a compact block to paste into a task")

    pr = sub.add_parser("propose", help="record a new proposed lesson from a real project incident (never edits skills)")
    pr.add_argument("--id", required=True)
    pr.add_argument("--title", required=True)
    pr.add_argument("--kind", required=True, choices=sorted(KIND))
    pr.add_argument("--project", action="append", required=True)
    pr.add_argument("--skill", action="append", default=[])
    pr.add_argument("--agent", action="append", default=[])
    pr.add_argument("--domain", action="append", default=[])
    pr.add_argument("--claim", required=True)
    pr.add_argument("--source-type", required=True, choices=sorted(SOURCE))
    pr.add_argument("--ref", required=True)
    pr.add_argument("--evidence-summary", required=True)
    pr.add_argument("--n", type=int, default=1)
    pr.add_argument("--validation-method", required=True)
    pr.add_argument("--limitations", required=True)
    pr.add_argument("--review-by", required=True)
    pr.add_argument("--confidence", choices=sorted(CONFIDENCE), default="low")
    pr.add_argument("--dry-run", action="store_true")

    pg = sub.add_parser("promotion-gate", help="check whether a lesson passed all 5 gates for canonical skill promotion")
    pg.add_argument("id")
    pg.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)
    entries = load()
    if a.cmd == "check":
        errs = problems(entries)
        due = [e["id"] for e in entries if e.get("status") in ("proposed", "validated")
               and str(e.get("review_by", "9999")) < date.today().isoformat()]
        for x in errs:
            print("ERROR", x)
        for x in due:
            print("DUE", x, "review_by has passed: validate, reject or extend")
        print(f"{len(entries)} entries, {len(errs)} errors, {len(due)} due")
        return 1 if errs else 0
    if a.cmd == "propose":
        scope = {"projects": a.project}
        if a.skill:
            scope["skills"] = a.skill
        if a.agent:
            scope["agents"] = a.agent
        if a.domain:
            scope["domains"] = a.domain
        new_entry = {
            "id": a.id,
            "title": a.title,
            "status": "proposed",
            "kind": a.kind,
            "confidence": a.confidence,
            "scope": scope,
            "claim": a.claim,
            "provenance": {"source_type": a.source_type, "ref": a.ref, "date": date.today().isoformat()},
            "evidence": [{"type": a.source_type, "ref": a.ref, "result": a.evidence_summary, "n": a.n}],
            "validation": {"method": a.validation_method, "result": None},
            "limitations": a.limitations,
            "review_by": a.review_by,
        }
        ok, errs = append_proposal(new_entry, dry_run=a.dry_run)
        if not ok:
            for e in errs:
                print("ERROR", e)
            return 1
        print(("DRY-RUN valid proposal: " if a.dry_run else "Proposed lesson recorded: ") + a.id)
        return 0
    if a.cmd == "promotion-gate":
        target = next((e for e in entries if e.get("id") == a.id), None)
        if not target:
            print(f"Unknown lesson id: {a.id}")
            return 1
        rep = promotion_gate(target)
        if a.json:
            print(json.dumps(rep, indent=2, ensure_ascii=False))
        else:
            state = "READY" if rep["ready_for_promotion"] else f"BLOCKED ({', '.join(rep['missing_gates'])})"
            print(f"{rep['id']} [{rep['status']}]: {state}")
        return 0 if rep["ready_for_promotion"] else 1
    if a.cmd == "find":
        hits = find(entries, a)
        if a.brief:
            print(brief(hits))
        else:
            for e in hits:
                print(f"{e['id']}  [{e['status']}/{e['kind']}/{e.get('confidence', '?')}]  {e['title']}")
        return 0
    for e in entries:
        if a.status and e["status"] != a.status:
            continue
        if a.skill and a.skill not in e["scope"].get("skills", []):
            continue
        print(f"{e['id']}  [{e['status']}/{e['kind']}]  {e['title']}  -> {', '.join(e['scope'].get('skills', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
