#!/usr/bin/env python3
"""Cross-platform adaptive discovery, compaction recovery & completion gate hook.

Implements the official stdin/stdout JSON hook contracts for:
  - Claude Code (.claude/settings.local.json): SessionStart, UserPromptSubmit, Stop
  - OpenAI Codex (.codex/hooks.json): SessionStart, UserPromptSubmit, Stop
  - Google Antigravity (.agents/hooks.json): SessionStart, PreInvocation, Stop

Design invariants:
  - Standard library only; <100ms typical execution; fail-open on malformed stdin/runtime errors
    while logging structured diagnostics to `.skills-workflow/hook-errors.jsonl` (or temp dir).
  - Fails closed on `stop` when an active `.skills-workflow/` task is incomplete, missing disk
    evidence, or has a corrupted state file (preventing false completion approval).
  - Zero over-activation: micro tasks emit empty output (no noise).
  - Anti-loop & no-duplicate guards: Antigravity SessionStart injects ACTIVE.md once,
    PreInvocation fires ONLY at invocationNum == 0 (discovery only, no duplicate ACTIVE.md),
    Stop checks continuationActive == false / stop_hook_active == false.
  - Never modifies project source code or global config files.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import skills  # noqa: E402
import workflows as wf  # noqa: E402


def read_stdin_json() -> dict:
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    parsed = json.loads(raw)
    return parsed if isinstance(parsed, dict) else {}


MAX_DISCOVERY_CHARS = 1100


def format_discovery_note(prompt: str, cwd: Path) -> str:
    rep = skills.discover(prompt, project=cwd, top=None)
    if rep["tier"] == "micro":
        return ""
    if not rep["candidates"] and not rep.get("recommended_references"):
        return ""
    wf_py = (ROOT / "scripts" / "workflows.py").as_posix()
    lines = ["[Adaptive Skills Discovery — smallest sufficient set]"]
    if rep.get("active_stage"):
        lines.append(f"Active stage: `{rep['active_stage']}` (already-loaded skills omitted to save context).")
    elif rep["workflow"]:
        surf = f"/{rep['surface_mode']}" if rep.get("surface_mode") else ""
        extra = f" + domains: {', '.join(rep['secondary_domains'])}" if rep.get("secondary_domains") else ""
        lines.append(
            f"Workflow: `{rep['workflow']}` (tier `{rep['tier']}{surf}`{extra}). "
            + (f"Persist state with `python \"{wf_py}\" init`." if rep["tier"] in ("product", "flagship", "high-risk", "deep", "multi-goal") else "")
        )
    if rep.get("composed_stages") and len(rep["composed_stages"]) > 1:
        lines.append(f"Composed focus: {' -> '.join(rep['composed_stages'][:4])}")
    for c in rep["candidates"]:
        desc = c["description"]
        if len(desc) > 150:
            desc = desc[:147].rstrip() + "..."
        lines.append(f"- `{c['skill']}`: {desc}")
    if rep.get("recommended_references"):
        lines.append(f"- Essential refs (read only before deciding): {', '.join(f'`{r}`' for r in rep['recommended_references'])}")
    if rep.get("project_constraints"):
        lines.append(f"- Project guardrails ({rep.get('project_context_source', 'context')}): {'; '.join(rep['project_constraints'][:2])}")
    for cf in rep["plugin_conflicts"][:2]:
        lines.append(f"- Conflict note: {cf['guidance']}")
    # Truncate cleanly on line boundaries so backticks/markdown never break mid-line
    out_lines: list[str] = []
    total = 0
    for ln in lines:
        add = len(ln) + (1 if out_lines else 0)
        if total + add > MAX_DISCOVERY_CHARS and out_lines:
            break
        out_lines.append(ln)
        total += add
    return "\n".join(out_lines)


def read_active_workflow(cwd: Path) -> str:
    active = cwd / wf.STATE_DIRNAME / wf.ACTIVE_MD
    if active.is_file():
        return active.read_text(encoding="utf-8", errors="replace").strip()
    return ""


def log_hook_error(platform: str, event: str, exc: BaseException, cwd: Path | None = None) -> Path | None:
    """Append a structured diagnostic line for hook failures without breaking fail-open."""
    rec = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "platform": platform,
        "event": event,
        "error_type": type(exc).__name__,
        "error": str(exc)[:300],
    }
    target: Path | None = None
    try:
        if cwd and (cwd / wf.STATE_DIRNAME).is_dir():
            target = cwd / wf.STATE_DIRNAME / "hook-errors.jsonl"
        else:
            target = Path(tempfile.gettempdir()) / "skills-adaptive-hook-errors.jsonl"
        with target.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        return None
    return target


def check_workflow_gate(cwd: Path, platform: str = "unknown") -> tuple[bool, str]:
    ptr = cwd / wf.STATE_DIRNAME / wf.ACTIVE_PTR
    if not ptr.is_file():
        return True, ""
    try:
        rep = wf.verify_workflow(cwd)
    except (SystemExit, ValueError, json.JSONDecodeError, OSError) as exc:
        log_hook_error(platform, "stop", exc, cwd)
        return False, f"Active workflow state could not be verified ({type(exc).__name__}: {exc}); run `workflows.py verify` before closing."
    if rep["verdict"] in ("PASS", "BLOCKED"):
        return True, ""
    top_v = "; ".join(f"{v['code']}: {v.get('detail', '')}" for v in rep["violations"][:4])
    return False, f"Active workflow `{rep['task_id']}` failed completion gate ({len(rep['violations'])} violations): {top_v}"


def handle_antigravity(event: str, payload: dict, cwd: Path) -> int:
    if event == "session-start":
        msg = read_active_workflow(cwd)
        out = {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]} if msg else {}
        print(json.dumps(out, ensure_ascii=False))
        return 0
    if event == "pre-invocation":
        if int(payload.get("invocationNum", 0)) != 0:
            print("{}")
            return 0
        prompt = str(payload.get("lastUserInput") or "")
        # ACTIVE.md is already injected by SessionStart; PreInvocation injects adaptive discovery only.
        note = format_discovery_note(prompt, cwd) if prompt else ""
        out = {"injectSteps": [{"systemMessage": {"systemMessage": note}}]} if note else {}
        print(json.dumps(out, ensure_ascii=False))
        return 0
    if event == "stop":
        if payload.get("continuationActive"):
            print(json.dumps({"decision": "allow"}))
            return 0
        ok, reason = check_workflow_gate(cwd, "antigravity")
        if ok:
            print(json.dumps({"decision": "allow"}))
        else:
            print(json.dumps({"decision": "continue", "reason": reason}, ensure_ascii=False))
        return 0
    print("{}")
    return 0


def handle_codex(event: str, payload: dict, cwd: Path) -> int:
    if event == "session-start":
        msg = read_active_workflow(cwd)
        if msg:
            print(msg)
        return 0
    if event == "user-prompt":
        prompt = str(payload.get("prompt") or payload.get("user_prompt") or payload.get("lastUserInput") or "")
        note = format_discovery_note(prompt, cwd) if prompt else ""
        if note:
            print(note)
        return 0
    if event == "stop":
        if payload.get("stop_hook_active"):
            return 0
        ok, reason = check_workflow_gate(cwd, "codex")
        if not ok:
            print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))
            print(reason, file=sys.stderr)
            return 2
        return 0
    return 0


def handle_claude(event: str, payload: dict, cwd: Path) -> int:
    if event == "session-start":
        msg = read_active_workflow(cwd)
        if msg:
            print(msg)
        return 0
    if event == "user-prompt":
        prompt = str(payload.get("prompt") or payload.get("user_prompt") or "")
        note = format_discovery_note(prompt, cwd) if prompt else ""
        if note:
            print(note)
        return 0
    if event == "stop":
        if payload.get("stop_hook_active"):
            return 0
        ok, reason = check_workflow_gate(cwd, "claude")
        if not ok:
            print(reason, file=sys.stderr)
            return 2
        return 0
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--platform", required=True, choices=("claude", "codex", "antigravity"))
    ap.add_argument("--event", required=True, choices=("session-start", "user-prompt", "pre-invocation", "stop"))
    ap.add_argument("--cwd", type=Path, help="override workspace cwd (default: payload.cwd or process cwd)")
    a = ap.parse_args(argv)
    try:
        payload = read_stdin_json()
        raw_cwd = payload.get("cwd")
        cwd = (a.cwd or (Path(raw_cwd) if isinstance(raw_cwd, str) and raw_cwd.strip() else Path.cwd())).resolve()
        if a.platform == "antigravity":
            return handle_antigravity(a.event, payload, cwd)
        if a.platform == "codex":
            return handle_codex(a.event, payload, cwd)
        return handle_claude(a.event, payload, cwd)
    except Exception as exc:
        # Strictly fail open on malformed stdin/runtime errors, while recording a diagnosable entry
        log_hook_error(a.platform, a.event, exc, a.cwd)
        if a.platform == "antigravity":
            print(json.dumps({"decision": "allow"}) if a.event == "stop" else "{}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
