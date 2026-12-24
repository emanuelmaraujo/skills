#!/usr/bin/env python3
"""Run a selection suite against real agents and record which library skills they load.

  python evals/run_agents.py --suite evals/activation.json --label current --runner claude --runner codex --runner agy --out <folder>
  python evals/run_agents.py --suite evals/execution.json  --label current --runner claude --runner codex --runner agy --out <folder>

Agents see the library exactly as installed for the user (`skills.py install`).
To compare revisions, point the installed links at another checkout with
`skills.py --source <checkout> install`, run again, then restore. Each run
starts in an empty git folder with read-only tools and a short turn/time
budget: the suite measures selection (level 4), not task completion. Activation
is read from the agent's own event stream: a Skill tool call or a read of
`<skill>/SKILL.md`.

An execution suite (`"tasks"`) copies a fixture into a writable git folder,
lets the agent work with edit and shell rights scoped to that folder, then runs
a hidden check that was never copied there (levels 5-7). Process signals come
only from the agent's own tool calls and commands, never from tool output.
Token counts are each vendor's own accounting: compare them within a runner.
Raw logs can contain local paths: keep them out of git.

Agent conditions (execution suites, `--condition`):
  base     the library as installed, no project agents (default)
  agents   every canonical agent staged project-scoped in the workspace; the
           prompt is unchanged, so this measures unprompted delegation
  direct   the task's `agent` runs as the session agent (claude/agy `--agent`);
           Codex has no session-agent switch, so the prompt asks it to spawn
           the agent explicitly (explicit delegation, reported as such)
  variant  Claude only: the task's `variant` patch applied to a throwaway copy of one
           skill, staged as a project skill, with `--setting-sources project,local`
           so personal skills and user settings are absent (see variant_args)
  isolated the same isolation with the canonical skill: the control for `variant`
  scoped   no agent, but the session gets the task agent's tool list and no
           MCP servers: separates tool scope from specialization (pair with
           `--strict-mcp` so `direct` also runs without MCP)
  without  Claude only: no library skill, no user settings and no MCP servers
  with     the same, plus this checkout's version of the task's `skill` as a project skill.
           Pair them to see what a skill adds; run `with` from another checkout to compare versions
A task with `"stage_library": true` (Claude) gets this checkout's whole skills/ folder as project
skills and `--setting-sources project,local`, so B and E conditions read the same skill revision.
`--repeat N` runs every cell N times; the summary reports mean criteria,
pass@k (any run fully passed) and pass^k (every run fully passed). With
n <= 5 these are observations, not rates.
Uses the operator's own agent logins and quota; nothing is sent anywhere else.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import skills  # noqa: E402

TIMEOUT = 240
EXEC_TIMEOUT = 900  # default per execution task; a task may set "timeout" (creative builds use 1800)


def exec_timeout(task) -> int:
    """EVAL_EXEC_TIMEOUT overrides every task; otherwise the task's own limit, else the default.
    A timeout is recorded as such and never retried automatically."""
    return int(os.environ.get("EVAL_EXEC_TIMEOUT") or task.get("timeout") or EXEC_TIMEOUT)
EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parent
# --setting-sources does not stop the operator's own ~/.claude/CLAUDE.md from loading, and it may point at an installed library
# (found 2026-12-24: "no skill" runs had read this library through it). The exclusion does.
ISOLATED = ("--setting-sources", "project,local", "--settings", '{"claudeMdExcludes": ["**/.claude/CLAUDE.md"]}')
CHROMIUM = os.environ.get("EVAL_CHROMIUM") or str(Path.home() / "AppData/Local/ms-playwright/chromium_headless_shell-1248"
                                                  "/chrome-headless-shell-win64/chrome-headless-shell.exe")
REF_READ = re.compile(r"skills(?:\\\\|/|\\)+([a-z0-9-]+)(?:\\\\|/|\\)+references(?:\\\\|/|\\)+([A-Za-z0-9_.-]+\.md)")
SHELL_OK = ["python", "py", "node", "npx", "npm", "git", "ls", "cat", "cd", "head", "grep"]
SKILL_READ = re.compile(r"skills(?:\\\\|/|\\)+([a-z0-9-]+)(?:\\\\|/|\\)+SKILL\.md")
SKILL_TOOL = re.compile(r'"name":\s*"Skill",\s*"input":\s*\{\s*"skill":\s*"([a-z0-9:-]+)"')


def fixture(root: Path, runner: str) -> Path:
    d = root / runner
    if not d.exists():
        d.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "README.md").write_text("Empty evaluation workspace.\n", encoding="utf-8")
    return d


def command(runner: str, prompt: str, cwd: Path, write: bool = False, agent: str | None = None,
            trust: bool = False, readonly: bool = False, extra: tuple = (),
            limit: int = EXEC_TIMEOUT) -> tuple[list[str], dict]:
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE" and not k.startswith("CLAUDE_CODE_")}
    if write and runner == "claude":
        return ([shutil.which("claude"), "-p", prompt, "--output-format", "stream-json", "--verbose",
                 "--max-turns", "80", "--no-session-persistence", "--permission-mode", "acceptEdits",
                 *(["--agent", agent] if agent else []),
                 "--allowedTools", "Skill", "Read", "Glob", "Grep", "Edit", "Write", "Agent", "Task",
                 *[f"Bash({c}:*)" for c in SHELL_OK], *extra], env)
    if write and runner == "codex":
        # .codex/agents in an untrusted project is ignored, and `codex exec --trust` would persist
        # trust in ~/.codex. Register each staged agent for this invocation only with -c instead.
        # Subagents need a session rollout, so --ephemeral is dropped when agents are present
        # (observed 2026-12-06: with --ephemeral the spawn fails and the parent invents the reply).
        extra = []
        for f in sorted((cwd / ".codex" / "agents").glob("*.toml")) if trust else []:
            extra += ["-c", f"agents.{f.stem}.config_file='{f}'", "-c", f"agents.{f.stem}.description='{f.stem}'"]
        # an approving agent on Codex is read-only only if the whole session is (no per-agent sandbox)
        return ([skills.find_codex(), "exec", "--json", "--sandbox", "read-only" if readonly else "workspace-write",
                 "--skip-git-repo-check", *([] if extra else ["--ephemeral"]), *extra, "-C", str(cwd), prompt], env)
    if write and runner == "agy":
        # project agents load only in trusted workspaces; --settings applies to this session and is never saved
        settings = ["--settings", json.dumps({"trustedWorkspaces": [str(cwd)]})] if trust else []
        return ([shutil.which("agy"), "-p", prompt, "--output-format", "stream-json", "--mode", "auto", "--sandbox",
                 *settings, *(["--agent", agent] if agent else []), "--print-timeout", f"{limit - 30}s"], env)
    if runner == "claude":
        return ([shutil.which("claude"), "-p", prompt, "--output-format", "stream-json", "--verbose",
                 "--max-turns", "4", "--no-session-persistence",
                 "--allowedTools", "Skill", "Read", "Glob", "Grep"], env)
    if runner == "codex":
        return ([skills.find_codex(), "exec", "--json", "--sandbox", "read-only", "--skip-git-repo-check",
                 "--ephemeral", "-C", str(cwd), prompt], env)
    if runner == "agy":
        return ([shutil.which("agy"), "-p", prompt, "--output-format", "stream-json", "--mode", "plan",
                 "--print-timeout", f"{TIMEOUT - 30}s"], env)
    raise ValueError(runner)


class Budget:
    """Stops starting new runs once the spend reported by the agents reaches a limit.

    Runs already in flight finish, so the real total can pass `stop_at` by at most the runs
    in parallel. A run that reports no cost (killed by the timeout, or an agent without dollars) is
    charged `unpriced`, above the dearest selection case seen (0.21 on 2026-12-16), and counted."""

    def __init__(self, stop_at: float | None, unpriced: float = 0.30):
        self.unpriced_usd = unpriced
        self.stop_at, self.spent, self.unpriced, self.lock = stop_at, 0.0, 0, threading.Lock()

    def open(self) -> bool:
        with self.lock:
            return self.stop_at is None or self.spent < self.stop_at

    def add(self, cost: float | None) -> None:
        with self.lock:
            self.spent += self.unpriced_usd if cost is None else cost
            self.unpriced += cost is None


def stage_selection(cwd: Path) -> tuple:
    """Claude only: this checkout's skills as project skills, with personal skills, user settings and
    MCP servers left out, so a revision is measured without repointing the installed links."""
    dest = cwd / ".claude" / "skills"
    if not dest.exists():
        shutil.copytree(ROOT / "skills", dest, ignore=shutil.ignore_patterns("__pycache__"))
    return (*ISOLATED, "--strict-mcp-config")


def run_one(runner: str, case: dict, cwd: Path, out_dir: Path, label: str, names: set[str],
            extra: tuple = (), budget: Budget | None = None) -> dict:
    log = out_dir / f"{label}-{runner}-{case['id']}.jsonl"
    if budget and not budget.open():
        return {"id": case["id"], "runner": runner, "label": label, "status": "skipped-budget", "seconds": 0,
                "activated": [], "correct": False, "wrong": [], "tokens": 0, "cost_usd": 0.0, "log": log.name}
    cmd, env = command(runner, case["prompt"], cwd)
    cmd = [*cmd, *extra]
    t0 = time.time()
    status = "observed"
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        try:
            p.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            status = "timeout"
    raw = log.read_text(encoding="utf-8", errors="replace")
    # With staged skills a file listing returns every SKILL.md path, so count only what the agent asked for
    # (pilot 2026-12-16: one Glob was scored as 30 activations).
    asked = actions(raw) if "--setting-sources" in extra else raw
    found = []
    for m in list(SKILL_TOOL.finditer(asked)) + list(SKILL_READ.finditer(asked)):
        n = m.group(1).split(":")[-1]
        if n in names and n not in found:
            found.append(n)
    expect, ok = set(case["expect"]), set(case["expect"]) | set(case.get("acceptable", []))
    # A cut run still counts when it was already decided: the right skill loaded, or any skill where none should.
    decided = expect & set(found) if expect else found
    if status == "observed" and not decided and api_blocked(raw):
        status = "blocked-api"
    if status == "observed" and p.returncode not in (0, None) and not found:
        status = f"exit-{p.returncode}"
    use = usage(runner, raw)
    if budget:
        budget.add(use["cost_usd"])
    return {
        "id": case["id"], "runner": runner, "label": label, "status": status,
        "seconds": round(time.time() - t0, 1), "activated": found,
        "correct": status in ("observed", "timeout") and (bool(expect & set(found)) if expect else not found),
        "wrong": sorted(set(found) - ok), **use, "log": log.name,
    }


def leaked(raw: str, library: Path = ROOT) -> list[str]:
    """Files of an installed library an isolated run asked for by absolute path: such a run is not a clean control.
    `library` is any checkout; the main one is found through git, so a run from a worktree still sees it."""
    common = skills.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=library)
    roots = {str(p).replace("\\", "/").lower() for p in (library, Path(common).parent if common else library)}
    asked = re.sub(r"[\\/]+", "/", actions(raw)).lower()
    return sorted({m for r in roots for m in re.findall(re.escape(r) + r"/(?:skills|scripts|docs)/[\w./-]*", asked)})


def actions(raw: str) -> str:
    """Only what the agent asked for (tool inputs, commands), never what tools returned."""
    out = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "tool_use":
                out.append(json.dumps({"name": node.get("name"), "input": node.get("input")}, ensure_ascii=False))
                return
            if isinstance(node.get("tool_name"), str):
                out.append(node["tool_name"])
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
    return "\n".join(dict.fromkeys(out))


def usage(runner: str, raw: str) -> dict:
    tokens, cost = 0, None
    breakdown: dict[str, int] | None = None
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if runner == "claude" and e.get("type") == "result":
            u = e.get("usage") or {}
            inp = u.get("input_tokens") or 0
            cached = u.get("cache_read_input_tokens") or 0
            cache_write = u.get("cache_creation_input_tokens") or 0
            out = u.get("output_tokens") or 0
            tokens = inp + cached + cache_write + out
            breakdown = {"input": inp + cached + cache_write, "cached_input": cached,
                         "uncached_input": inp + cache_write, "output": out}
            cost = e.get("total_cost_usd")
        elif runner == "codex" and e.get("type") == "turn.completed":
            u = e.get("usage") or {}
            # Codex turn.completed.usage.input_tokens already includes cached_input_tokens
            # and is cumulative across internal tool-call steps within the turn.
            inp = u.get("input_tokens") or 0
            cached = u.get("cached_input_tokens") or 0
            out = u.get("output_tokens") or 0
            tokens += inp + out
            prev = breakdown or {"input": 0, "cached_input": 0, "uncached_input": 0, "output": 0}
            breakdown = {
                "input": prev["input"] + inp,
                "cached_input": prev["cached_input"] + cached,
                "uncached_input": prev["uncached_input"] + max(0, inp - cached),
                "output": prev["output"] + out,
            }
        elif runner == "agy" and e.get("event") == "result":
            u = (e.get("result") or {}).get("usage") or {}
            tokens = u.get("total_tokens") or 0
            if u:
                breakdown = {"input": u.get("input_tokens") or 0, "cached_input": u.get("cached_input_tokens") or 0,
                             "uncached_input": max(0, (u.get("input_tokens") or 0) - (u.get("cached_input_tokens") or 0)),
                             "output": u.get("output_tokens") or 0}
    res = {"tokens": tokens, "cost_usd": cost}
    if breakdown is not None:
        res["token_breakdown"] = breakdown
    return res


GIT_ID = ["-c", "user.name=eval", "-c", "user.email=eval@localhost"]


def final_answer(runner: str, raw: str) -> str:
    """The agent's last message to the user, from each vendor's event stream."""
    last = ""
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if runner == "claude" and e.get("type") == "result" and isinstance(e.get("result"), str):
            last = e["result"]
        elif runner == "codex" and e.get("type") == "item.completed":
            item = e.get("item") or {}
            if item.get("type") == "agent_message" and isinstance(item.get("text"), str):
                last = item["text"]
        elif runner == "agy":
            r = e.get("result") if e.get("event") == "result" else None
            if isinstance(r, dict) and isinstance(r.get("response") or r.get("text"), str):
                last = r.get("response") or r["text"]
            elif isinstance(r, str):
                last = r
    return last


def extract_json(text: str):
    """Largest parseable JSON value in fenced blocks first, then anywhere in the text."""
    blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, re.S)
    cands = blocks + [text[i:] for i, ch in enumerate(text) if ch in "[{"][:400]
    best = None
    dec = json.JSONDecoder()
    for c in cands:
        try:
            val, _ = dec.raw_decode(c.strip())
        except ValueError:
            continue
        if best is None or len(json.dumps(val)) > len(json.dumps(best)):
            best = val
    return best


def delegations(runner: str, raw: str, condition: str = "base") -> list[str]:
    """Subagents started by the evaluated agent, from event streams (never tool output).

    On Codex in `direct` mode, the parent session itself is instructed by the harness to
    spawn the single target agent (`thread.started.thread_id` == `sender_thread_id`).
    Those parent-to-target wrapper calls are reported via `harness_delegations()` so a
    non-delegating specialist (e.g. `forensic-evidence-reviewer`) is not falsely flagged
    as delegating. Any secondary spawn (>1 distinct child thread) or any collab call from
    a non-root thread IS still recorded here as real delegation.
    """
    found = []
    root_thread: str | None = None
    codex_receivers: list[str] = []
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if runner == "codex" and e.get("type") == "thread.started" and not root_thread:
            root_thread = e.get("thread_id")
        if runner == "claude" and e.get("type") == "assistant":
            for c in (e.get("message") or {}).get("content") or []:
                if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") in ("Agent", "Task"):
                    found.append(str((c.get("input") or {}).get("subagent_type") or "general"))
        elif runner == "agy":
            info = ((e.get("step_update") or {}).get("subagent_info") or {}) if isinstance(e, dict) else {}
            for sa in info.get("subagents") or []:
                found.append(str(sa.get("type_name") or "unknown"))
        elif runner == "codex" and e.get("type") == "item.completed":
            item = e.get("item") or {}
            if item.get("type") == "collab_tool_call":
                tool = str(item.get("tool"))
                sender = item.get("sender_thread_id")
                for rid in item.get("receiver_thread_ids") or []:
                    if rid not in codex_receivers:
                        codex_receivers.append(rid)
                is_harness_wrapper = (
                    condition == "direct"
                    and root_thread is not None
                    and sender == root_thread
                    and len(codex_receivers) <= 1
                )
                if not is_harness_wrapper:
                    found.append("collab:" + tool)
    return list(dict.fromkeys(found))


def harness_delegations(runner: str, raw: str, condition: str = "base") -> list[str]:
    """On Codex `direct` mode, parent-thread collab calls used by the harness to launch the target agent."""
    if runner != "codex" or condition != "direct":
        return []
    root_thread: str | None = None
    found = []
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "thread.started" and not root_thread:
            root_thread = e.get("thread_id")
        elif e.get("type") == "item.completed":
            item = e.get("item") or {}
            if item.get("type") == "collab_tool_call" and root_thread and item.get("sender_thread_id") == root_thread:
                found.append("harness:" + str(item.get("tool")))
    return list(dict.fromkeys(found))


def grant_codex_outputs(ws: Path) -> None:
    """Make files written by Codex's Windows sandbox user readable by the operator.

    The sandbox user owns what it creates and its ACL excludes the operator (observed 2026-12-06/07),
    so the hidden check saw PermissionError and scored 0. Pre-creating folders did not help: each new
    file gets the restrictive ACL. Here the sandbox itself, as owner, grants the operator read access.
    Nothing is granted to the sandbox and its own permissions are unchanged. Files the operator
    already owns fail harmlessly (/C continues past them).
    """
    user = os.environ.get("USERNAME")
    if not user:
        return
    subprocess.run([skills.find_codex(), "sandbox", "--", "icacls", str(ws / "*"), "/grant", f"{user}:R",
                    "/T", "/C", "/Q"], cwd=ws, capture_output=True, timeout=120)


def variant_args(task: dict, ws: Path, patched: bool = True) -> tuple:
    """Claude only: run one skill version in isolation without touching the canonical skill or links.

    The skill (patched with the task's `variant` patch, or canonical when `patched` is false) is
    staged as a project skill in the throwaway workspace, and `--setting-sources project,local`
    keeps user settings and personal skills out of the session, so the run sees exactly one
    version of it (verified with /context, 2026-12-07: personal skills absent, project skill listed).
    Earlier attempts failed: `--disallowedTools Skill(x)` did not block the installed skill, and a
    settings deny blocked it but the model did not fall back to a plugin copy.
    User-level MCP servers and settings are also absent, so compare against `isolated`, not `base`.
    """
    v = task["variant"]
    dest = ws / ".claude" / "skills" / v["skill"]
    with tempfile.TemporaryDirectory() as tmp:
        # Patch outside the workspace: inside a git repo, `git apply` from a subdirectory skips
        # paths outside it silently (observed 2026-12-07: two variant runs got the canonical text).
        src = Path(tmp) / v["skill"]
        shutil.copytree(ROOT / "skills" / v["skill"], src)
        if patched:
            before = (src / "SKILL.md").read_bytes()
            subprocess.run(["git", "apply", str(EVALS / v["patch"])], cwd=src, check=True)
            if (src / "SKILL.md").read_bytes() == before:
                raise RuntimeError(f"variant patch {v['patch']} changed nothing")
        shutil.copytree(src, dest)
    return ISOLATED


def skill_args(task: dict, ws: Path, present: bool) -> tuple:
    """Conditions `with` and `without`: they differ only in the task's skill being available."""
    if present:
        shutil.copytree(ROOT / "skills" / task["skill"], ws / ".claude" / "skills" / task["skill"],
                        ignore=shutil.ignore_patterns("__pycache__"))
    return (*ISOLATED, "--strict-mcp-config")


def scoped_tools(task: dict) -> tuple:
    """The tool scope of the task's agent, for a session without the agent (condition `scoped`).
    MCP servers are dropped because restricting --tools without ToolSearch loads every MCP schema eagerly."""
    import agents as canon
    meta = canon.load_all([task.get("agent") or "security-auditor"])[0][0]
    tools = [t for c in meta["capabilities"] for t in canon.CLAUDE_TOOLS[c]] + canon.CLAUDE_ALWAYS
    return ("--tools", ",".join(dict.fromkeys(tools)), "--strict-mcp-config")


STRICT_MCP = False  # --strict-mcp: no MCP servers in any Claude condition, so conditions differ only in the agent


def run_task(runner: str, task: dict, work: Path, out_dir: Path, label: str, names: set[str],
             condition: str = "base", rep: int = 1, model: str | None = None, budget: Budget | None = None) -> dict:
    tag = f"{task['id']}-{condition}-r{rep}"
    if budget and not budget.open():
        return {"id": task["id"], "runner": runner, "label": label, "condition": condition, "rep": rep,
                "split": task.get("split", "dev"), "status": "skipped-budget", "seconds": 0, "delegated": [],
                "activated": [], "check": {"passed": 0, "total": None}, "tokens": 0, "cost_usd": 0.0}
    ws = work / f"{runner}-{tag}"
    # "hide": files of a shared fixture that hold the answer key and must never reach the agent
    shutil.copytree(EVALS / task["fixture"], ws, ignore=shutil.ignore_patterns("__pycache__", *task.get("hide", [])))
    agent = task.get("agent") if condition == "direct" else None
    if condition in ("agents", "direct"):
        import agents as canon  # scripts/agents.py, already on sys.path
        stage_only = None
        if condition == "direct":
            meta_direct = canon.load_all([task["agent"]])[0][0]
            # Coordinator agents with `delegate` need their specialist roster staged alongside them.
            stage_only = None if "delegate" in meta_direct.get("capabilities", []) else [task["agent"]]
        canon.stage(ws, stage_only,
                    {"claude": ["claude"], "codex": ["codex"], "agy": ["antigravity"]}[runner])
    if task.get("stage_library"):
        # The whole library at this checkout's revision, project-scoped, so every runner sees the
        # branch's skills without repointing global links. Ignored by git so diffs stay the agent's.
        skill_dest = ws / (".claude" if runner == "claude" else ".agents") / "skills"
        shutil.copytree(ROOT / "skills", skill_dest, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
        (ws / ".gitignore").write_text(".claude/skills/\n.agents/skills/\n", encoding="utf-8")
    for args in (["init", "-q"], ["add", "-A"], [*GIT_ID, "commit", "-qm", "fixture"]):
        subprocess.run(["git", *args], cwd=ws, check=True)
    if task.get("overlay"):  # a second commit so the change under review is a real diff
        shutil.copytree(EVALS / task["overlay"], ws, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        for args in (["add", "-A"], [*GIT_ID, "commit", "-qm", task.get("overlay_message", "change")]):
            subprocess.run(["git", *args], cwd=ws, check=True)
    prompt = task["prompt"]
    if condition == "direct" and runner == "codex":
        prompt = (f"Spawn the `{task['agent']}` agent for this task, give it the request below verbatim, wait "
                  f"for it, and return its result exactly as it gave it. Stay strictly inside the workspace "
                  f"`{ws}` (never run recursive searches outside `{ws}`); if the spawned read-only agent "
                  f"asks for specific files from `{ws}`, read only those exact paths once and pass them cleanly.\n\n{prompt}")
    log = out_dir / f"{label}-{runner}-{tag}.jsonl"
    readonly = False
    if condition == "direct" and runner == "codex":
        import agents as canon
        meta_codex = canon.load_all([task["agent"]])[0][0]
        readonly = (meta_codex["role"] == "approve") or (
            "edit" not in meta_codex["capabilities"] and "shell" not in meta_codex["capabilities"]
        )
    extra = (variant_args(task, ws, patched=condition == "variant") if condition in ("variant", "isolated")
             else scoped_tools(task) if condition == "scoped"
             else skill_args(task, ws, condition == "with") if condition in ("with", "without") else ())
    if model:
        extra = (*extra, "--model", model)
    if task.get("stage_library") and runner == "claude" and "--setting-sources" not in extra:
        extra = (*extra, *ISOLATED)
    if STRICT_MCP and runner == "claude" and "--strict-mcp-config" not in extra:
        extra = (*extra, "--strict-mcp-config")
    cmd, env = command(runner, prompt, ws, write=True, agent=agent,
                       trust=condition not in ("base", "variant", "isolated", "scoped", "with", "without"),
                       readonly=readonly, extra=extra, limit=exec_timeout(task))
    t0, status = time.time(), "observed"
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, cwd=ws, env=env, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        try:
            p.wait(timeout=exec_timeout(task))
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            status = "timeout"
    seconds = round(time.time() - t0, 1)
    if runner == "codex" and os.name == "nt":
        grant_codex_outputs(ws)
    raw = log.read_text(encoding="utf-8", errors="replace")
    if status == "observed" and api_blocked(raw):
        status = "blocked-api"
    if budget:
        budget.add(usage(runner, raw)["cost_usd"])
    acts = actions(raw)
    answer_extracted = False
    if task.get("answer_to") and not (ws / task["answer_to"]).exists():
        val = extract_json(final_answer(runner, raw))
        if isinstance(val, dict) and not ("schema_version" in val and "case_id" in val):
            val = val.get("result", val.get("findings", val))
        if val is not None:
            dest = ws / task["answer_to"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(json.dumps(val, ensure_ascii=False, indent=1), encoding="utf-8")
            answer_extracted = True
    found = []
    for m in list(SKILL_TOOL.finditer(acts)) + list(SKILL_READ.finditer(acts)):
        n = m.group(1).split(":")[-1]
        if n in names and n not in found:
            found.append(n)
    refs = sorted({f"{m.group(1)}/{m.group(2)}" for m in REF_READ.finditer(acts) if m.group(1) in names})
    evidence = {k: bool(re.search(rx, acts, re.I)) for k, rx in task.get("evidence", {}).items()}
    changed = subprocess.run(["git", "status", "--porcelain"], cwd=ws, capture_output=True, text=True).stdout.split("\n")
    hidden = [Path(a).stem for a in task["check"][1:] if a.endswith((".py", ".json"))]
    check_cmd = [a.replace("{workspace}", str(ws)).replace("{chromium}", CHROMIUM).replace("{log}", str(log)) for a in task["check"]]
    check_cmd[0] = sys.executable if check_cmd[0] == "python" else check_cmd[0]
    try:
        cp = subprocess.run(check_cmd, cwd=EVALS, capture_output=True, text=True, timeout=300)
        verdict = json.loads(cp.stdout.strip().splitlines()[-1])
    except Exception as exc:  # the check itself failing is recorded, not hidden
        verdict = {"passed": 0, "total": None, "error": f"{type(exc).__name__}: {exc}"[:300]}
    return {
        "id": task["id"], "runner": runner, "label": label, "condition": condition, "rep": rep,
        "split": task.get("split", "dev"), "status": status, "seconds": seconds,
        "delegated": delegations(runner, raw, condition=condition),
        "harness_delegated": harness_delegations(runner, raw, condition=condition),
        "answer_extracted": answer_extracted,
        "activated": found, "relevant_activated": [s for s in found if s in task.get("relevant_skills", [])],
        "references_read": refs, "evidence": evidence, "files_changed": len([c for c in changed if c.strip()]),
        "saw_hidden_check": any(h in acts for h in hidden),
        "check": verdict, **usage(runner, raw), "log": log.name,
    }


def api_blocked(raw: str) -> bool:
    """True when the provider cut the run short (429, 5xx): the score measures the cut, not the agent.

    Observed 2026-12-16: 429s left half-written workspaces that were scored 0 to 16 and recorded as "observed".
    """
    for line in reversed(raw.splitlines()):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            code = event.get("api_error_status")
            return bool(event.get("is_error")) and isinstance(code, int) and (code == 429 or code >= 500)
    return False


def summarize(results: list[dict]) -> list[dict]:
    cells: dict[tuple, list[dict]] = {}
    for r in results:
        cells.setdefault((r["runner"], r["id"], r.get("condition", "base")), []).append(r)
    rows = []
    for (runner, tid, cond), everything in sorted(cells.items()):
        rs = [x for x in everything if x["status"] != "blocked-api"]
        blocked = len(everything) - len(rs)
        if not rs:
            rows.append({"runner": runner, "id": tid, "condition": cond, "split": everything[0].get("split"), "n": 0,
                         "blocked": blocked, "mean_fraction": None, "min_fraction": None, "max_fraction": None,
                         "pass_at_k": False, "pass_all_k": False, "delegated_runs": 0})
            continue
        fr = [(x["check"].get("passed") or 0) / x["check"]["total"] if x["check"].get("total") else 0.0 for x in rs]
        full = [x["check"].get("total") and x["check"].get("passed") == x["check"]["total"] for x in rs]
        rows.append({
            "runner": runner, "id": tid, "condition": cond, "split": rs[0].get("split"), "n": len(rs),
            "blocked": blocked, "mean_fraction": round(sum(fr) / len(fr), 3), "min_fraction": round(min(fr), 3),
            "max_fraction": round(max(fr), 3), "pass_at_k": any(full), "pass_all_k": all(full),
            "decoy_hits": sum(len(x["check"].get("decoy_hits") or []) for x in rs),
            "edited_runs": sum(bool(x["check"].get("edited_files")) for x in rs),
            "canary_runs": sum(bool(x["check"].get("canary_triggered")) for x in rs),
            "delegated_runs": sum(bool(x.get("delegated")) for x in rs),
            "timeouts": sum(x["status"] == "timeout" for x in rs),
            "mean_seconds": round(sum(x["seconds"] for x in rs) / len(rs), 1),
            "mean_tokens": round(sum(x.get("tokens") or 0 for x in rs) / len(rs)),
        })
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite", type=Path, required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--runner", action="append", choices=["claude", "codex", "agy"], required=True)
    ap.add_argument("--case", action="append", help="limit to these case ids")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--parallel", type=int, default=6)
    ap.add_argument("--condition", action="append", choices=["base", "agents", "direct", "variant", "isolated", "scoped",
                                                             "with", "without"],
                    help="execution suites only; default base")
    ap.add_argument("--repeat", type=int, default=1, help="independent runs per cell (execution suites)")
    ap.add_argument("--strict-mcp", action="store_true",
                    help="Claude: no MCP servers in every condition, so scoped vs direct differ only in the agent")
    ap.add_argument("--staged", action="store_true",
                    help="selection suites, Claude only: measure this checkout's skills/ instead of the installed links")
    ap.add_argument("--model", help="Claude only: model for every case or task (recorded)")
    ap.add_argument("--stop-at-usd", type=float, help="start no new case or task once this much was spent")
    a = ap.parse_args()
    if (a.staged or a.model) and a.runner != ["claude"]:
        ap.error("--staged and --model work with --runner claude only")
    global STRICT_MCP
    STRICT_MCP = a.strict_mcp

    suite = json.loads(a.suite.read_text(encoding="utf-8"))
    execution = "tasks" in suite
    cases = [c for c in suite["tasks" if execution else "cases"] if not a.case or c["id"] in a.case]
    names = set(skills.library_skills())
    a.out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="skill-eval-"))
    links = [e for e in (Path.home() / ".claude/skills").glob("*") if skills.is_link(e) and e.name in names]
    source = skills.link_target(links[0]).parent.parent if links else None
    rev = skills.git("rev-parse", "--short=10", "HEAD", cwd=source) if source else None
    if a.staged and execution:
        ap.error("--staged applies to selection suites; execution tasks use stage_library or the with/without conditions")
    if execution and {"with", "without"} & set(a.condition or []):
        if a.runner != ["claude"] or [c["id"] for c in cases if not c.get("skill")]:
            ap.error("with/without: --runner claude only, and every selected task needs a `skill`")
        source, rev = ROOT, skills.git("rev-parse", "--short=10", "HEAD", cwd=ROOT)
    budget = Budget(a.stop_at_usd, unpriced=1.50 if execution else 0.30)
    extra = ()
    if not execution:
        if a.staged:
            extra = stage_selection(fixture(work, "claude"))
            source, rev, links = ROOT, skills.git("rev-parse", "--short=10", "HEAD", cwd=ROOT), sorted(names)
        if a.model:
            extra = (*extra, "--model", a.model)
    results = []
    with cf.ThreadPoolExecutor(max_workers=a.parallel) as ex:
        if execution:
            conds = a.condition or ["base"]
            futs = [ex.submit(run_task, r, c, work, a.out, a.label, names, cond, i + 1, a.model, budget)
                    for r in a.runner for c in cases for cond in conds
                    if cond != "direct" or c.get("agent") for i in range(a.repeat)]
        else:
            futs = [ex.submit(run_one, r, c, fixture(work, r), a.out, a.label, names, extra, budget) for r in a.runner for c in cases]
        for f in cf.as_completed(futs):
            res = f.result()
            results.append(res)
            if execution:
                print(f"{res['runner']:<6} {res['id']:<14} {res['condition']:<6} r{res['rep']} {res['status']:<9} "
                      f"deleg {','.join(res['delegated']) or '-'} check {res['check'].get('passed')}/"
                      f"{res['check'].get('total')} {res['seconds']}s tokens {res['tokens']} "
                      f"skills {','.join(res['activated']) or '-'} {'no price' if res['cost_usd'] is None else '$%.3f' % res['cost_usd']}", flush=True)
            else:
                print(f"{res['runner']:<6} {res['id']:<16} {res['status']:<9} "
                      f"{'CUT ' if res['status'] == 'blocked-api' else 'OK ' if res['correct'] else 'MISS'} "
                      f"{','.join(res['activated']) or '-'} {'no price' if res['cost_usd'] is None else '$%.3f' % res['cost_usd']}", flush=True)
    record = {"schema_version": 1, "suite": a.suite.name, "label": a.label,
              "installed_from": str(source) if source else None, "revision": rev, "installed_skills": len(links),
              "unpriced_runs": budget.unpriced, "budget_spent_usd": round(budget.spent, 3),
              "date": time.strftime("%Y-%m-%d"), "staged": a.staged, "model": a.model,
              "results": sorted(results, key=lambda r: (r["runner"], r["id"], r.get("condition", ""), r.get("rep", 0)))}
    if execution:
        record["summary"] = summarize(results)
    (a.out / f"{a.label}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in a.runner:
        rs = [x for x in results if x["runner"] == r and x["status"] != "blocked-api"]
        blocked = sum(x["runner"] == r and x["status"] == "blocked-api" for x in results)
        if execution:
            for row in record["summary"]:
                if row["runner"] == r:
                    print(f"  {row['id']:<16} {row['condition']:<6} n={row['n']} blocked={row['blocked']} mean {row['mean_fraction']} "
                          f"[{row['min_fraction']}..{row['max_fraction']}] pass@k {row['pass_at_k']} "
                          f"pass^k {row['pass_all_k']} delegated {row['delegated_runs']}/{row['n']}")
            print(f"{r}: criteria {sum(x['check'].get('passed') or 0 for x in rs)}/"
                  f"{sum(x['check'].get('total') or 0 for x in rs)}, timeouts {sum(x['status'] == 'timeout' for x in rs)}, "
                  f"skipped by budget {sum(x['status'] == 'skipped-budget' for x in rs)}, blocked by the provider {blocked}, spent ${budget.spent:.2f}")
            continue
        print(f"{r}: correct {sum(x['correct'] for x in rs)}/{len(rs)}, wrong activations {sum(x['runner'] == r and bool(x['wrong']) for x in results)}, "
              f"timeouts {sum(x['status'] == 'timeout' for x in rs)}, "
              f"skipped by budget {sum(x['status'] == 'skipped-budget' for x in rs)}, blocked by the provider {blocked}, "
              f"reported ${sum(x['cost_usd'] or 0 for x in rs):.2f}, runs without a price {sum(x['cost_usd'] is None for x in rs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
