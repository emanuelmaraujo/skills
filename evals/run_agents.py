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
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import skills  # noqa: E402

TIMEOUT = 240
EXEC_TIMEOUT = 900
EVALS = Path(__file__).resolve().parent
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


def command(runner: str, prompt: str, cwd: Path, write: bool = False) -> tuple[list[str], dict]:
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE" and not k.startswith("CLAUDE_CODE_")}
    if write and runner == "claude":
        return ([shutil.which("claude"), "-p", prompt, "--output-format", "stream-json", "--verbose",
                 "--max-turns", "80", "--no-session-persistence", "--permission-mode", "acceptEdits",
                 "--allowedTools", "Skill", "Read", "Glob", "Grep", "Edit", "Write",
                 *[f"Bash({c}:*)" for c in SHELL_OK]], env)
    if write and runner == "codex":
        return ([skills.find_codex(), "exec", "--json", "--sandbox", "workspace-write", "--skip-git-repo-check",
                 "--ephemeral", "-C", str(cwd), prompt], env)
    if write and runner == "agy":
        return ([shutil.which("agy"), "-p", prompt, "--output-format", "stream-json", "--mode", "auto", "--sandbox",
                 "--print-timeout", f"{EXEC_TIMEOUT - 30}s"], env)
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


def run_one(runner: str, case: dict, cwd: Path, out_dir: Path, label: str, names: set[str]) -> dict:
    log = out_dir / f"{label}-{runner}-{case['id']}.jsonl"
    cmd, env = command(runner, case["prompt"], cwd)
    t0 = time.time()
    status = "observed"
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        try:
            p.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            status = "timeout"
    raw = log.read_text(encoding="utf-8", errors="replace")
    found = []
    for m in list(SKILL_TOOL.finditer(raw)) + list(SKILL_READ.finditer(raw)):
        n = m.group(1).split(":")[-1]
        if n in names and n not in found:
            found.append(n)
    if status == "observed" and p.returncode not in (0, None) and not found:
        status = f"exit-{p.returncode}"
    expect, ok = set(case["expect"]), set(case["expect"]) | set(case.get("acceptable", []))
    return {
        "id": case["id"], "runner": runner, "label": label, "status": status,
        "seconds": round(time.time() - t0, 1), "activated": found,
        "correct": bool(expect & set(found)) if expect else not found,
        "wrong": sorted(set(found) - ok), "log": log.name,
    }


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
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if runner == "claude" and e.get("type") == "result":
            u = e.get("usage") or {}
            tokens = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens",
                                                  "cache_creation_input_tokens", "output_tokens"))
            cost = e.get("total_cost_usd")
        elif runner == "codex" and e.get("type") == "turn.completed":
            u = e.get("usage") or {}
            tokens += (u.get("input_tokens") or 0) + (u.get("output_tokens") or 0)
        elif runner == "agy" and e.get("event") == "result":
            tokens = ((e.get("result") or {}).get("usage") or {}).get("total_tokens") or 0
    return {"tokens": tokens, "cost_usd": cost}


def run_task(runner: str, task: dict, work: Path, out_dir: Path, label: str, names: set[str]) -> dict:
    ws = work / f"{runner}-{task['id']}"
    shutil.copytree(EVALS / task["fixture"], ws, ignore=shutil.ignore_patterns("__pycache__"))
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=eval", "-c", "user.email=eval@localhost",
                                                 "commit", "-qm", "fixture"]):
        subprocess.run(["git", *args], cwd=ws, check=True)
    log = out_dir / f"{label}-{runner}-{task['id']}.jsonl"
    cmd, env = command(runner, task["prompt"], ws, write=True)
    t0, status = time.time(), "observed"
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, cwd=ws, env=env, stdout=fh, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        try:
            p.wait(timeout=EXEC_TIMEOUT)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            status = "timeout"
    seconds = round(time.time() - t0, 1)
    raw = log.read_text(encoding="utf-8", errors="replace")
    acts = actions(raw)
    found = []
    for m in list(SKILL_TOOL.finditer(acts)) + list(SKILL_READ.finditer(acts)):
        n = m.group(1).split(":")[-1]
        if n in names and n not in found:
            found.append(n)
    refs = sorted({f"{m.group(1)}/{m.group(2)}" for m in REF_READ.finditer(acts) if m.group(1) in names})
    evidence = {k: bool(re.search(rx, acts, re.I)) for k, rx in task.get("evidence", {}).items()}
    changed = subprocess.run(["git", "status", "--porcelain"], cwd=ws, capture_output=True, text=True).stdout.split("\n")
    check_cmd = [a.replace("{workspace}", str(ws)).replace("{chromium}", CHROMIUM) for a in task["check"]]
    check_cmd[0] = sys.executable if check_cmd[0] == "python" else check_cmd[0]
    try:
        cp = subprocess.run(check_cmd, cwd=EVALS, capture_output=True, text=True, timeout=300)
        verdict = json.loads(cp.stdout.strip().splitlines()[-1])
    except Exception as exc:  # the check itself failing is recorded, not hidden
        verdict = {"passed": 0, "total": None, "error": f"{type(exc).__name__}: {exc}"[:300]}
    return {
        "id": task["id"], "runner": runner, "label": label, "status": status, "seconds": seconds,
        "activated": found, "relevant_activated": [s for s in found if s in task.get("relevant_skills", [])],
        "references_read": refs, "evidence": evidence, "files_changed": len([c for c in changed if c.strip()]),
        "saw_hidden_check": bool(re.search(r"(refund|canvas)_check", acts)),
        "check": verdict, **usage(runner, raw), "log": log.name,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite", type=Path, required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--runner", action="append", choices=["claude", "codex", "agy"], required=True)
    ap.add_argument("--case", action="append", help="limit to these case ids")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--parallel", type=int, default=6)
    a = ap.parse_args()

    suite = json.loads(a.suite.read_text(encoding="utf-8"))
    execution = "tasks" in suite
    cases = [c for c in suite["tasks" if execution else "cases"] if not a.case or c["id"] in a.case]
    names = set(skills.library_skills())
    a.out.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="skill-eval-"))
    links = [e for e in (Path.home() / ".claude/skills").glob("*") if skills.is_link(e) and e.name in names]
    source = skills.link_target(links[0]).parent.parent if links else None
    rev = skills.git("rev-parse", "--short=10", "HEAD", cwd=source) if source else None
    results = []
    with cf.ThreadPoolExecutor(max_workers=a.parallel) as ex:
        if execution:
            futs = [ex.submit(run_task, r, c, work, a.out, a.label, names) for r in a.runner for c in cases]
        else:
            futs = [ex.submit(run_one, r, c, fixture(work, r), a.out, a.label, names) for r in a.runner for c in cases]
        for f in cf.as_completed(futs):
            res = f.result()
            results.append(res)
            if execution:
                print(f"{res['runner']:<6} {res['id']:<14} {res['status']:<9} check {res['check'].get('passed')}/"
                      f"{res['check'].get('total')} {res['seconds']}s tokens {res['tokens']} "
                      f"skills {','.join(res['activated']) or '-'}", flush=True)
            else:
                print(f"{res['runner']:<6} {res['id']:<16} {res['status']:<9} {'OK ' if res['correct'] else 'MISS'} "
                      f"{','.join(res['activated']) or '-'}", flush=True)
    record = {"schema_version": 1, "suite": a.suite.name, "label": a.label,
              "installed_from": str(source) if source else None, "revision": rev, "installed_skills": len(links),
              "date": time.strftime("%Y-%m-%d"), "results": sorted(results, key=lambda r: (r["runner"], r["id"]))}
    (a.out / f"{a.label}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in a.runner:
        rs = [x for x in results if x["runner"] == r]
        if execution:
            print(f"{r}: criteria {sum(x['check'].get('passed') or 0 for x in rs)}/"
                  f"{sum(x['check'].get('total') or 0 for x in rs)}, timeouts {sum(x['status'] == 'timeout' for x in rs)}")
            continue
        print(f"{r}: correct {sum(x['correct'] for x in rs)}/{len(rs)}, wrong activations {sum(bool(x['wrong']) for x in rs)}, "
              f"timeouts {sum(x['status'] == 'timeout' for x in rs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
