#!/usr/bin/env python3
"""Declarative multi-skill workflows with compaction-resilient state and evidence gates.

  python scripts/workflows.py validate
  python scripts/workflows.py list [--json]
  python scripts/workflows.py init --workflow ID --tier TIER --goal TEXT [--surface MODE] [--task-id ID] [--workspace DIR]
  python scripts/workflows.py resume [--workspace DIR] [--task-id ID] [--json]
  python scripts/workflows.py record-skill SKILL [--workspace DIR] [--task-id ID]
  python scripts/workflows.py record-ref SKILL/REF.md [--workspace DIR] [--task-id ID]
  python scripts/workflows.py record-decision --decision TEXT --owner SKILL [--verified-by TEXT] [--workspace DIR]
  python scripts/workflows.py stage STAGE_ID --status pending|in_progress|done|skipped|blocked [--evidence PATH ...] [--reason TEXT] [--workspace DIR]
  python scripts/workflows.py record-review --agent NAME --status done|blocked --verdict VERDICT [--evidence PATH] [--reason TEXT] [--workspace DIR]
  python scripts/workflows.py checkpoint --note TEXT [--platform NAME] [--workspace DIR]
  python scripts/workflows.py verify [--workspace DIR] [--task-id ID] [--log EVENT_LOG.jsonl] [--json]
  python scripts/workflows.py hook-template --platform claude|antigravity|codex|gemini

Standard library only; no network access. State is stored per task inside the
target workspace under `.skills-workflow/` so it survives context compaction,
session restarts, subagent delegation, and AI provider switches.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = ROOT / "workflows"
SKILLS_DIR = ROOT / "skills"
AGENTS_DIR = ROOT / "agents"
STATE_DIRNAME = ".skills-workflow"
ACTIVE_PTR = "active-task.txt"
ACTIVE_MD = "ACTIVE.md"

VALID_STAGE_STATUSES = ("pending", "in_progress", "done", "skipped", "blocked")
VALID_REVIEW_VERDICTS = ("APPROVE", "APPROVE_WITH_NOTES", "GO", "BLOCK", "NO-GO", "REJECT", "BLOCKED")
APPROVING_VERDICTS = {"APPROVE", "APPROVE_WITH_NOTES", "GO"}

REF_READ_RE = re.compile(r"skills(?:\\\\|/|\\)+([a-z0-9-]+)(?:\\\\|/|\\)+references(?:\\\\|/|\\)+([A-Za-z0-9_.-]+\.md)")
SKILL_READ_RE = re.compile(r"skills(?:\\\\|/|\\)+([a-z0-9-]+)(?:\\\\|/|\\)+SKILL\.md")
SKILL_TOOL_RE = re.compile(r'"name":\s*"Skill",\s*"input":\s*\{\s*"skill":\s*"([a-z0-9:-]+)"')


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s[:40] or "task").strip("-")


def git_rev(workspace: Path) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(workspace), "rev-parse", "--short=10", "HEAD"],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


_FP_IGNORE_PREFIXES = (".skills-workflow/", ".claude/", ".ai/", "qa/")
_FP_IGNORE_SUFFIXES = (".log", ".png", ".jpg", ".jpeg", ".webp")


def workspace_fingerprint(workspace: Path, ignore_paths: set[str] | None = None) -> str | None:
    """Hash HEAD + uncommitted tracked diff + relevant untracked files so approvals expire on dirty edits."""
    rev = git_rev(workspace)
    if not rev:
        return None
    ws = workspace.resolve()
    ignored = {p.replace("\\", "/").lstrip("./") for p in (ignore_paths or set()) if p}
    h = hashlib.sha256()
    h.update(f"HEAD:{rev}\n".encode("utf-8"))
    try:
        diff = subprocess.run(["git", "-C", str(ws), "diff", "--no-ext-diff", "HEAD"],
                              capture_output=True, timeout=10)
        if diff.returncode == 0:
            h.update(b"DIFF:\n")
            h.update(diff.stdout)
        untracked = subprocess.run(["git", "-C", str(ws), "ls-files", "--others", "--exclude-standard"],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10)
        if untracked.returncode == 0:
            for rel in sorted(untracked.stdout.splitlines()):
                norm = rel.replace("\\", "/").lstrip("./")
                if not norm or norm in ignored:
                    continue
                if norm.startswith(_FP_IGNORE_PREFIXES) or norm.lower().endswith(_FP_IGNORE_SUFFIXES):
                    continue
                fp = (ws / norm).resolve()
                if fp.is_relative_to(ws) and fp.is_file():
                    h.update(f"UNTRACKED:{norm}\n".encode("utf-8"))
                    h.update(fp.read_bytes())
    except (OSError, subprocess.TimeoutExpired):
        return None
    return h.hexdigest()[:16]


def load_manifests() -> dict[str, dict]:
    manifests = {}
    if not WORKFLOWS_DIR.is_dir():
        return manifests
    for f in sorted(WORKFLOWS_DIR.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        manifests[data["id"]] = data
    return manifests


def known_skills() -> set[str]:
    return {p.parent.name for p in SKILLS_DIR.glob("*/SKILL.md")}


def known_agents() -> set[str]:
    return {p.parent.name for p in AGENTS_DIR.glob("*/AGENT.md") if not p.parent.name.startswith("_")}


def validate_manifests() -> list[str]:
    errors: list[str] = []
    if not WORKFLOWS_DIR.is_dir():
        return ["workflows/ directory does not exist"]
    skills_set = known_skills()
    agents_set = known_agents()
    files = sorted(WORKFLOWS_DIR.glob("*.json"))
    if not files:
        return ["no workflow manifests found in workflows/"]
    for f in files:
        try:
            m = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.append(f"{f.name}: invalid JSON ({exc})")
            continue
        wid = m.get("id")
        if m.get("schema_version") != 1:
            errors.append(f"{f.name}: schema_version must be 1")
        if wid != f.stem:
            errors.append(f"{f.name}: id {wid!r} must match filename stem {f.stem!r}")
        stages = m.get("stages") or []
        stage_ids = [s.get("id") for s in stages]
        if len(stage_ids) != len(set(stage_ids)):
            errors.append(f"{f.name}: duplicate stage ids")
        stage_map = {s["id"]: s for s in stages if "id" in s}

        for tid, tier in (m.get("tiers") or {}).items():
            for sid in tier.get("required_stages") or []:
                if sid not in stage_map:
                    errors.append(f"{f.name}: tier {tid} references unknown stage {sid!r}")
            for key in ("reviewer_agent", "secondary_reviewer_agent"):
                ag = tier.get(key)
                if ag and ag not in agents_set:
                    errors.append(f"{f.name}: tier {tid} references unknown agent {ag!r}")

        for sm_name, sm in (m.get("surface_modes") or {}).items():
            builder = sm.get("default_builder")
            if builder and builder not in skills_set:
                errors.append(f"{f.name}: surface_mode {sm_name} references unknown skill {builder!r}")
            for cs in sm.get("companion_skills") or []:
                if cs not in skills_set:
                    errors.append(f"{f.name}: surface_mode {sm_name} companion skill {cs!r} unknown")

        for s in stages:
            sid = s.get("id", "<missing>")
            for dep in s.get("depends_on") or []:
                if dep not in stage_map:
                    errors.append(f"{f.name}: stage {sid} depends_on unknown stage {dep!r}")
            for tname, tdeps in (s.get("depends_on_by_tier") or {}).items():
                for dep in tdeps:
                    if dep not in stage_map:
                        errors.append(f"{f.name}: stage {sid} depends_on_by_tier[{tname}] unknown {dep!r}")
            for sk in (s.get("owner_skills") or []) + (s.get("companion_skills") or []):
                if sk not in skills_set:
                    errors.append(f"{f.name}: stage {sid} references unknown skill {sk!r}")
            for sm_skills in (s.get("owner_skills_by_surface") or {}).values():
                for sk in sm_skills:
                    if sk not in skills_set:
                        errors.append(f"{f.name}: stage {sid} owner_skills_by_surface unknown skill {sk!r}")
            ag = s.get("reviewer_agent")
            if ag and ag not in agents_set:
                errors.append(f"{f.name}: stage {sid} references unknown reviewer_agent {ag!r}")
            all_refs = list(s.get("required_references") or []) + list(s.get("conditional_references") or [])
            for sm_refs in (s.get("required_references_by_surface") or {}).values():
                all_refs.extend(sm_refs)
            for ref in all_refs:
                if "/" not in ref:
                    errors.append(f"{f.name}: stage {sid} malformed reference {ref!r} (expected skill/file.md)")
                    continue
                sk, rname = ref.split("/", 1)
                rpath = SKILLS_DIR / sk / "references" / rname
                if not rpath.is_file():
                    errors.append(f"{f.name}: stage {sid} missing reference file skills/{sk}/references/{rname}")

        # Cycle check on stage dependencies
        visiting: set[str] = set()
        visited: set[str] = set()

        def dfs(node: str) -> None:
            if node in visiting:
                errors.append(f"{f.name}: dependency cycle involving stage {node!r}")
                return
            if node in visited or node not in stage_map:
                return
            visiting.add(node)
            deps = list(stage_map[node].get("depends_on") or [])
            for extra in (stage_map[node].get("depends_on_by_tier") or {}).values():
                deps.extend(extra)
            for dep in deps:
                dfs(dep)
            visiting.remove(node)
            visited.add(node)

        for sid in stage_map:
            dfs(sid)
    return errors


def state_dir(workspace: Path) -> Path:
    return workspace.resolve() / STATE_DIRNAME


def state_path(workspace: Path, task_id: str | None) -> Path:
    sd = state_dir(workspace)
    if not task_id:
        ptr = sd / ACTIVE_PTR
        if not ptr.is_file():
            raise SystemExit(f"No active workflow task in {sd}; pass --task-id or run `workflows.py init` first.")
        task_id = ptr.read_text(encoding="utf-8").strip()
    p = (sd / f"{task_id}.json").resolve()
    if not p.is_relative_to(sd.resolve()):
        raise SystemExit(f"Invalid task_id escaping workflow directory: {task_id!r}")
    if not p.is_file():
        raise SystemExit(f"Workflow state file not found: {p}")
    return p


def render_active_md(state: dict) -> str:
    """Compact (<45 line) recovery brief readable after compaction or provider handoff."""
    done = [s["id"] for s in state["stages"] if s["status"] == "done"]
    req_pending = [s for s in state["stages"] if s.get("required") and s["status"] in ("pending", "in_progress", "blocked")]
    opt_pending = [s for s in state["stages"] if not s.get("required") and s["status"] in ("pending", "in_progress", "blocked")]
    next_stage = (req_pending or opt_pending or [None])[0]
    lines = [
        f"# Active Workflow: {state['task_id']}",
        "",
        f"- **Workflow:** `{state['workflow_id']}` · **Tier:** `{state['tier']}`"
        + (f" · **Surface:** `{state['surface_mode']}`" if state.get("surface_mode") else ""),
        f"- **Goal:** {state['goal']}",
        f"- **Updated:** {state['updated_at']} · **Revision:** `{state.get('git_revision') or 'n/a'}`",
        f"- **Required skills:** {', '.join(f'`{s}`' for s in state['required_skills']) or 'none'}",
        f"- **Loaded skills:** {', '.join(f'`{s}`' for s in state['loaded_skills']) or 'none yet'}",
        f"- **Required references:** {', '.join(f'`{r}`' for r in state['required_references']) or 'none'}",
        f"- **Consulted references:** {', '.join(f'`{r}`' for r in state['consulted_references']) or 'none yet'}",
        f"- **Independent review:** required=`{state['review_state']['required']}` "
        f"agent=`{state['review_state'].get('reviewer_agent') or 'none'}` "
        f"status=`{state['review_state']['status']}` verdict=`{state['review_state'].get('verdict') or 'pending'}`"
        + (f" rev=`{state['review_state'].get('review_revision')}`" if state['review_state'].get('review_revision') else "")
        + (f" cycles=`{state['review_state'].get('review_cycles')}/{state['review_state'].get('max_review_cycles', 2)}`"
           if state['review_state'].get('review_cycles') else ""),
        *( [f"- **Depends on tasks:** {', '.join(f'`{d}`' for d in state.get('depends_on_tasks') or [])}"]
           if state.get("depends_on_tasks") else [] ),
        "",
        "## Stage Progress",
    ]
    for st in state["stages"]:
        req_tag = "REQ" if st["required"] else "OPT"
        ev = f" · evidence: {', '.join(st['evidence_paths'])}" if st["evidence_paths"] else ""
        lines.append(f"- [{st['status'].upper()}] ({req_tag}) `{st['id']}` — {st['title']}{ev}")
    if state["decisions"]:
        lines += ["", "## Verified Decisions"]
        for d in state["decisions"][-5:]:
            lines.append(f"- ({d['owner']}) {d['decision']} [verified: {d.get('verified_by') or 'unverified'}]")
    if state["blockers"]:
        lines += ["", "## Open Blockers"]
        for b in state["blockers"]:
            lines.append(f"- [{b['id']}] {b['description']}")
    default_next = (f"Execute stage `{next_stage['id']}` ({next_stage['title']})"
                    if next_stage else "Run `python scripts/workflows.py verify` before concluding.")
    lines += [
        "",
        "## Next Action",
        f"- {state.get('next_action') or default_next}",
        "",
        "> Compaction recovery: do not rely on chat memory. Re-read this file and run "
        f"`python scripts/workflows.py verify --workspace . --task-id {state['task_id']}` before declaring completion.",
    ]
    return "\n".join(lines) + "\n"


def save_state(workspace: Path, state: dict) -> Path:
    sd = state_dir(workspace)
    sd.mkdir(parents=True, exist_ok=True)
    state["updated_at"] = now_utc()
    state["git_revision"] = git_rev(workspace)
    p = (sd / f"{state['task_id']}.json").resolve()
    if not p.is_relative_to(sd.resolve()):
        raise ValueError(f"Invalid task_id outside workflow state dir: {state['task_id']!r}")
    p.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (sd / ACTIVE_PTR).write_text(state["task_id"] + "\n", encoding="utf-8")
    (sd / ACTIVE_MD).write_text(render_active_md(state), encoding="utf-8")
    return p


def init_workflow(workflow_id: str, tier_name: str, goal: str, workspace: Path,
                  surface_mode: str | None = None, task_id: str | None = None,
                  requirements: list[str] | None = None, platform: str | None = None,
                  depends_on_tasks: list[str] | None = None, max_review_cycles: int = 2) -> dict:
    manifests = load_manifests()
    if workflow_id not in manifests:
        raise SystemExit(f"Unknown workflow {workflow_id!r}; available: {', '.join(sorted(manifests))}")
    m = manifests[workflow_id]
    tiers = m.get("tiers") or {}
    if tier_name not in tiers:
        raise SystemExit(f"Unknown tier {tier_name!r} for {workflow_id}; available: {', '.join(sorted(tiers))}")
    tier = tiers[tier_name]
    surface_modes = m.get("surface_modes") or {}
    if surface_mode and surface_modes and surface_mode not in surface_modes:
        raise SystemExit(f"Unknown surface mode {surface_mode!r}; available: {', '.join(sorted(surface_modes))}")
    if surface_modes and not surface_mode:
        surface_mode = "operate"

    req_stage_ids = set(tier.get("required_stages") or [])
    stages_state = []
    req_skills: list[str] = []
    cond_skills: list[str] = []
    req_refs: list[str] = []

    for s in m["stages"]:
        sid = s["id"]
        is_req = sid in req_stage_ids
        # Skip micro-only stages in non-micro tiers and non-micro stages in micro tier unless included
        if tier_name == "micro" and not is_req:
            continue
        if tier_name != "micro" and sid in ("implement-or-fix", "verify-change"):
            continue
        owner_skills = list(s.get("owner_skills") or [])
        if surface_mode and s.get("owner_skills_by_surface", {}).get(surface_mode):
            owner_skills = list(s["owner_skills_by_surface"][surface_mode])
        stage_refs = list(s.get("required_references") or [])
        if surface_mode and s.get("required_references_by_surface", {}).get(surface_mode):
            stage_refs = list(dict.fromkeys(stage_refs + list(s["required_references_by_surface"][surface_mode])))
        deps = list(s.get("depends_on") or [])
        if s.get("depends_on_by_tier", {}).get(tier_name):
            deps = list(dict.fromkeys(deps + list(s["depends_on_by_tier"][tier_name])))
        # Keep only deps present in this tier's stage graph
        stages_state.append({
            "id": sid,
            "title": s["title"],
            "required": is_req,
            "status": "pending",
            "depends_on": deps,
            "owner_skills": owner_skills,
            "companion_skills": list(s.get("companion_skills") or []),
            "required_references": stage_refs,
            "evidence_required": bool(s.get("evidence_required")),
            "evidence_paths": [],
            "skip_reason": None,
            "notes": None,
            "started_at": None,
            "completed_at": None,
            "order_seq": None,
        })
        if is_req:
            for sk in owner_skills:
                if sk not in req_skills:
                    req_skills.append(sk)
            for rf in stage_refs:
                if rf not in req_refs:
                    req_refs.append(rf)
        else:
            for sk in owner_skills:
                if sk not in cond_skills and sk not in req_skills:
                    cond_skills.append(sk)

    present_ids = {st["id"] for st in stages_state}
    for st in stages_state:
        st["depends_on"] = [d for d in st["depends_on"] if d in present_ids]

    tid = task_id or f"{workflow_id}-{slugify(goal)}"
    clean_deps: list[str] = []
    for dep in (depends_on_tasks or []):
        d = str(dep).strip()
        if not d or d == tid or "/" in d or "\\" in d or ".." in d:
            raise SystemExit(f"Invalid upstream dependency task_id: {dep!r}")
        if d not in clean_deps:
            clean_deps.append(d)
    ts = now_utc()
    state = {
        "schema_version": 1,
        "task_id": tid,
        "workflow_id": workflow_id,
        "tier": tier_name,
        "surface_mode": surface_mode,
        "goal": goal,
        "requirements": list(requirements or []),
        "depends_on_tasks": clean_deps,
        "created_at": ts,
        "updated_at": ts,
        "git_revision": git_rev(workspace),
        "required_skills": req_skills,
        "conditional_skills": cond_skills,
        "loaded_skills": [],
        "required_references": req_refs,
        "consulted_references": [],
        "decisions": [],
        "stages": stages_state,
        "review_state": {
            "required": bool(tier.get("review_required")),
            "reviewer_agent": tier.get("reviewer_agent"),
            "secondary_reviewer_agent": tier.get("secondary_reviewer_agent"),
            "status": "pending" if tier.get("review_required") else "not_required",
            "verdict": None,
            "evidence_path": None,
            "reason": None,
            "review_revision": None,
            "base_revision": git_rev(workspace),
            "review_cycles": 0,
            "max_review_cycles": max(1, int(max_review_cycles)),
            "updated_at": None,
        },
        "blockers": [],
        "next_action": f"Start stage `{stages_state[0]['id']}` ({stages_state[0]['title']})" if stages_state else "Complete",
        "checkpoints": [
            {"timestamp": ts, "platform": platform or "unknown", "note": "workflow initialized", "git_revision": git_rev(workspace)}
        ],
        "seq_counter": 0,
    }
    save_state(workspace, state)
    return state


def update_stage(workspace: Path, task_id: str | None, stage_id: str, status: str,
                 evidence: list[str] | None = None, reason: str | None = None,
                 notes: str | None = None, next_action: str | None = None) -> dict:
    if status not in VALID_STAGE_STATUSES:
        raise SystemExit(f"Invalid status {status!r}; expected one of {VALID_STAGE_STATUSES}")
    p = state_path(workspace, task_id)
    state = json.loads(p.read_text(encoding="utf-8"))
    stage_map = {s["id"]: s for s in state["stages"]}
    if stage_id not in stage_map:
        raise SystemExit(f"Unknown stage {stage_id!r}; available: {', '.join(stage_map)}")
    st = stage_map[stage_id]
    ts = now_utc()
    state["seq_counter"] = int(state.get("seq_counter", 0)) + 1
    if status == "in_progress" and not st["started_at"]:
        st["started_at"] = ts
    if status == "done":
        st["completed_at"] = ts
        st["order_seq"] = state["seq_counter"]
        if not st["started_at"]:
            st["started_at"] = ts
    if status == "skipped":
        st["skip_reason"] = reason
    st["status"] = status
    if evidence:
        for ev in evidence:
            if ev not in st["evidence_paths"]:
                st["evidence_paths"].append(ev)
    if notes:
        st["notes"] = notes
    if next_action:
        state["next_action"] = next_action
    else:
        rem = ([s for s in state["stages"] if s.get("required") and s["status"] in ("pending", "in_progress", "blocked")]
               or [s for s in state["stages"] if s["status"] in ("pending", "in_progress", "blocked")])
        state["next_action"] = (f"Execute stage `{rem[0]['id']}` ({rem[0]['title']})" if rem
                                else f"Run `python scripts/workflows.py verify --workspace . --task-id {state['task_id']}`")
    save_state(workspace, state)
    return state


def parse_log_signals(log_path: Path) -> tuple[set[str], set[str]]:
    """Extract observed loaded skills and read references from an agent JSONL event stream."""
    raw = log_path.read_text(encoding="utf-8", errors="replace")
    # Reuse agent-actions-only extraction so tool outputs/file listings never count as reads
    out: list[str] = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "tool_use":
                out.append(json.dumps({"name": node.get("name"), "input": node.get("input")}, ensure_ascii=False))
                return
            for key in ("command", "parameters", "changes"):
                if key in node and not isinstance(node[key], (int, float, bool)) and node[key] is not None:
                    out.append(json.dumps(node[key], ensure_ascii=False))
            for k, v in node.items():
                if k not in ("command", "parameters", "changes", "aggregated_output", "output", "content", "result", "response"):
                    walk(v)
            if node.get("type") == "assistant":
                walk(node.get("message", {}).get("content"))
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for line in raw.splitlines():
        try:
            walk(json.loads(line))
        except ValueError:
            continue
    asked = "\n".join(out)
    skills_obs = set()
    for m in list(SKILL_TOOL_RE.finditer(asked)) + list(SKILL_READ_RE.finditer(asked)):
        skills_obs.add(m.group(1).split(":")[-1])
    refs_obs = {f"{m.group(1)}/{m.group(2)}" for m in REF_READ_RE.finditer(asked)}
    return skills_obs, refs_obs


def verify_workflow(workspace: Path, task_id: str | None = None, log_path: Path | None = None) -> dict:
    """Deterministically validate workflow completion against persisted state, disk evidence, and optional event log."""
    p = state_path(workspace, task_id)
    state = json.loads(p.read_text(encoding="utf-8"))
    ws = workspace.resolve()
    violations: list[dict] = []
    warnings: list[dict] = []
    blocked_reasons: list[str] = []

    stage_map = {s["id"]: s for s in state["stages"]}
    loaded_skills = set(state.get("loaded_skills") or [])
    consulted_refs = set(state.get("consulted_references") or [])

    # Optional cross-check against real agent event log
    log_skills: set[str] | None = None
    log_refs: set[str] | None = None
    if log_path is not None:
        if not log_path.is_file():
            violations.append({"code": "MISSING_EVENT_LOG", "detail": f"Event log not found: {log_path}"})
        else:
            log_skills, log_refs = parse_log_signals(log_path)
            prior_skills = set(state.get("prior_session_skills") or [])
            prior_refs = set(state.get("prior_session_references") or [])
            for claimed in sorted((loaded_skills - prior_skills) - log_skills):
                violations.append({"code": "UNVERIFIED_SKILL_CLAIM", "skill": claimed,
                                   "detail": f"State claims skill `{claimed}` was loaded in this session, but event log shows no Skill/SKILL.md load."})
            for claimed_ref in sorted((consulted_refs - prior_refs) - log_refs):
                violations.append({"code": "UNVERIFIED_REFERENCE_CLAIM", "reference": claimed_ref,
                                   "detail": f"State claims reference `{claimed_ref}` was consulted in this session, but event log shows no read."})

    # 1. Stage completeness & skip rules
    for st in state["stages"]:
        sid = st["id"]
        status = st["status"]
        if st["required"]:
            if status == "skipped":
                violations.append({"code": "SKIPPED_MANDATORY_STAGE", "stage": sid,
                                   "detail": f"Mandatory stage `{sid}` cannot be skipped."})
            elif status == "blocked":
                blocked_reasons.append(f"Mandatory stage `{sid}` is BLOCKED ({st.get('notes') or 'no reason'})")
            elif status != "done":
                violations.append({"code": "MISSING_REQUIRED_STAGE", "stage": sid, "status": status,
                                   "detail": f"Mandatory stage `{sid}` is `{status}`, expected `done`."})
        else:
            if status == "skipped" and not (st.get("skip_reason") or "").strip():
                warnings.append({"code": "SKIP_WITHOUT_REASON", "stage": sid,
                                 "detail": f"Optional/conditional stage `{sid}` skipped without skip_reason."})

        # 2. Dependency ordering check
        if status == "done":
            seq = st.get("order_seq")
            for dep in st.get("depends_on") or []:
                dep_st = stage_map.get(dep)
                if not dep_st:
                    continue
                if dep_st["status"] != "done":
                    violations.append({"code": "STAGE_OUT_OF_ORDER", "stage": sid, "dependency": dep,
                                       "detail": f"Stage `{sid}` marked done while dependency `{dep}` is `{dep_st['status']}`."})
                elif seq is not None and dep_st.get("order_seq") is not None and seq < dep_st["order_seq"]:
                    violations.append({"code": "STAGE_OUT_OF_ORDER", "stage": sid, "dependency": dep,
                                       "detail": f"Stage `{sid}` completed (seq {seq}) before dependency `{dep}` (seq {dep_st['order_seq']})."})

            # 3. Required skills per completed mandatory stage
            if st["required"] and st.get("owner_skills"):
                # At least one owner skill of the stage must be loaded
                if not (set(st["owner_skills"]) & loaded_skills):
                    violations.append({"code": "MISSING_SKILL", "stage": sid, "expected_any": st["owner_skills"],
                                       "detail": f"Stage `{sid}` requires one of {st['owner_skills']} to be loaded."})

            # 4. Required references per completed stage
            for ref in st.get("required_references") or []:
                if ref not in consulted_refs:
                    violations.append({"code": "MISSING_REFERENCE", "stage": sid, "reference": ref,
                                       "detail": f"Stage `{sid}` requires consulting reference `{ref}`."})

            # 5. Evidence files on disk
            if st.get("evidence_required"):
                if not st.get("evidence_paths"):
                    violations.append({"code": "MISSING_EVIDENCE_PATH", "stage": sid,
                                       "detail": f"Stage `{sid}` requires verifiable evidence_paths, but none recorded."})
                else:
                    for rel in st["evidence_paths"]:
                        ep = (ws / rel).resolve()
                        if not ep.is_relative_to(ws):
                            violations.append({"code": "EVIDENCE_ESCAPES_WORKSPACE", "stage": sid, "path": rel,
                                               "detail": f"Evidence path `{rel}` escapes workspace."})
                        elif not ep.is_file() or ep.stat().st_size == 0:
                            violations.append({"code": "MISSING_EVIDENCE_FILE", "stage": sid, "path": rel,
                                               "detail": f"Evidence file `{rel}` is missing or empty on disk."})

    # 6. Independent review gate (revision-bound + cycle cap)
    rv = state.get("review_state") or {}
    cur_rev = git_rev(ws)
    max_cycles = int(rv.get("max_review_cycles") or 2)
    cycles = int(rv.get("review_cycles") or 0)
    if cycles > max_cycles:
        warnings.append({"code": "REVIEW_CYCLE_LIMIT_REACHED", "cycles": cycles, "max_cycles": max_cycles,
                         "detail": f"Review cycles ({cycles}) exceeded cap ({max_cycles}); escalate to human instead of looping."})
    if rv.get("required"):
        if rv.get("status") == "blocked":
            blocked_reasons.append(f"Independent review ({rv.get('reviewer_agent')}) is BLOCKED: {rv.get('reason') or 'no reason'}")
        elif rv.get("status") != "done":
            violations.append({"code": "MISSING_INDEPENDENT_REVIEW", "reviewer_agent": rv.get("reviewer_agent"),
                               "detail": f"Independent review by `{rv.get('reviewer_agent')}` is `{rv.get('status')}`, expected `done`."})
        else:
            if rv.get("verdict") not in APPROVING_VERDICTS:
                violations.append({"code": "REVIEW_NOT_APPROVED", "verdict": rv.get("verdict"),
                                   "detail": f"Independent review verdict is `{rv.get('verdict')}`, not in {sorted(APPROVING_VERDICTS)}."})
            rev_bound = rv.get("review_revision")
            if rev_bound and cur_rev and rev_bound != cur_rev:
                violations.append({"code": "STALE_REVIEW", "review_revision": rev_bound, "current_revision": cur_rev,
                                   "detail": f"Approval was recorded on revision `{rev_bound}`, but HEAD is now `{cur_rev}`; re-verify diff."})
            else:
                fp_bound = rv.get("review_fingerprint")
                if fp_bound:
                    ev_ignore = {rv.get("evidence_path") or ""}
                    for s in state.get("stages") or []:
                        ev_ignore.update(s.get("evidence_paths") or [])
                    cur_fp = workspace_fingerprint(ws, ev_ignore)
                    if cur_fp and cur_fp != fp_bound:
                        violations.append({
                            "code": "STALE_REVIEW",
                            "review_fingerprint": fp_bound,
                            "current_fingerprint": cur_fp,
                            "detail": "Approval was invalidated by relevant uncommitted changes in the workspace; re-verify diff.",
                        })
            ev_rel = rv.get("evidence_path")
            if not ev_rel:
                violations.append({"code": "MISSING_REVIEW_EVIDENCE",
                                   "detail": "Independent review has no evidence_path recorded."})
            else:
                ep = (ws / ev_rel).resolve()
                if not ep.is_relative_to(ws) or not ep.is_file() or ep.stat().st_size == 0:
                    violations.append({"code": "MISSING_REVIEW_EVIDENCE_FILE", "path": ev_rel,
                                       "detail": f"Review evidence file `{ev_rel}` is missing or empty on disk."})

    # 6b. Upstream inter-task dependencies (Beads-inspired lightweight DAG in pure JSON)
    for dep_tid in state.get("depends_on_tasks") or []:
        dep_path = (state_dir(ws) / f"{dep_tid}.json").resolve()
        if not dep_path.is_relative_to(state_dir(ws).resolve()) or not dep_path.is_file():
            violations.append({"code": "UPSTREAM_TASK_MISSING", "depends_on": dep_tid,
                               "detail": f"Upstream dependency task `{dep_tid}` does not exist in `.skills-workflow/`."})
            continue
        try:
            dep_st = json.loads(dep_path.read_text(encoding="utf-8"))
            if not isinstance(dep_st, dict):
                raise ValueError("not a JSON object")
        except ValueError:
            violations.append({"code": "UPSTREAM_TASK_CORRUPT", "depends_on": dep_tid,
                               "detail": f"Upstream dependency task `{dep_tid}` has invalid JSON."})
            continue
        if not _is_task_done(dep_st):
            violations.append({"code": "UPSTREAM_TASK_INCOMPLETE", "depends_on": dep_tid,
                               "detail": f"Upstream task `{dep_tid}` is not complete/approved/unblocked yet."})

    # 7. Unresolved blockers
    for b in state.get("blockers") or []:
        blocked_reasons.append(f"Open blocker [{b['id']}]: {b['description']}")

    if violations:
        verdict = "FAIL"
    elif blocked_reasons:
        verdict = "BLOCKED"
    else:
        verdict = "PASS"

    total_req_stages = sum(1 for s in state["stages"] if s["required"])
    done_req_stages = sum(1 for s in state["stages"] if s["required"] and s["status"] == "done")
    req_refs = set(state.get("required_references") or [])
    matched_refs = req_refs & consulted_refs

    return {
        "schema_version": 1,
        "task_id": state["task_id"],
        "workflow_id": state["workflow_id"],
        "tier": state["tier"],
        "surface_mode": state.get("surface_mode"),
        "verdict": verdict,
        "process_compliance": {
            "required_stages_done": done_req_stages,
            "required_stages_total": total_req_stages,
            "required_references_consulted": len(matched_refs),
            "required_references_total": len(req_refs),
            "independent_review_status": rv.get("status"),
            "independent_review_verdict": rv.get("verdict"),
            "event_log_cross_checked": log_path is not None and log_skills is not None,
        },
        "violations": violations,
        "blocked_reasons": blocked_reasons,
        "warnings": warnings,
    }


def _is_task_done(state: dict) -> bool:
    req_pending = [s for s in state.get("stages") or [] if s.get("required") and s.get("status") != "done"]
    rv = state.get("review_state") or {}
    rv_ok = (not rv.get("required")) or (rv.get("status") == "done" and rv.get("verdict") in APPROVING_VERDICTS)
    return (not req_pending) and rv_ok and not (state.get("blockers") or [])


def list_tasks(workspace: Path, ready_only: bool = False) -> list[dict]:
    """List all concurrent tasks in `.skills-workflow/` with dependency readiness."""
    sd = state_dir(workspace)
    if not sd.is_dir():
        return []
    ptr = sd / ACTIVE_PTR
    active_id = ptr.read_text(encoding="utf-8").strip() if ptr.is_file() else None
    loaded: dict[str, dict] = {}
    for f in sorted(sd.glob("*.json")):
        try:
            st = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(st, dict) and st.get("task_id"):
                loaded[st["task_id"]] = st
        except (ValueError, OSError):
            continue
    rows: list[dict] = []
    for tid, st in sorted(loaded.items()):
        deps = list(st.get("depends_on_tasks") or [])
        unmet = [d for d in deps if d not in loaded or not _is_task_done(loaded[d])]
        if _is_task_done(st):
            readiness = "DONE"
        elif st.get("blockers"):
            readiness = "BLOCKED"
        elif unmet:
            readiness = "WAITING"
        else:
            readiness = "READY"
        if ready_only and readiness != "READY":
            continue
        req_total = sum(1 for s in st.get("stages") or [] if s.get("required"))
        req_done = sum(1 for s in st.get("stages") or [] if s.get("required") and s.get("status") == "done")
        rows.append({
            "task_id": tid,
            "active": tid == active_id,
            "workflow_id": st.get("workflow_id"),
            "tier": st.get("tier"),
            "readiness": readiness,
            "depends_on_tasks": deps,
            "unmet_dependencies": unmet,
            "required_stages": f"{req_done}/{req_total}",
            "goal": st.get("goal", ""),
        })
    return rows


def switch_task(workspace: Path, task_id: str) -> dict:
    """Switch active pointer and regenerate ACTIVE.md for another concurrent task."""
    p = state_path(workspace, task_id)
    st = json.loads(p.read_text(encoding="utf-8"))
    sd = state_dir(workspace)
    (sd / ACTIVE_PTR).write_text(st["task_id"] + "\n", encoding="utf-8")
    (sd / ACTIVE_MD).write_text(render_active_md(st), encoding="utf-8")
    return st


def build_review_packet(workspace: Path, task_id: str | None = None, base_ref: str | None = None,
                        max_chars: int = 12000) -> dict:
    """Build a compact, diff-scoped review packet (prevents full-repo token scans)."""
    ws = workspace.resolve()
    state: dict | None = None
    try:
        p = state_path(ws, task_id)
        state = json.loads(p.read_text(encoding="utf-8"))
    except SystemExit:
        state = None

    rev = git_rev(ws) or "working-tree"
    ref = str(base_ref or ((state or {}).get("review_state") or {}).get("base_revision") or "HEAD").strip()
    if not ref or ref.startswith("-"):
        raise SystemExit(f"Invalid git base ref (must not start with '-'): {ref!r}")
    stat_cmd = ["git", "diff", "--stat", "--end-of-options", ref]
    diff_cmd = ["git", "diff", "--unified=3", "--end-of-options", ref]

    def _run_git(cmd: list[str]) -> str:
        try:
            r = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10)
            return r.stdout.strip() if r.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            return ""

    diff_stat = _run_git(stat_cmd)
    untracked = _run_git(["git", "ls-files", "--others", "--exclude-standard"])
    if untracked:
        untracked_block = "\n".join(f"?? {u}" for u in untracked.splitlines()[:30])
        diff_stat = f"{diff_stat}\n{untracked_block}".strip() if diff_stat else untracked_block
    if not diff_stat:
        diff_stat = _run_git(["git", "status", "--short"])
    diff_body = _run_git(diff_cmd)
    if not diff_body and ref != "HEAD":
        diff_body = _run_git(["git", "diff", "--unified=3", "HEAD"])
    truncated = False
    if len(diff_body) > max_chars:
        diff_body = diff_body[:max_chars].rstrip() + "\n... [diff truncated to preserve review token budget] ..."
        truncated = True

    lines = [
        "# Diff-Scoped Independent Review Packet (Read-Only)",
        f"- **Workspace:** `{ws.name}` · **Base:** `{ref}` · **HEAD:** `{rev}`",
    ]
    if state:
        lines += [
            f"- **Task:** `{state['task_id']}` (`{state['workflow_id']}` / `{state['tier']}`)",
            f"- **Goal:** {state['goal']}",
        ]
        if state.get("decisions"):
            lines.append("- **Verified decisions:** " + "; ".join(f"({d['owner']}) {d['decision']}" for d in state["decisions"][-4:]))
    lines += [
        "",
        "## Review Protocol (Single-Pass, Two-Stage, Read-Only)",
        "1. **Stage 1 — Spec & Invariant Compliance:** Check every requirement, boundary, and verified decision. Do not edit files.",
        "2. **Stage 2 — Code / UI Quality & Edge Cases:** Check concurrency, auth/tenant safety, accessibility/touch ergonomics, and regressions.",
        "3. Emit verdict (`APPROVE` | `APPROVE_WITH_NOTES` | `BLOCK`) with severity (`P0`/`P1`/`P2`) and exact `file:line` evidence. Max 1 pass.",
        "",
        "## Diff Summary (`--stat`)",
        "```",
        diff_stat or "(no git diff detected)",
        "```",
        "",
        "## Bounded Diff Hunks",
        "```diff",
        diff_body or "(no diff hunks; inspect changed/untracked files listed above)",
        "```",
    ]
    packet = "\n".join(lines) + "\n"
    return {
        "task_id": state["task_id"] if state else None,
        "base_ref": ref,
        "head_revision": rev,
        "truncated": truncated,
        "packet_chars": len(packet),
        "packet": packet,
    }


def build_handoff(workspace: Path, task_id: str | None = None, target: str = "codex",
                  reason: str = "handoff") -> dict:
    """Build a compact (<600 token) cross-AI handoff bundle and record a checkpoint."""
    ws = workspace.resolve()
    p = state_path(ws, task_id)
    state = json.loads(p.read_text(encoding="utf-8"))
    rev = git_rev(ws) or "n/a"
    done = [s["id"] for s in state["stages"] if s["status"] == "done"]
    req_pending = [s for s in state["stages"] if s.get("required") and s["status"] in ("in_progress", "pending", "blocked")]
    opt_pending = [s for s in state["stages"] if not s.get("required") and s["status"] in ("in_progress", "pending", "blocked")]
    nxt = (req_pending or opt_pending or [None])[0]
    consulted = set(state.get("consulted_references") or [])
    unread_refs = [r for r in ((nxt or {}).get("required_references") or []) if r not in consulted][:2]

    # Include neutral project context if available
    pctx_path = ws / ".ai" / "skills-context.json"
    pctx: dict = {}
    if pctx_path.is_file():
        try:
            parsed = json.loads(pctx_path.read_text(encoding="utf-8"))
            if isinstance(parsed, dict):
                pctx = parsed
        except (ValueError, OSError):
            pctx = {}

    cmd_hints = {
        "codex": (
            "From Claude Code (official openai/codex-plugin-cc): `/codex:review --base main` or `/codex:transfer`.\n"
            "From CLI (read-only review): `codex exec --sandbox read-only --ephemeral \"Read .skills-workflow/ACTIVE.md and review the diff.\"`"
        ),
        "claude": "From CLI: `claude -p \"Read .skills-workflow/ACTIVE.md and resume from the next pending stage without repeating completed stages.\"`",
        "antigravity": "From CLI: `agy -p \"Read .skills-workflow/ACTIVE.md and resume from the next pending stage without repeating completed stages.\"`",
    }
    lines = [
        f"# Cross-AI Handoff -> `{target}` ({reason})",
        f"- **Task:** `{state['task_id']}` · **Workflow:** `{state['workflow_id']}` (`{state['tier']}`) · **Revision:** `{rev}`",
        f"- **Goal:** {state['goal']}",
    ]
    if pctx.get("purpose"):
        lines.append(f"- **Project context (`.ai/skills-context.json`):** {pctx['purpose']}")
    if pctx.get("constraints"):
        lines.append(f"- **Guardrails:** {'; '.join(pctx['constraints'][:3])}")
    lines += [
        f"- **Completed stages (DO NOT REDO):** {', '.join(done) or 'none'}",
        f"- **Already loaded skills:** {', '.join(state.get('loaded_skills') or []) or 'none'}",
        f"- **Immediate next stage:** `{nxt['id']}` — {nxt['title']}" if nxt else "- **Immediate next stage:** run `workflows.py verify`",
    ]
    if unread_refs:
        lines.append(f"- **Unread refs for next stage (max 2):** {', '.join(f'`{r}`' for r in unread_refs)}")
    if state.get("decisions"):
        lines.append("- **Verified decisions (carry forward):** " + "; ".join(f"({d['owner']}) {d['decision']}" for d in state["decisions"][-4:]))
    if state.get("blockers"):
        lines.append("- **Open blockers:** " + "; ".join(f"[{b['id']}] {b['description']}" for b in state["blockers"]))
    lines += [
        "",
        "## Target Platform Invocation",
        cmd_hints.get(target, cmd_hints["codex"]),
    ]
    brief = "\n".join(lines) + "\n"
    state["checkpoints"].append({
        "timestamp": now_utc(),
        "platform": f"handoff->{target}",
        "note": f"handoff ({reason}) to {target} at stage {(nxt or {}).get('id') or 'verify'}",
        "git_revision": rev,
    })
    save_state(ws, state)
    return {
        "task_id": state["task_id"],
        "target": target,
        "reason": reason,
        "git_revision": rev,
        "approx_tokens": max(1, len(brief) // 4),
        "brief": brief,
    }


def hook_template(platform: str) -> str:
    hook_py = (ROOT / "scripts" / "adaptive_hook.py").as_posix()
    if platform == "claude":
        return json.dumps({
            "hooks": {
                "SessionStart": [
                    {
                        "matcher": "compact|resume",
                        "hooks": [
                            {"type": "command", "command": f"python \"{hook_py}\" --platform claude --event session-start"}
                        ]
                    }
                ],
                "UserPromptSubmit": [
                    {
                        "matcher": "",
                        "hooks": [
                            {"type": "command", "command": f"python \"{hook_py}\" --platform claude --event user-prompt"}
                        ]
                    }
                ],
                "Stop": [
                    {
                        "hooks": [
                            {"type": "command", "command": f"python \"{hook_py}\" --platform claude --event stop"}
                        ]
                    }
                ]
            }
        }, indent=2)
    if platform == "antigravity":
        return json.dumps({
            "skills-ecosystem-v31": {
                "SessionStart": [
                    {"type": "command", "command": f"python \"{hook_py}\" --platform antigravity --event session-start", "timeout": 10}
                ],
                "PreInvocation": [
                    {"type": "command", "command": f"python \"{hook_py}\" --platform antigravity --event pre-invocation", "timeout": 10}
                ],
                "Stop": [
                    {"type": "command", "command": f"python \"{hook_py}\" --platform antigravity --event stop", "timeout": 15}
                ]
            }
        }, indent=2)
    if platform == "codex":
        return json.dumps({
            "hooks": {
                "SessionStart": [
                    {
                        "matcher": "",
                        "hooks": [
                            {"type": "command", "command": f"python \"{hook_py}\" --platform codex --event session-start"}
                        ]
                    }
                ],
                "UserPromptSubmit": [
                    {
                        "matcher": "",
                        "hooks": [
                            {"type": "command", "command": f"python \"{hook_py}\" --platform codex --event user-prompt"}
                        ]
                    }
                ],
                "Stop": [
                    {
                        "matcher": "",
                        "hooks": [
                            {"type": "command", "command": f"python \"{hook_py}\" --platform codex --event stop"}
                        ]
                    }
                ]
            }
        }, indent=2)
    if platform == "gemini":
        return (
            "# Gemini CLI Workflow Recovery Guidance (Behavioral + CLI Gate; CLI not installed locally)\n"
            "# Add to project GEMINI.md / AGENTS.md:\n\n"
            "- Check `.skills-workflow/ACTIVE.md` on startup or resume to recover active workflow stages, required skills, and references.\n"
            f"- For non-trivial tasks, run `python \"{ROOT.as_posix()}/scripts/skills.py\" discover \"<task>\" --project .` to load only needed skills.\n"
            f"- Before concluding, run `python \"{ROOT.as_posix()}/scripts/workflows.py\" verify --workspace .` and report its verdict.\n"
        )
    raise SystemExit(f"Unknown platform {platform!r}")


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="validate all workflows/*.json manifests")
    ls = sub.add_parser("list", help="list available canonical workflows and tiers")
    ls.add_argument("--json", action="store_true")

    ini = sub.add_parser("init", help="initialize a persisted workflow state in a workspace")
    ini.add_argument("--workflow", required=True)
    ini.add_argument("--tier", required=True)
    ini.add_argument("--goal", required=True)
    ini.add_argument("--surface")
    ini.add_argument("--task-id")
    ini.add_argument("--requirement", action="append", default=[])
    ini.add_argument("--depends-on", action="append", default=[], help="repeatable upstream task_id dependency")
    ini.add_argument("--max-review-cycles", type=int, default=2)
    ini.add_argument("--platform")
    ini.add_argument("--workspace", type=Path, default=Path.cwd())
    ini.add_argument("--json", action="store_true")

    lt = sub.add_parser("list-tasks", help="list concurrent workflow tasks and dependency readiness")
    lt.add_argument("--ready", action="store_true", help="show only tasks whose upstream dependencies are done")
    lt.add_argument("--workspace", type=Path, default=Path.cwd())
    lt.add_argument("--json", action="store_true")

    sw = sub.add_parser("switch", help="switch the active workflow pointer to another concurrent task")
    sw.add_argument("task_id")
    sw.add_argument("--workspace", type=Path, default=Path.cwd())

    ho = sub.add_parser("handoff", help="emit compact (<600 token) cross-AI handoff brief and record checkpoint")
    ho.add_argument("--to", default="codex", choices=("claude", "codex", "antigravity"))
    ho.add_argument("--reason", default="handoff", choices=("handoff", "quota", "review", "specialist"))
    ho.add_argument("--workspace", type=Path, default=Path.cwd())
    ho.add_argument("--task-id")
    ho.add_argument("--json", action="store_true")

    rp = sub.add_parser("review-packet", help="generate a diff-scoped, read-only review packet to cut review tokens")
    rp.add_argument("--base", help="base git ref or SHA (default: task base_revision or HEAD)")
    rp.add_argument("--max-chars", type=int, default=12000)
    rp.add_argument("--workspace", type=Path, default=Path.cwd())
    rp.add_argument("--task-id")
    rp.add_argument("--json", action="store_true")

    res = sub.add_parser("resume", help="print compaction-recovery brief for the active workflow")
    res.add_argument("--workspace", type=Path, default=Path.cwd())
    res.add_argument("--task-id")
    res.add_argument("--json", action="store_true")

    rsk = sub.add_parser("record-skill", help="record that a skill was loaded")
    rsk.add_argument("skill")
    rsk.add_argument("--workspace", type=Path, default=Path.cwd())
    rsk.add_argument("--task-id")

    rrf = sub.add_parser("record-ref", help="record that a reference file was consulted (skill/file.md)")
    rrf.add_argument("reference")
    rrf.add_argument("--workspace", type=Path, default=Path.cwd())
    rrf.add_argument("--task-id")

    rdc = sub.add_parser("record-decision", help="record a verified workflow decision")
    rdc.add_argument("--decision", required=True)
    rdc.add_argument("--owner", required=True)
    rdc.add_argument("--verified-by", default="")
    rdc.add_argument("--workspace", type=Path, default=Path.cwd())
    rdc.add_argument("--task-id")

    stg = sub.add_parser("stage", help="update stage status and evidence paths")
    stg.add_argument("stage_id")
    stg.add_argument("--status", required=True, choices=VALID_STAGE_STATUSES)
    stg.add_argument("--evidence", action="append", default=[])
    stg.add_argument("--reason")
    stg.add_argument("--notes")
    stg.add_argument("--next-action")
    stg.add_argument("--workspace", type=Path, default=Path.cwd())
    stg.add_argument("--task-id")

    rrv = sub.add_parser("record-review", help="record independent review status and verdict")
    rrv.add_argument("--agent", required=True)
    rrv.add_argument("--status", required=True, choices=("pending", "in_progress", "done", "blocked"))
    rrv.add_argument("--verdict", choices=VALID_REVIEW_VERDICTS)
    rrv.add_argument("--evidence")
    rrv.add_argument("--reason")
    rrv.add_argument("--revision", help="git revision reviewed (default: current HEAD)")
    rrv.add_argument("--workspace", type=Path, default=Path.cwd())
    rrv.add_argument("--task-id")

    blk = sub.add_parser("add-blocker", help="record an open blocker")
    blk.add_argument("--id", required=True)
    blk.add_argument("--description", required=True)
    blk.add_argument("--workspace", type=Path, default=Path.cwd())
    blk.add_argument("--task-id")

    rblk = sub.add_parser("resolve-blocker", help="remove a resolved blocker by id")
    rblk.add_argument("--id", required=True)
    rblk.add_argument("--workspace", type=Path, default=Path.cwd())
    rblk.add_argument("--task-id")

    chk = sub.add_parser("checkpoint", help="record a compaction/handoff checkpoint")
    chk.add_argument("--note", required=True)
    chk.add_argument("--platform", default="unknown")
    chk.add_argument("--workspace", type=Path, default=Path.cwd())
    chk.add_argument("--task-id")

    ver = sub.add_parser("verify", help="verify workflow completion against state, disk evidence, and optional event log")
    ver.add_argument("--workspace", type=Path, default=Path.cwd())
    ver.add_argument("--task-id")
    ver.add_argument("--log", type=Path)
    ver.add_argument("--json", action="store_true")

    ht = sub.add_parser("hook-template", help="print opt-in recovery/verification hook snippet for a platform")
    ht.add_argument("--platform", required=True, choices=("claude", "antigravity", "codex", "gemini"))

    a = ap.parse_args(argv)

    if a.cmd == "validate":
        errs = validate_manifests()
        for e in errs:
            print("ERROR:", e)
        print(f"Validated {len(load_manifests())} workflow manifests, {len(errs)} errors.")
        return 1 if errs else 0

    if a.cmd == "list":
        ms = load_manifests()
        if a.json:
            print(json.dumps({k: {"title": v["title"], "tiers": list(v["tiers"])} for k, v in ms.items()}, indent=2))
        else:
            for wid, m in ms.items():
                print(f"{wid:<24} tiers: {', '.join(m['tiers'])} — {m['title']}")
        return 0

    if a.cmd == "init":
        st = init_workflow(
            a.workflow, a.tier, a.goal, a.workspace, a.surface, a.task_id, a.requirement, a.platform,
            depends_on_tasks=a.depends_on, max_review_cycles=a.max_review_cycles,
        )
        if a.json:
            print(json.dumps(st, indent=2, ensure_ascii=False))
        else:
            print(render_active_md(st))
        return 0

    if a.cmd == "list-tasks":
        rows = list_tasks(a.workspace, ready_only=a.ready)
        if a.json:
            print(json.dumps(rows, indent=2, ensure_ascii=False))
        else:
            if not rows:
                print("No workflow tasks found.")
            for r in rows:
                mark = "*" if r["active"] else " "
                deps = f" deps={','.join(r['depends_on_tasks'])}" if r["depends_on_tasks"] else ""
                print(f"{mark} {r['task_id']:<28} {r['readiness']:<8} {r['required_stages']:<5} ({r['workflow_id']}/{r['tier']}){deps} — {r['goal']}")
        return 0

    if a.cmd == "switch":
        st = switch_task(a.workspace, a.task_id)
        print(f"Switched active workflow to `{st['task_id']}` ({st['workflow_id']}/{st['tier']}).")
        return 0

    if a.cmd == "handoff":
        rep = build_handoff(a.workspace, a.task_id, target=a.to, reason=a.reason)
        print(json.dumps(rep, indent=2, ensure_ascii=False) if a.json else rep["brief"], end="" if not a.json else "\n")
        return 0

    if a.cmd == "review-packet":
        rep = build_review_packet(a.workspace, a.task_id, base_ref=a.base, max_chars=a.max_chars)
        print(json.dumps(rep, indent=2, ensure_ascii=False) if a.json else rep["packet"], end="" if not a.json else "\n")
        return 0

    if a.cmd == "resume":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        print(json.dumps(st, indent=2, ensure_ascii=False) if a.json else render_active_md(st))
        return 0

    if a.cmd == "record-skill":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        if a.skill not in st["loaded_skills"]:
            st["loaded_skills"].append(a.skill)
        save_state(a.workspace, st)
        print(f"recorded skill: {a.skill}")
        return 0

    if a.cmd == "record-ref":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        if a.reference not in st["consulted_references"]:
            st["consulted_references"].append(a.reference)
        save_state(a.workspace, st)
        print(f"recorded reference: {a.reference}")
        return 0

    if a.cmd == "record-decision":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        st["decisions"].append({
            "decision": a.decision, "owner": a.owner,
            "verified_by": a.verified_by, "timestamp": now_utc(),
        })
        save_state(a.workspace, st)
        print(f"recorded decision by {a.owner}")
        return 0

    if a.cmd == "stage":
        st = update_stage(a.workspace, a.task_id, a.stage_id, a.status, a.evidence, a.reason, a.notes, a.next_action)
        print(f"stage {a.stage_id} -> {a.status} (next: {st['next_action']})")
        return 0

    if a.cmd == "record-review":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        prev_cycles = int(st["review_state"].get("review_cycles") or 0)
        new_cycles = prev_cycles + (1 if a.status == "done" else 0)
        ev_ignore = {a.evidence or st["review_state"].get("evidence_path") or ""}
        for s in st.get("stages") or []:
            ev_ignore.update(s.get("evidence_paths") or [])
        st["review_state"].update({
            "reviewer_agent": a.agent,
            "status": a.status,
            "verdict": a.verdict,
            "evidence_path": a.evidence or st["review_state"].get("evidence_path"),
            "reason": a.reason,
            "review_revision": a.revision or git_rev(a.workspace),
            "review_fingerprint": workspace_fingerprint(a.workspace, ev_ignore),
            "review_cycles": new_cycles,
            "updated_at": now_utc(),
        })
        save_state(a.workspace, st)
        print(f"review ({a.agent}) -> {a.status} / {a.verdict} (rev={st['review_state']['review_revision']}, cycle={new_cycles})")
        return 0

    if a.cmd == "add-blocker":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        st["blockers"] = [b for b in st["blockers"] if b["id"] != a.id]
        st["blockers"].append({"id": a.id, "description": a.description, "opened_at": now_utc()})
        save_state(a.workspace, st)
        print(f"added blocker: {a.id}")
        return 0

    if a.cmd == "resolve-blocker":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        st["blockers"] = [b for b in st["blockers"] if b["id"] != a.id]
        save_state(a.workspace, st)
        print(f"resolved blocker: {a.id}")
        return 0

    if a.cmd == "checkpoint":
        p = state_path(a.workspace, a.task_id)
        st = json.loads(p.read_text(encoding="utf-8"))
        st["checkpoints"].append({
            "timestamp": now_utc(), "platform": a.platform,
            "note": a.note, "git_revision": git_rev(a.workspace),
        })
        save_state(a.workspace, st)
        print(f"checkpoint recorded ({a.platform}): {a.note}")
        return 0

    if a.cmd == "verify":
        rep = verify_workflow(a.workspace, a.task_id, a.log)
        if a.json:
            print(json.dumps(rep, indent=2, ensure_ascii=False))
        else:
            print(f"Workflow {rep['workflow_id']} ({rep['tier']}) [{rep['task_id']}]: {rep['verdict']}")
            pc = rep["process_compliance"]
            print(f"  stages: {pc['required_stages_done']}/{pc['required_stages_total']} · "
                  f"refs: {pc['required_references_consulted']}/{pc['required_references_total']} · "
                  f"review: {pc['independent_review_status']} ({pc['independent_review_verdict']})")
            for v in rep["violations"]:
                print(f"  ! [{v['code']}] {v['detail']}")
            for b in rep["blocked_reasons"]:
                print(f"  ~ [BLOCKED] {b}")
        return 0 if rep["verdict"] == "PASS" else (2 if rep["verdict"] == "BLOCKED" else 1)

    if a.cmd == "hook-template":
        print(hook_template(a.platform))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
