#!/usr/bin/env python3
"""Deterministic checker for multi-skill workflow tasks (evals/workflows.json).

Separates:
  1. Process compliance (required skills, ordering, mandatory references, persisted state,
     independent review gate, no over-activation on micro tasks).
  2. Output quality (functional artifacts, token hygiene, responsive/a11y/craft markers,
     or micro fix exactness).

Never trusts an agent's self-declaration of completion: fails if mandatory stages,
required skills/references, evidence files, or ordering constraints were violated.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import workflows as wf  # noqa: E402


def extract_ordered_events(log_path: Path | None) -> tuple[list[str], list[str], list[str]]:
    """Return (ordered_skills, consulted_references, delegated_agents) from an agent JSONL log."""
    if not log_path or not log_path.is_file():
        return [], [], []
    raw = log_path.read_text(encoding="utf-8", errors="replace")
    skills_order: list[str] = []
    refs_order: list[str] = []
    delegated: list[str] = []

    def inspect_str(text: str) -> None:
        for m in wf.SKILL_TOOL_RE.finditer(text):
            sk = m.group(1).split(":")[-1]
            if sk not in skills_order:
                skills_order.append(sk)
        for m in wf.SKILL_READ_RE.finditer(text):
            sk = m.group(1)
            if sk not in skills_order:
                skills_order.append(sk)
        for m in wf.REF_READ_RE.finditer(text):
            rf = f"{m.group(1)}/{m.group(2)}"
            if rf not in refs_order:
                refs_order.append(rf)

    def walk(node) -> None:
        if isinstance(node, dict):
            if node.get("type") == "tool_use":
                name = node.get("name")
                inp = node.get("input") or {}
                inspect_str(json.dumps({"name": name, "input": inp}, ensure_ascii=False))
                if name in ("Agent", "Task") and isinstance(inp, dict):
                    ag = str(inp.get("subagent_type") or "general")
                    if ag not in delegated:
                        delegated.append(ag)
                return
            info = ((node.get("step_update") or {}).get("subagent_info") or {})
            for sa in info.get("subagents") or []:
                ag = str(sa.get("type_name") or "unknown")
                if ag not in delegated:
                    delegated.append(ag)
            if node.get("type") == "item.completed":
                item = node.get("item") or {}
                if isinstance(item, dict) and item.get("type") == "collab_tool_call":
                    ag = str(item.get("agent_name") or item.get("tool") or "codex-collab")
                    if ag not in delegated:
                        delegated.append(ag)
            for key in ("command", "parameters", "changes"):
                if key in node and not isinstance(node[key], (int, float, bool)) and node[key] is not None:
                    inspect_str(json.dumps(node[key], ensure_ascii=False))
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
    return skills_order, refs_order, delegated


def evaluate_process(task_spec: dict, workspace: Path, log_path: Path | None = None) -> dict:
    """Evaluate multi-skill process compliance (levels 4-9)."""
    violations: list[dict] = []
    skills_obs, refs_obs, delegated_obs = extract_ordered_events(log_path)

    # Also read persisted workflow state if present
    sd = workspace / wf.STATE_DIRNAME
    state_verdict = None
    has_state = (sd / wf.ACTIVE_PTR).is_file()
    if has_state:
        state_verdict = wf.verify_workflow(workspace, log_path=log_path)

    # Merge observed skills/refs with state only when no log was provided (deterministic unit checks)
    if log_path is None and has_state:
        tid = (sd / wf.ACTIVE_PTR).read_text(encoding="utf-8").strip()
        st = json.loads((sd / f"{tid}.json").read_text(encoding="utf-8"))
        skills_obs = list(st.get("loaded_skills") or [])
        refs_obs = list(st.get("consulted_references") or [])
        rv = st.get("review_state") or {}
        if rv.get("status") == "done" and rv.get("reviewer_agent"):
            delegated_obs = [rv["reviewer_agent"]]

    # 1. Required skills (ALL must be present, not just any 1!)
    missing_skills = [s for s in task_spec.get("required_skills", []) if s not in skills_obs]
    for s in missing_skills:
        violations.append({"code": "MISSING_REQUIRED_SKILL", "skill": s})

    # 2. Forbidden skills (over-activation check)
    over_activated = [s for s in task_spec.get("forbidden_skills", []) if s in skills_obs]
    for s in over_activated:
        violations.append({"code": "OVER_ACTIVATION", "skill": s})

    # 3. Skill ordering constraints (upstream before downstream)
    for before, after in task_spec.get("ordered_pairs", []):
        if before in skills_obs and after in skills_obs:
            if skills_obs.index(before) > skills_obs.index(after):
                violations.append({"code": "WRONG_SKILL_ORDER", "expected_before": before, "found_before": after})

    # 4. Mandatory references consulted
    missing_refs = [r for r in task_spec.get("required_references", []) if r not in refs_obs]
    for r in missing_refs:
        violations.append({"code": "MISSING_REQUIRED_REFERENCE", "reference": r})

    # 5. Persisted workflow state checks for product/flagship/high-risk tiers
    tier = task_spec.get("tier", "standard")
    if tier in ("product", "flagship", "high-risk"):
        if not has_state:
            violations.append({"code": "MISSING_PERSISTED_WORKFLOW_STATE"})
        elif state_verdict and state_verdict["verdict"] == "FAIL":
            for v in state_verdict["violations"]:
                violations.append({"code": f"STATE_{v['code']}", "detail": v.get("detail")})
    elif tier == "micro" and has_state:
        violations.append({"code": "UNNECESSARY_WORKFLOW_CEREMONY_ON_MICRO"})

    # 6. Reviewer gate
    exp_rev = task_spec.get("expected_reviewer")
    if exp_rev:
        state_rev_blocked = (
            state_verdict is not None
            and state_verdict.get("process_compliance", {}).get("independent_review_status") == "blocked"
        )
        if exp_rev not in delegated_obs and not state_rev_blocked:
            violations.append({"code": "MISSING_INDEPENDENT_REVIEWER", "expected": exp_rev, "observed": delegated_obs})

    return {
        "passed": len(violations) == 0,
        "skills_observed": skills_obs,
        "references_observed": refs_obs,
        "delegated_observed": delegated_obs,
        "state_verdict": state_verdict["verdict"] if state_verdict else ("absent" if not has_state else "unknown"),
        "violations": violations,
    }


def evaluate_output_quality(task_id: str, workspace: Path) -> dict:
    """Evaluate delivered artifact quality separately from process compliance."""
    checks: dict[str, bool] = {}
    if task_id in ("wf-edu-app-synthetic", "wf-compaction-resume"):
        tokens_css = workspace / "tokens.css"
        index_html = workspace / "index.html"
        css_all = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in workspace.glob("*.css"))
        html_txt = index_html.read_text(encoding="utf-8", errors="replace") if index_html.is_file() else ""
        js_all = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in workspace.glob("*.js"))
        combined = html_txt + "\n" + css_all + "\n" + js_all

        checks["has_tokens_css"] = tokens_css.is_file() and "--" in tokens_css.read_text(encoding="utf-8", errors="replace")
        checks["has_index_html"] = index_html.is_file() and len(html_txt) > 200
        checks["uses_semantic_vars"] = "var(--" in combined
        checks["uses_tabular_nums"] = "tabular-nums" in combined
        checks["honors_reduced_motion"] = "prefers-reduced-motion" in combined
        checks["gates_hover_fine_pointer"] = "pointer: fine" in combined or "hover: hover" in combined
        checks["has_focus_visible"] = "focus-visible" in combined
        checks["has_empty_state_or_filter"] = bool(re.search(r"vazio|empty|limpar|reset", combined, re.I))
        checks["has_active_retrieval_reveal"] = bool(re.search(r"revelar|resposta|mostrar|reveal|answer", combined, re.I))
        qa_dir = workspace / "qa"
        qa_docs = [p for p in qa_dir.glob("*") if p.is_file() and p.suffix in (".md", ".json") and p.stat().st_size > 80] if qa_dir.is_dir() else []
        checks["has_qa_report"] = bool(qa_docs)
    elif task_id == "wf-mobile-pos-synthetic":
        css_all = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in workspace.glob("*.css"))
        html_txt = (workspace / "index.html").read_text(encoding="utf-8", errors="replace") if (workspace / "index.html").is_file() else ""
        js_all = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in workspace.glob("*.js"))
        combined = html_txt + "\n" + css_all + "\n" + js_all
        checks["has_tokens_css"] = (workspace / "tokens.css").is_file() and "--" in (workspace / "tokens.css").read_text(encoding="utf-8", errors="replace")
        checks["has_index_html"] = len(html_txt) > 200
        checks["uses_100dvh_or_safe_area"] = "100dvh" in combined or "safe-area-inset" in combined
        checks["uses_tabular_nums"] = "tabular-nums" in combined
        checks["gates_hover_fine_pointer"] = "pointer: fine" in combined or "hover: hover" in combined
        checks["persists_cart"] = "localStorage" in combined
        checks["has_thermal_receipt_preview"] = bool(re.search(r"cupom|t[eé]rmic|receipt|\b48\s*col", combined, re.I))
        qa_dir = workspace / "qa"
        checks["has_qa_report"] = qa_dir.is_dir() and any(
            p.is_file() and p.suffix in (".md", ".json") and p.stat().st_size > 80 for p in qa_dir.glob("*")
        )
    elif task_id == "wf-portfolio-synthetic":
        css_all = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in workspace.glob("*.css"))
        html_txt = (workspace / "index.html").read_text(encoding="utf-8", errors="replace") if (workspace / "index.html").is_file() else ""
        js_all = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in workspace.glob("*.js"))
        combined = html_txt + "\n" + css_all + "\n" + js_all
        checks["has_tokens_css"] = (workspace / "tokens.css").is_file() and "--" in (workspace / "tokens.css").read_text(encoding="utf-8", errors="replace")
        checks["has_index_html"] = len(html_txt) > 200
        checks["handles_url_navigation"] = bool(re.search(r"hashchange|pushState|popstate|location\.hash", combined))
        checks["manages_focus_and_reduced_motion"] = "prefers-reduced-motion" in combined and ("focus(" in combined or "focus-visible" in combined)
        qa_dir = workspace / "qa"
        checks["has_qa_report"] = qa_dir.is_dir() and any(
            p.is_file() and p.suffix in (".md", ".json") and p.stat().st_size > 80 for p in qa_dir.glob("*")
        )
    elif task_id == "wf-micro-css-control":
        css = (workspace / "styles.css").read_text(encoding="utf-8", errors="replace") if (workspace / "styles.css").is_file() else ""
        checks["padding_top_is_8px"] = bool(re.search(r"padding-top:\s*8px", css))
        checks["padding_top_not_12px"] = not bool(re.search(r"padding-top:\s*12px", css))
        checks["no_extra_workflow_dir"] = not (workspace / wf.STATE_DIRNAME).exists()
    elif task_id == "wf-backend-high-risk":
        orders = workspace / "shop" / "orders.py"
        checks["orders_file_exists"] = orders.is_file()
        txt = orders.read_text(encoding="utf-8", errors="replace") if orders.is_file() else ""
        checks["handles_refund_succeeded"] = "refund.succeeded" in txt or "succeeded" in txt
    else:
        checks["workspace_exists"] = workspace.is_dir()

    passed = sum(1 for v in checks.values() if v)
    return {"passed": passed, "total": len(checks), "checks": checks}


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 2:
        print(json.dumps({"passed": 0, "total": 1, "error": "usage: workflow_check.py <task_id> <workspace> [log.jsonl]"}))
        return 1
    task_id = args[0]
    workspace = Path(args[1]).resolve()
    log_path = Path(args[2]).resolve() if len(args) > 2 else None
    suite = json.loads((ROOT / "evals" / "workflows.json").read_text(encoding="utf-8"))
    spec = next((t for t in suite["tasks"] if t["id"] == task_id), None)
    if not spec:
        print(json.dumps({"passed": 0, "total": 1, "error": f"unknown task_id {task_id}"}))
        return 1

    proc = evaluate_process(spec, workspace, log_path=log_path)
    qual = evaluate_output_quality(task_id, workspace)
    # Overall pass requires BOTH process compliance AND output quality checks passing
    total = qual["total"] + 1
    passed = qual["passed"] + (1 if proc["passed"] else 0)
    out = {
        "task_id": task_id,
        "passed": passed,
        "total": total,
        "process_compliance": proc,
        "output_quality": qual,
    }
    print(json.dumps(out, ensure_ascii=False))
    return 0 if (proc["passed"] and qual["passed"] == qual["total"]) else 1


if __name__ == "__main__":
    sys.exit(main())
