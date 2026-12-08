#!/usr/bin/env python3
"""Canonical agents -> native subagent files for Claude Code, Codex and Antigravity.

  python scripts/agents.py check                      validate every agents/<name>/AGENT.md
  python scripts/agents.py build [--out DIR]          write native files (default: build/agents/)
  python scripts/agents.py stage <workspace> [--agent NAME] [--platform P]
                                                      copy native files into a workspace's
                                                      project-scoped folders (evals, isolated tests)
  python scripts/agents.py matrix                     what each capability becomes per platform

One source of truth: agents/<name>/AGENT.md plus agents/_shared/*.md. Generated
files are never edited by hand and never committed. This script installs
nothing into user folders (~/.claude, ~/.codex, ~/.gemini); staging writes only
inside the workspace you name. Standard library only, no network.

Canonical frontmatter (one `key: value` per line; lists as [a, b]):
  name, description, role (investigate|verify|approve|create), capabilities
  (read, web, browser, shell, edit), model_tier (inherit|fast|strong),
  skills_preload, skills_on_demand, isolation (none|worktree), max_turns,
  schema_version (1).

Enforcement differs by platform and is reported, never assumed:
  Claude Code  tools allowlist is enforced; shell can still write files.
  Codex        no per-agent tool allowlist; the shell is also the only read
               tool, and inherited MCP servers can run code. Sandbox and
               approvals come from the parent session: read-only is guaranteed
               only with `--sandbox read-only` on the parent.
  Antigravity  tools allowlist; parent command prefixes and sandbox inherited.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / "agents"
SHARED = AGENTS / "_shared"
SKILLS = ROOT / "skills"
PLATFORMS = ("claude", "codex", "antigravity")
MARKER = ".generated-by-agents-py"

ROLES = {"investigate", "verify", "approve", "create"}
CAPABILITIES = ("read", "web", "browser", "shell", "edit")
TIERS = {"inherit", "fast", "strong"}
REQUIRED = ("name", "description", "role", "capabilities", "model_tier", "skills_preload", "skills_on_demand",
            "isolation", "max_turns", "schema_version")
BODY_SECTIONS = ("## Mission", "## Use when", "## Do not use when", "## Inputs", "## Method", "## Done when",
                 "## Escalate when", "## Limits")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

# Claude Code tool identifiers (code.claude.com/docs/en/sub-agents, checked 2026-12-06).
CLAUDE_TOOLS = {
    "read": ["Read", "Grep", "Glob"],
    "web": ["WebFetch", "WebSearch"],
    "browser": [],  # no built-in browser tool in a CLI subagent; rendering goes through shell (headless Chromium)
    "shell": ["Bash", "PowerShell"],
    "edit": ["Edit", "Write", "NotebookEdit"],
}
CLAUDE_ALWAYS = ["Skill", "TodoWrite"]
CLAUDE_MODEL = {"inherit": "inherit", "fast": "haiku", "strong": "opus"}

# Antigravity custom-agent tool names, validated against the agent registry of agy 1.5.23 on
# 2026-12-06 (an unknown name fails the agent with "tool ... not found in registry"). The session's
# init.tools list is wider: its browser_* tools, open_browser_url and sed_file are rejected for custom
# agents. `view_file` and `read_file` resolve to the same tool (listing both is a name conflict).
# list_dir, find_by_name and grep_search are accepted but were not offered to the model in one probe.
AGY_TOOLS = {
    "read": ["view_file", "list_dir", "find_by_name", "grep_search"],
    "web": ["search_web", "read_url_content"],
    "browser": [],  # no browser tool is accepted for custom agents; rendering goes through the shell
    "shell": ["run_command", "command_status", "send_command_input"],
    "edit": ["write_to_file", "replace_file_content", "multi_replace_file_content"],
}
AGY_REGISTRY = {t for ids in AGY_TOOLS.values() for t in ids} | {"send_message", "finish", "invoke_subagent",
                                                                  "manage_task"}
AGY_ALWAYS = ["send_message", "finish"]
AGY_MODEL = {"inherit": "inherit", "fast": "flash", "strong": "pro"}
CODEX_EFFORT = {"inherit": None, "fast": "low", "strong": "high"}


class AgentError(ValueError):
    pass


def parse(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.S)
    if not m:
        raise AgentError(f"{path}: missing frontmatter")
    meta: dict = {}
    for n, line in enumerate(m.group(1).splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k, sep, v = line.partition(":")
        if not sep or k != k.strip() or not k:
            raise AgentError(f"{path}:{n + 1}: expected `key: value`")
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k] = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
        elif v.startswith('"') and v.endswith('"'):
            meta[k] = json.loads(v)
        elif re.fullmatch(r"-?\d+", v):
            meta[k] = int(v)
        else:
            meta[k] = v
    return meta, m.group(2).strip() + "\n"


def library_skills() -> set[str]:
    return {p.parent.name for p in SKILLS.glob("*/SKILL.md")}


def validate(name: str, meta: dict, body: str, skills: set[str]) -> list[str]:
    errs = []
    for k in REQUIRED:
        if k not in meta:
            errs.append(f"missing `{k}`")
    unknown = set(meta) - set(REQUIRED)
    if unknown:
        errs.append(f"unknown keys {sorted(unknown)} (generators would drop them silently)")
    if meta.get("name") != name or not NAME_RE.match(str(meta.get("name", ""))):
        errs.append("`name` must equal the folder name and be kebab-case")
    d = str(meta.get("description", ""))
    if not 40 <= len(d) <= 500:
        errs.append(f"description length {len(d)} outside 40-500")
    if meta.get("role") not in ROLES:
        errs.append(f"role must be one of {sorted(ROLES)}")
    caps = meta.get("capabilities", [])
    if not isinstance(caps, list) or not set(caps) <= set(CAPABILITIES) or "read" not in caps:
        errs.append(f"capabilities must be a list from {CAPABILITIES} and include read")
    if meta.get("role") == "approve" and ({"edit", "shell"} & set(caps)):
        errs.append("an approving agent cannot have edit or shell (independence and least privilege)")
    if "edit" in caps and meta.get("isolation") != "worktree":
        errs.append("an agent with edit must declare isolation: worktree")
    if meta.get("model_tier") not in TIERS:
        errs.append(f"model_tier must be one of {sorted(TIERS)}")
    if meta.get("isolation") not in ("none", "worktree"):
        errs.append("isolation must be none or worktree")
    if not isinstance(meta.get("max_turns"), int) or not 5 <= meta["max_turns"] <= 200:
        errs.append("max_turns must be an integer in 5..200")
    if meta.get("schema_version") != 1:
        errs.append("schema_version must be 1")
    pre, ond = meta.get("skills_preload", []), meta.get("skills_on_demand", [])
    if not isinstance(pre, list) or not isinstance(ond, list):
        errs.append("skills_preload and skills_on_demand must be lists")
    else:
        if len(pre) > 2:
            errs.append("preload at most 2 skills (each one is injected whole into the subagent context)")
        for s in pre + ond:
            if s not in skills:
                errs.append(f"unknown skill `{s}`")
        if set(pre) & set(ond):
            errs.append("a skill is listed both as preload and on-demand")
    for sec in BODY_SECTIONS:
        if sec not in body:
            errs.append(f"body lacks `{sec}`")
    if "'''" in body:
        errs.append("body cannot contain ''' (Codex TOML literal string)")
    return errs


def load_all(only: list[str] | None = None) -> list[tuple[dict, str]]:
    skills = library_skills()
    out, problems = [], []
    for f in sorted(AGENTS.glob("*/AGENT.md")):
        if f.parent.name.startswith("_") or (only and f.parent.name not in only):
            continue
        try:
            meta, body = parse(f)
        except AgentError as exc:
            problems.append(str(exc))
            continue
        errs = validate(f.parent.name, meta, body, skills)
        problems += [f"agents/{f.parent.name}: {e}" for e in errs]
        out.append((meta, body))
    if problems:
        raise AgentError("\n".join(problems))
    return out


def shared_text() -> str:
    parts = [p.read_text(encoding="utf-8").strip() for p in sorted(SHARED.glob("*.md"))]
    return "\n\n".join(parts) + "\n" if parts else ""


def skills_section(meta: dict, platform: str) -> str:
    pre, ond = meta["skills_preload"], meta["skills_on_demand"]
    lines = ["## Skills", ""]
    if pre:
        # Claude Code injects `skills:` only when the agent runs as a delegated subagent, not as the
        # session agent (`claude --agent`), observed 2026-12-06. Tell the agent how to check.
        how = ("normally preloaded in your context; if you cannot see its text, load it with the Skill tool "
               "before you start" if platform == "claude"
               else "load each one before you start (it is installed as an Agent Skill)")
        lines.append(f"Core knowledge, {how}: " + ", ".join(f"`{s}`" for s in pre) + ".")
    if ond:
        lines.append("Load only when the step needs it, and only the reference that step names: "
                     + ", ".join(f"`{s}`" for s in ond) + ".")
    lines.append("If a skill is not available here, say so in `not_covered` and continue with your own judgment.")
    return "\n".join(lines) + "\n"


def full_body(meta: dict, body: str, platform: str) -> str:
    return f"{body}\n{skills_section(meta, platform)}\n{shared_text()}"


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def to_claude(meta: dict, body: str) -> str:
    tools = [t for c in meta["capabilities"] for t in CLAUDE_TOOLS[c]] + CLAUDE_ALWAYS
    deny = [t for c in CAPABILITIES if c not in meta["capabilities"] for t in CLAUDE_TOOLS[c]]
    lines = ["---", f"name: {meta['name']}", f"description: {yaml_str(meta['description'])}",
             f"tools: {', '.join(dict.fromkeys(tools))}"]
    if deny:
        lines.append(f"disallowedTools: {', '.join(deny)}")
    lines.append(f"model: {CLAUDE_MODEL[meta['model_tier']]}")
    lines.append(f"maxTurns: {meta['max_turns']}")
    if meta["skills_preload"]:
        lines.append("skills:")
        lines += [f"  - {s}" for s in meta["skills_preload"]]
    if meta["isolation"] == "worktree":
        lines.append("isolation: worktree")
    lines += ["---", "", full_body(meta, body, "claude")]
    return "\n".join(lines)


def to_codex(meta: dict, body: str) -> str:
    lines = [f"name = {json.dumps(meta['name'])}", f"description = {json.dumps(meta['description'], ensure_ascii=False)}"]
    effort = CODEX_EFFORT[meta["model_tier"]]
    if effort:
        lines.append(f"model_reasoning_effort = {json.dumps(effort)}")
    lines.append("developer_instructions = '''")
    lines.append(full_body(meta, body, "codex").rstrip("\n"))
    lines.append("'''")
    # No [features] shell_tool = false: Codex has no file-read tool besides the shell, so a
    # read-only agent without it cannot read the repository, and inherited MCP servers (e.g. a
    # node REPL) still execute code (observed 2026-12-06). Read-only is guaranteed on Codex only
    # by running the parent session with --sandbox read-only; otherwise it is behavioral.
    return "\n".join(lines) + "\n"


def to_antigravity(meta: dict, body: str) -> str:
    tools = [t for c in meta["capabilities"] for t in AGY_TOOLS[c]] + AGY_ALWAYS
    lines = ["---", f"name: {meta['name']}", f"description: {yaml_str(meta['description'])}",
             "tools:"] + [f"  - {t}" for t in dict.fromkeys(tools)]
    lines += ["subagent: true", "mainAgent: true", f"model: {AGY_MODEL[meta['model_tier']]}",
              f"commandExecutionPolicy: {'sandbox' if 'shell' in meta['capabilities'] else 'off'}",
              "---", "", full_body(meta, body, "antigravity")]
    return "\n".join(lines)


RENDER = {"claude": (to_claude, "{n}.md"), "codex": (to_codex, "{n}.toml"), "antigravity": (to_antigravity, "{n}.md")}
STAGE_DIRS = {"claude": ".claude/agents", "codex": ".codex/agents", "antigravity": ".agents/agents"}


def build(out: Path, only: list[str] | None = None, platforms=PLATFORMS) -> list[Path]:
    written = []
    for meta, body in load_all(only):
        for p in platforms:
            fn, pattern = RENDER[p]
            dest = out / p / pattern.format(n=meta["name"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(fn(meta, body), encoding="utf-8", newline="\n")
            written.append(dest)
    return written


def stage(workspace: Path, only: list[str] | None, platforms) -> list[Path]:
    ws = workspace.resolve()
    home = Path.home().resolve()
    if ws == home or ws in home.parents:
        raise AgentError("refusing to stage into the home folder or above it: pick a workspace")
    written = []
    for meta, body in load_all(only):
        for p in platforms:
            fn, pattern = RENDER[p]
            dest = ws / STAGE_DIRS[p] / pattern.format(n=meta["name"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(fn(meta, body), encoding="utf-8", newline="\n")
            written.append(dest)
    return written


def matrix() -> str:
    rows = ["| capability | Claude Code | Codex | Antigravity |", "| --- | --- | --- | --- |"]
    notes = {
        "read": ("tools allowlist (enforced; any path the user can read)", "through the shell or MCP", "tools allowlist (read_file at runtime)"),
        "web": ("WebFetch, WebSearch (enforced)", "inherited from session", "search_web, read_url_content"),
        "browser": ("none built in; headless Chromium via shell", "inherited from session",
                    "none accepted for custom agents; headless Chromium via shell"),
        "shell": ("Bash, PowerShell (enforced on/off; commands not restricted)", "needed to read files; only the parent sandbox limits it",
                  "run_command + commandExecutionPolicy"),
        "edit": ("Edit, Write, NotebookEdit (enforced on/off)", "cannot be removed per agent (parent sandbox decides)",
                 "write_to_file, replace_file_content, multi_replace_file_content"),
    }
    for c in CAPABILITIES:
        rows.append(f"| {c} | " + " | ".join(notes[c]) + " |")
    return "\n".join(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    b = sub.add_parser("build")
    b.add_argument("--out", type=Path, default=ROOT / "build" / "agents")
    s = sub.add_parser("stage")
    s.add_argument("workspace", type=Path)
    s.add_argument("--agent", action="append")
    s.add_argument("--platform", action="append", choices=PLATFORMS)
    sub.add_parser("matrix")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "check":
            agents = load_all()
            print(f"Validated {len(agents)} agents, 0 errors.")
        elif a.cmd == "build":
            if a.out.exists() and any(a.out.iterdir()):
                if not (a.out / MARKER).exists():
                    raise AgentError(f"{a.out} is not empty and was not written by this script; pick another --out")
                shutil.rmtree(a.out)
            files = build(a.out)
            (a.out / MARKER).write_text("generated by scripts/agents.py; safe to delete\n", encoding="utf-8")
            print(f"Wrote {len(files)} files under {a.out}")
        elif a.cmd == "stage":
            files = stage(a.workspace, a.agent, a.platform or PLATFORMS)
            print("\n".join(str(f) for f in files))
        elif a.cmd == "matrix":
            print(matrix())
    except AgentError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
