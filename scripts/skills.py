#!/usr/bin/env python3
"""Install, diagnose and route this Agent Skills library across agents.

  python scripts/skills.py doctor [--agent NAME] [--project DIR] [--probe] [--json]
  python scripts/skills.py install [--agent NAME] [--profile P | --skill S] [--dry-run]
  python scripts/skills.py uninstall [--agent NAME] [--skill S] [--dry-run]
  python scripts/skills.py focus --profile P [--project DIR] [--suppress-plugin-overlaps] [--clear] [--dry-run]
  python scripts/skills.py recommend-profile [--project DIR] [--json]
  python scripts/skills.py discover "task prompt" [--project DIR] [--top N] [--json]
  python scripts/skills.py compact-index [--json]
  python scripts/skills.py route "task description" [--top N] [--json]
  python scripts/skills.py route-check [--head N]
  python scripts/skills.py lint-activation [--json]
  python scripts/skills.py lint-references [--json]
  python scripts/skills.py catalog [--check]

One source of truth: every agent gets a link (junction on Windows, symlink
elsewhere) back to `skills/<name>` in this checkout, so nothing is copied and
nothing goes stale except the checkout itself. Entries that this library did
not create (real folders, links to other places, other vendors' skills) are
never modified. Standard library only; no network access.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_skill_references as shared_refs  # noqa: E402

CODE_ROOT = Path(__file__).resolve().parents[1]
ROOT = CODE_ROOT  # the checkout agents link to; `--source` can point at another clone
SKILLS_DIR = ROOT / "skills"
LIBRARY_FILE = CODE_ROOT / "library.json"
README = CODE_ROOT / "README.md"
IS_WINDOWS = os.name == "nt"

NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
PORTABLE_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_MAX, DESCRIPTION_MAX, BODY_LINES_MAX = 64, 1024, 500

# Where each agent looks for user-level skills, from vendor documentation checked
# on 2026-12-03 plus what the agents were observed to do on Windows (see
# docs/skill-lifecycle.md). `method` is how `install` exposes the library:
#   link     — one junction/symlink per skill in `install_dir`;
#   manifest — one entry in the agent's own JSON manifest pointing at skills/.
# `reads` lists every user-level directory the agent scans (duplicates, shadowing).
# `follows_links` False means links in those folders are invisible to the agent.
AGENTS = {
    "claude": {
        "label": "Claude Code",
        "method": "link",
        "install_dir": "~/.claude/skills",
        "reads": ["~/.claude/skills"],
        "follows_links": True,
        "project_dir": ".claude/skills",
        "listing_budget": "1% of the context window (skillListingBudgetFraction); least-used descriptions dropped first; "
                          "skillOverrides name-only per project (see `focus`)",
        "docs": "https://code.claude.com/docs/en/skills",
    },
    "codex": {
        "label": "OpenAI Codex",
        "method": "link",
        "install_dir": "~/.agents/skills",
        "reads": ["~/.agents/skills", "~/.codex/skills"],
        "follows_links": True,
        "project_dir": ".agents/skills",
        "listing_budget": "2% of the context window (8,000 chars if unknown); descriptions shortened, then skills omitted; "
                          "skills.max_context_tokens and [[skills.config]] enabled=false in config.toml",
        "docs": "https://learn.chatgpt.com/docs/build-skills",
    },
    "gemini": {
        "label": "Gemini CLI",
        "method": "link",
        "install_dir": "~/.agents/skills",
        "reads": ["~/.gemini/skills", "~/.agents/skills"],
        "follows_links": True,  # its own `skills link` creates junctions on Windows
        "project_dir": ".agents/skills",
        "listing_budget": "not documented; /skills disable NAME --scope workspace",
        "docs": "https://geminicli.com/docs/cli/skills/",
    },
    "antigravity": {
        "label": "Google Antigravity",
        "method": "manifest",
        "manifest": "~/.gemini/config/skills.json",
        "install_dir": "~/.gemini/config/skills",
        # ~/.agents/skills is not documented but the agy CLI read it (real folders only) on 2026-12-03.
        "reads": ["~/.gemini/config/skills", "~/.gemini/antigravity-cli/skills", "~/.gemini/skills", "~/.agents/skills"],
        "follows_links": False,  # junctions were ignored on 2026-12-03; symlinks untested
        "project_dir": ".agents/skills",
        "listing_budget": "20,000 tokens shared with subagents, workflows and MCP tools; largest items become name-only",
        "docs": "https://antigravity.google/docs/skills",
    },
}

# --------------------------------------------------------------------------- library


def read_frontmatter(skill_md: Path) -> tuple[dict, str, list[str]]:
    """Return (fields, body, errors). Handles the flat `key: value` subset used here."""
    try:
        text = skill_md.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except (OSError, UnicodeError) as exc:
        return {}, "", [f"unreadable: {exc}"]
    if not text.startswith("---\n") or "\n---\n" not in text[3:]:
        return {}, text, ["missing frontmatter delimited by ---"]
    head, body = text[4:].split("\n---\n", 1)
    fields: dict = {}
    errors: list[str] = []
    current = None
    for line in head.split("\n"):
        if not line.strip():
            continue
        if line.startswith((" ", "\t")) and current:
            fields[current] = fields[current] if isinstance(fields[current], dict) else {}
            k, _, v = line.strip().partition(":")
            fields[current][k.strip()] = v.strip().strip("\"'")
            continue
        key, sep, value = line.partition(":")
        if not sep:
            errors.append(f"unparseable frontmatter line: {line[:60]}")
            continue
        key = key.strip()
        if key in fields:
            errors.append(f"duplicate key: {key}")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[key] = value
        current = key
    return fields, body, errors


def library_skills(include_hash: bool = True) -> dict[str, dict]:
    out = {}
    for md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        fields, body, errors = read_frontmatter(md)
        out[md.parent.name] = {
            "path": md.parent,
            "fields": fields,
            "description": str(fields.get("description", "")),
            "body_lines": body.count("\n") + 1,
            "body_chars": len(body),
            "errors": errors,
            "hash": tree_hash(md.parent) if include_hash else "",
        }
    return out


def load_library() -> dict:
    return json.loads(LIBRARY_FILE.read_text(encoding="utf-8"))


def tree_hash(folder: Path) -> str:
    """Content hash of a skill folder, CRLF-normalized, ignoring caches."""
    h = hashlib.sha256()
    for f in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        h.update(f.relative_to(folder).as_posix().encode())
        h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def compat_issues(name: str, info: dict) -> list[str]:
    f, issues = info["fields"], list(info["errors"])
    if f.get("name") != name:
        issues.append(f"name '{f.get('name')}' differs from folder")
    if not NAME_RE.match(name) or len(name) > NAME_MAX:
        issues.append(f"name must be lowercase-hyphenated and <= {NAME_MAX} chars")
    desc = info["description"]
    if not desc:
        issues.append("empty description (Codex reports an error; Gemini skips the skill)")
    elif len(desc) > DESCRIPTION_MAX:
        issues.append(f"description {len(desc)} chars > {DESCRIPTION_MAX} (Codex cuts the catalog entry)")
    extra = set(f) - PORTABLE_FIELDS
    if extra:
        issues.append(f"non-portable fields {sorted(extra)} (claude.ai and the Skills API reject them)")
    if info["body_lines"] > BODY_LINES_MAX:
        issues.append(f"SKILL.md body {info['body_lines']} lines > {BODY_LINES_MAX}: move detail to references/")
    return issues


def git(*args: str, cwd: Path | None = None) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(cwd or ROOT), *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def source_state() -> dict:
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    state = {
        "path": str(ROOT),
        "branch": branch,
        "commit": git("rev-parse", "--short=10", "HEAD"),
        "dirty_skill_files": [l[3:] for l in (git("status", "--porcelain", "--", "skills") or "").splitlines() if "__pycache__" not in l],
    }
    lib = load_library() if LIBRARY_FILE.exists() else {}
    main = lib.get("default_branch", "main")
    upstream = f"origin/{main}"
    if git("rev-parse", "--verify", "--quiet", upstream):
        counts = git("rev-list", "--left-right", "--count", f"{upstream}...HEAD")
        if counts:
            behind, ahead = (int(x) for x in counts.split())
            state["vs_" + upstream.replace("/", "_")] = {"behind": behind, "ahead": ahead}
    return state


# --------------------------------------------------------------------------- links


def expand(p: str, home: Path) -> Path:
    return home / p[2:] if p.startswith("~/") else Path(p)


def norm(p: Path | str) -> str:
    s = str(p)
    if s.startswith("\\\\?\\"):
        s = s[4:]
    return os.path.normcase(os.path.normpath(s))


def is_link(p: Path) -> bool:
    return p.is_symlink() or (hasattr(os.path, "isjunction") and os.path.isjunction(p))


def link_target(p: Path) -> Path | None:
    try:
        raw = os.readlink(p)
    except OSError:
        return None
    raw = raw[4:] if raw.startswith("\\\\?\\") else raw
    t = Path(raw)
    return t if t.is_absolute() else (p.parent / t)


def make_link(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    if IS_WINDOWS:
        try:
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
            return
        except (ImportError, OSError):
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True)
            if r.returncode != 0:
                raise OSError(r.stderr.strip() or r.stdout.strip())
            return
    os.symlink(target, link, target_is_directory=True)


def remove_link(link: Path) -> None:
    if not is_link(link):
        raise RuntimeError(f"refusing to remove non-link {link}")
    if IS_WINDOWS and not link.is_symlink():
        os.rmdir(link)  # removes the junction only, never the target
    else:
        link.unlink()


def known_roots() -> set[str]:
    """This checkout plus its git worktrees: links into any of them are ours."""
    roots = {norm(ROOT)}
    for line in (git("worktree", "list", "--porcelain") or "").splitlines():
        if line.startswith("worktree "):
            roots.add(norm(Path(line[9:])))
    return roots


def classify(entry: Path, lib: dict, roots: set[str]) -> dict:
    name = entry.name
    row = {"name": name, "path": str(entry)}
    if is_link(entry):
        target = link_target(entry)
        row["target"] = str(target) if target else None
        ours = target is not None and target.name == name and norm(target.parent.parent) in roots and target.parent.name == "skills"
        if target is None or not (target / "SKILL.md").exists():
            row["kind"] = "broken-link" if ours else "foreign-broken-link"
        elif ours:
            row["kind"] = "managed" if norm(target.parent.parent) == norm(ROOT) else "managed-other-worktree"
        else:
            row["kind"] = "foreign-link"
    elif (entry / "SKILL.md").exists():
        if name in lib:
            row["kind"] = "copy-identical" if tree_hash(entry) == lib[name]["hash"] else "copy-diverged"
        else:
            row["kind"] = "external"
    else:
        row["kind"] = "not-a-skill"
    if row["kind"] in ("managed", "managed-other-worktree", "copy-identical", "copy-diverged", "external"):
        try:
            (entry / "SKILL.md").open("rb").close()
        except OSError as exc:
            row["kind"], row["error"] = "unreadable", str(exc)
    return row


def scan_dir(d: Path, lib: dict, roots: set[str]) -> list[dict]:
    if not d.is_dir():
        return []
    return [classify(e, lib, roots) for e in sorted(d.iterdir()) if not e.name.startswith(".") and (e.is_dir() or is_link(e))]


# --------------------------------------------------------------------------- probes


def find_codex() -> str | None:
    exe = os.environ.get("CODEX_BIN") or shutil.which("codex")
    if exe or not IS_WINDOWS:
        return exe
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-AppxPackage OpenAI.Codex).InstallLocation"],
                       capture_output=True, text=True)
    cand = Path(r.stdout.strip()) / "app" / "resources" / "codex.exe" if r.stdout.strip() else None
    return str(cand) if cand and cand.exists() else None


def codex_omit_descriptions_flag(exe: str) -> bool | None:
    """Read-only check whether Codex `omit_skill_descriptions` feature flag is active."""
    try:
        r = subprocess.run([exe, "features", "list"], capture_output=True, text=True, encoding="utf-8", timeout=30)
        for line in r.stdout.splitlines():
            parts = line.split()
            if parts and parts[0] == "omit_skill_descriptions":
                return parts[-1].lower() == "true"
    except (OSError, subprocess.TimeoutExpired):
        return None
    return None


def probe_codex() -> dict:
    """Exact: renders the model-visible prompt (no model call)."""
    exe = find_codex()
    if not exe:
        return {"status": "agent-not-found", "description_visibility": "unverifiable"}
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([exe, "debug", "prompt-input", "probe"], capture_output=True, text=True, encoding="utf-8", cwd=tmp, timeout=120)
    raw = r.stdout
    try:
        items = json.loads(raw[raw.find("["):])
        text = next(c["text"] for it in items for c in it.get("content", []) if "<skills_instructions>" in c.get("text", ""))
    except (ValueError, StopIteration, KeyError, TypeError):
        return {"status": "probe-failed", "description_visibility": "unverifiable", "detail": (r.stderr or raw)[:300]}
    visible: dict[str, list[str]] = {}
    for n, d in re.findall(r"^- ([A-Za-z0-9:_.-]+): (.*)$", text, re.M):
        desc_clean = re.sub(r"\s*\(file: \S+\)$", "", d).strip()
        visible.setdefault(n, []).append(desc_clean)
    return {"status": "exact", "description_visibility": "exact", "method": "codex debug prompt-input",
            "omit_skill_descriptions_flag": codex_omit_descriptions_flag(exe),
            "visible": visible, "listing_chars": len(text)}


def probe_claude() -> dict:
    """Exact names from the session init event; descriptions are NOT exposed by init (unverifiable)."""
    exe = shutil.which("claude")
    if not exe:
        return {"status": "agent-not-found", "description_visibility": "unverifiable"}
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE" and not k.startswith("CLAUDE_CODE_")}
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.Popen([exe, "-p", "ok", "--output-format", "stream-json", "--verbose", "--max-turns", "1"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=tmp, env=env, text=True, encoding="utf-8")
        names = None
        try:
            for _ in range(40):
                line = p.stdout.readline()
                if not line:
                    break
                ev = json.loads(line)
                if ev.get("type") == "system" and ev.get("subtype") == "init":
                    names = ev.get("skills") or []
                    break
        finally:
            p.kill()
            p.wait()
    if names is None:
        return {"status": "probe-failed", "description_visibility": "unverifiable"}
    return {
        "status": "names-only",
        "description_visibility": "unverifiable",
        "method": "claude -p init event (names only; description truncation/eviction not exposed)",
        "visible": {n: [""] for n in names},
    }


def probe_antigravity() -> dict:
    """Model-reported: asks agy to list the skill names in its context (one short model call)."""
    exe = shutil.which("agy")
    if not exe:
        return {"status": "agent-not-found", "description_visibility": "unverifiable"}
    prompt = ("Without using any tool: list every skill name you see in your available skills list, "
              "comma-separated, nothing else.")
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([exe, "-p", prompt, "--output-format", "json"], capture_output=True, text=True,
                           encoding="utf-8", cwd=tmp, timeout=300)
    try:
        text = json.loads(r.stdout).get("response", "")
    except ValueError:
        return {"status": "probe-failed", "description_visibility": "unverifiable", "detail": r.stdout[:300]}
    names = [n.strip(" `*-.") for n in re.split(r"[,\n]", text) if n.strip(" `*-.")]
    return {"status": "model-reported", "description_visibility": "unverifiable",
            "method": "agy -p (model-reported names only)", "visible": {n: [""] for n in names}}


def probe_gemini() -> dict:
    exe = shutil.which("gemini")
    if not exe:
        return {"status": "agent-not-found", "description_visibility": "unverifiable"}
    r = subprocess.run([exe, "skills", "list"], capture_output=True, text=True, timeout=120)
    names = re.findall(r"^\s*[-*]?\s*([a-z0-9][a-z0-9-]+)\b", r.stdout, re.M)
    return {"status": "cli-listed", "description_visibility": "unverifiable",
            "method": "gemini skills list (names only)", "visible": {n: [""] for n in names}}


def manifest_entry_path(raw: str, home: Path) -> Path | None:
    if raw.startswith("~/"):
        return home / raw[2:]
    p = Path(raw)
    return p if p.is_absolute() else None  # workspace-relative entries are not ours


def manifest_state(spec: dict, home: Path, roots: set[str]) -> dict:
    path = expand(spec["manifest"], home)
    state = {"path": str(path), "exists": path.exists(), "entries": 0, "ours_current": False, "ours_stale": [], "covers": []}
    if not path.exists():
        return state
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data.get("entries", []) if isinstance(data, dict) else None
        if not isinstance(entries, list):
            raise ValueError("entries is not a list")
    except ValueError as exc:
        state["error"] = f"unreadable manifest: {exc}"
        return state
    state["entries"] = len(entries)
    names = sorted(library_skills())
    for e in entries:
        p = manifest_entry_path(e.get("path", ""), home) if isinstance(e, dict) else None
        if p is None or p.name != "skills" or norm(p.parent) not in roots:
            continue
        if norm(p) != norm(SKILLS_DIR):
            state["ours_stale"].append(e["path"])
            continue
        inc, exc_ = e.get("include_only"), e.get("exclude") or []
        covered = [n for n in names if (not inc or any(re.fullmatch(x, n) for x in inc))
                   and not any(re.fullmatch(x, n) for x in exc_)]
        state["ours_current"] = True
        state["covers"] = sorted(set(state["covers"]) | set(covered))
    return state


def write_manifest(spec: dict, home: Path, roots: set[str], names: list[str] | None, dry: bool) -> None:
    """Add, update or (names=None) remove this library's entry; every other entry is preserved."""
    path = expand(spec["manifest"], home)
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(data, dict) or not isinstance(data.get("entries", []), list):
        raise SystemExit(f"{path} is not a manifest this tool understands; left untouched")
    keep = []
    for e in data.get("entries", []):
        p = manifest_entry_path(e.get("path", ""), home) if isinstance(e, dict) else None
        if not (p is not None and p.name == "skills" and norm(p.parent) in roots):
            keep.append(e)
    if names:
        entry = {"path": SKILLS_DIR.as_posix()}
        if set(names) != set(library_skills()):
            entry["include_only"] = [re.escape(n) for n in sorted(names)]
        keep.append(entry)
    new = dict(data, entries=keep)
    if new == data:
        return
    print(("update  " if names else "remove  ") + f"{path} entry for {SKILLS_DIR.as_posix()}")
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- doctor


# Known functional overlaps between popular external plugins and this library (read-only audit).
KNOWN_EXTERNAL_OVERLAPS = {
    "web-perf": "web-performance-engineer",
    "a11y-debugging": "web-accessibility-audit",
    "react-best-practices": "premium-dashboard-builder",
    "ai-sdk": "ai-solution-design",
    "build-agents": "ai-solution-design",
    "verification": "frontend-visual-qa",
    "client-side-security": "web-security-review",
}

# Approximate listing-char threshold where 1-2% context budgets begin dropping/truncating descriptions.
LISTING_BUDGET_WARN_CHARS = 8000


def scan_plugin_skills(agent: str, home: Path) -> list[str]:
    """Read-only inventory of installed plugin skills for an agent (never mutates anything)."""
    found: set[str] = set()
    if agent == "antigravity":
        pdir = home / ".gemini" / "config" / "plugins"
        if pdir.is_dir():
            for md in pdir.glob("*/skills/*/SKILL.md"):
                found.add(md.parent.name)
    elif agent == "claude":
        pdir = home / ".claude" / "plugins" / "cache"
        if pdir.is_dir():
            for md in pdir.glob("*/*/*/skills/*/SKILL.md"):
                found.add(md.parent.name)
    return sorted(found)


def project_focus_state(project: Path | None, lib: dict) -> dict:
    """Read-only check of whether a project configures Claude Code skillOverrides / skills-focus."""
    if project is None:
        return {"checked": False}
    proj = project.resolve()
    settings_path = proj / ".claude" / "settings.local.json"
    record_path = proj / ".claude" / "skills-focus.json"
    out: dict = {
        "checked": True,
        "project": str(proj),
        "focus_active": False,
        "profiles": [],
        "described_library_skills": len(lib),
        "name_only_library_skills": 0,
        "estimated_listing_chars": sum(len(n) + len(i["description"]) + 4 for n, i in lib.items()),
    }
    if settings_path.is_file():
        try:
            settings = json.loads(settings_path.read_text(encoding="utf-8"))
        except ValueError:
            out["error"] = "unreadable .claude/settings.local.json"
            return out
        overrides = settings.get("skillOverrides") if isinstance(settings, dict) else {}
        if isinstance(overrides, dict):
            name_only = [n for n in lib if overrides.get(n) == "name-only"]
            off = [n for n in lib if overrides.get(n) == "off"]
            described = [n for n in lib if n not in name_only and n not in off]
            out["name_only_library_skills"] = len(name_only)
            out["off_library_skills"] = len(off)
            out["described_library_skills"] = len(described)
            out["focus_active"] = len(name_only) > 0 or len(off) > 0
            out["estimated_listing_chars"] = (
                sum(len(n) + len(lib[n]["description"]) + 4 for n in described)
                + sum(len(n) + 4 for n in name_only)
            )
    if record_path.is_file():
        try:
            rec = json.loads(record_path.read_text(encoding="utf-8"))
            out["profiles"] = rec.get("profiles", [])
        except ValueError:
            pass
    return out


def doctor(agents: list[str], home: Path, probe: bool, project: Path | None = None) -> dict:
    lib = library_skills()
    roots = known_roots()
    names = sorted(lib)
    library = load_library()
    grouped = [s for g in library["groups"] for s in g["skills"]]
    listing_chars = sum(len(n) + len(i["description"]) + 4 for n, i in lib.items())
    over_antigravity_len = sorted(n for n, i in lib.items() if len(i["description"]) > 295)
    report: dict = {
        "source": source_state(),
        "library": {
            "skills": len(names),
            "format_issues": {n: compat_issues(n, i) for n, i in lib.items() if compat_issues(n, i)},
            "ungrouped": sorted(set(names) - set(grouped)),
            "grouped_but_missing": sorted(set(grouped) - set(names)),
            "grouped_twice": sorted(n for n, c in Counter(grouped).items() if c > 1),
            "shared_reference_drift": shared_reference_drift(),
            "listing_chars": listing_chars,
            "descriptions_over_295": over_antigravity_len,
            "budget_over_8k_chars": listing_chars > LISTING_BUDGET_WARN_CHARS,
        },
        "project_focus": project_focus_state(project, lib),
        "agents": {},
    }
    probes = {"claude": probe_claude, "codex": probe_codex, "gemini": probe_gemini, "antigravity": probe_antigravity}
    ok_kinds = ("managed", "copy-identical")
    degraded_reasons: list[str] = []
    for agent in agents:
        spec = AGENTS[agent]
        dirs = {d: scan_dir(expand(d, home), lib, roots) for d in spec["reads"]}
        if not spec["follows_links"]:
            for rows in dirs.values():
                for r in rows:
                    if "link" in r["kind"] or r["kind"].startswith("managed"):
                        r["kind"] = "invisible-link"
        sources: dict[str, list[str]] = {}
        for d, rows in dirs.items():
            for r in rows:
                if r["kind"] not in ("not-a-skill", "invisible-link", "broken-link", "foreign-broken-link"):
                    sources.setdefault(r["name"], []).append(d)
        a = {"label": spec["label"], "method": spec["method"], "listing_budget": spec["listing_budget"]}
        if spec["method"] == "manifest":
            m = manifest_state(spec, home, roots)
            for n in m["covers"]:
                sources.setdefault(n, []).append(spec["manifest"])
            ours = set(m["covers"]) if m["ours_current"] else set()
            a["manifest"] = {k: v for k, v in m.items() if k != "covers"}
            target = expand(spec["manifest"], home)
        else:
            ours = {r["name"] for r in dirs[spec["install_dir"]] if r["name"] in lib and r["kind"] in ok_kinds}
            target = expand(spec["install_dir"], home)
        external_names = sorted({r["name"] for rows in dirs.values() for r in rows
                                 if r["name"] not in lib and r["kind"] in ("external", "foreign-link")})
        plugin_names = scan_plugin_skills(agent, home)
        external_plus_plugins = sorted(set(external_names) | set(plugin_names))
        plugin_dups = sorted(set(external_names) & set(plugin_names))
        overlaps = [
            {"external": ext, "library": KNOWN_EXTERNAL_OVERLAPS[ext]}
            for ext in external_plus_plugins
            if ext in KNOWN_EXTERNAL_OVERLAPS and KNOWN_EXTERNAL_OVERLAPS[ext] in lib
        ]
        a.update({
            "target": str(target),
            "target_writable": os.access(next(p for p in [target, *target.parents] if p.exists()), os.W_OK),
            "installed": sorted(ours),
            "missing": sorted(set(names) - ours),
            # A link this agent cannot follow is only a problem when nothing else exposes that skill to it.
            "problems": [r for rows in dirs.values() for r in rows if r["name"] in lib and (
                r["kind"] in ("broken-link", "copy-diverged", "unreadable", "managed-other-worktree", "foreign-link")
                or (r["kind"] == "invisible-link" and r["name"] not in ours))],
            "external": external_names,
            "plugin_skills": plugin_names,
            "plugin_duplicates": plugin_dups,
            "external_overlaps": overlaps,
            "duplicates": [{"name": n, "dirs": ds} for n, ds in sorted(sources.items()) if len(ds) > 1],
            "budget_risk": "ok",
            "budget_notes": [],
        })
        if probe:
            res = probes[agent]()
            vis = res.pop("visible", None)
            if vis is not None:
                res["discovered"] = sorted(n for n in names if n in vis)
                res["not_discovered"] = sorted(n for n in names if n not in vis and n in ours)
                res["listed_twice"] = sorted(n for n, v in vis.items() if len(v) > 1)
                res["visible_total"] = len(vis)
                res["external_or_plugin_visible"] = max(0, len(vis) - len(res["discovered"]))
                if res.get("description_visibility") == "exact" and agent == "codex":
                    dropped, shortened, full = [], [], []
                    for n in res["discovered"]:
                        shown = vis[n][0].strip()
                        if not shown:
                            dropped.append(n)
                        elif shown.rstrip(".") != lib[n]["description"].strip().rstrip("."):
                            shortened.append(n)
                        else:
                            full.append(n)
                    res["descriptions_full"] = len(full)
                    res["descriptions_shortened"] = shortened
                    res["descriptions_dropped"] = dropped
                    # Backward-compatible union key
                    res["shortened"] = sorted(set(shortened) | set(dropped))
                    if dropped:
                        a["budget_risk"] = "critical"
                        if res.get("omit_skill_descriptions_flag") is True:
                            note = (f"{len(dropped)}/{len(res['discovered'])} library skills shown name-only "
                                    f"(Codex feature `omit_skill_descriptions=true`; use adaptive hook or `--disable omit_skill_descriptions`)")
                        else:
                            note = f"{len(dropped)}/{len(res['discovered'])} library skills shown name-only (descriptions dropped)"
                        a["budget_notes"].append(note)
                        degraded_reasons.append(f"{agent}: {note}")
                    elif shortened:
                        a["budget_risk"] = "degraded"
                        a["budget_notes"].append(f"{len(shortened)} library descriptions truncated")
                        degraded_reasons.append(f"{agent}: {len(shortened)} library descriptions truncated")
                elif agent == "claude":
                    pf = report["project_focus"]
                    eff_chars = pf["estimated_listing_chars"] if pf.get("checked") else listing_chars
                    if res["visible_total"] > 100 or eff_chars > LISTING_BUDGET_WARN_CHARS:
                        a["budget_risk"] = "critical" if res["visible_total"] >= 140 else "degraded"
                        note = (f"visible_total={res['visible_total']} ({res['external_or_plugin_visible']} external/plugin) "
                                f"and library listing≈{eff_chars:,}c > {LISTING_BUDGET_WARN_CHARS:,}c; description retention "
                                f"unverifiable via init event — recommend `skills.py focus`")
                        a["budget_notes"].append(note)
                        degraded_reasons.append(f"claude: {note}")
                elif agent == "antigravity":
                    if over_antigravity_len or plugin_dups or res["visible_total"] > 120:
                        a["budget_risk"] = "degraded"
                        if plugin_dups:
                            a["budget_notes"].append(f"{len(plugin_dups)} plugin skills duplicated in ~/.agents/skills")
                        if res["visible_total"] > 120:
                            a["budget_notes"].append(f"visible_total={res['visible_total']} shares 20k token budget with agents/MCP")
                        degraded_reasons.append(f"antigravity: budget/duplication pressure ({len(plugin_dups)} plugin dups)")
            a["discovery"] = res
        else:
            a["discovery"] = {"status": "not-probed", "description_visibility": "not-probed",
                              "hint": "run with --probe to ask the agent itself"}
            if plugin_dups:
                a["budget_risk"] = "degraded"
                a["budget_notes"].append(f"{len(plugin_dups)} plugin skills duplicated in ~/.agents/skills")
                degraded_reasons.append(f"{agent}: {len(plugin_dups)} duplicated plugin skills")
        report["agents"][agent] = a
    hard_errors = any(
        a["missing"] or a["problems"] or a["duplicates"] or a["discovery"].get("not_discovered")
        for a in report["agents"].values()
    ) or bool(report["library"]["format_issues"] or report["library"]["ungrouped"]
              or report["library"]["grouped_but_missing"] or report["library"]["shared_reference_drift"])
    report["healthy"] = not hard_errors
    report["degraded_reasons"] = degraded_reasons
    report["health_status"] = "unhealthy" if hard_errors else ("degraded" if degraded_reasons else "healthy")
    return report


def shared_reference_drift() -> list[str]:
    """Stale or orphan copies of shared references, as sync_skill_references.py sees them."""
    stale, orphans, _, conflicts = shared_refs.inspect(ROOT)
    return sorted(f.relative_to(SKILLS_DIR).as_posix() for f in [c for c, _ in stale] + orphans + conflicts)


def print_doctor(rep: dict) -> None:
    s, l = rep["source"], rep["library"]
    vs = s.get("vs_origin_main")
    print(f"Source  {s['path']}  {s['branch']} @ {s['commit']}"
          + (f"  ({vs['behind']} behind / {vs['ahead']} ahead of origin/main)" if vs else ""))
    if s["dirty_skill_files"]:
        print(f"        uncommitted changes under skills/: {len(s['dirty_skill_files'])}")
    print(f"Library {l['skills']} skills · listing ≈ {l['listing_chars']:,} chars (~{l['listing_chars'] // 4:,} tokens every turn)")
    if l.get("budget_over_8k_chars"):
        print(f"  ~ budget warning: full library exceeds ~{LISTING_BUDGET_WARN_CHARS:,} chars (1% of 200k window); use per-project `focus`")
    pf = rep.get("project_focus") or {}
    if pf.get("checked"):
        status = f"active ({', '.join(pf['profiles']) or 'custom'})" if pf.get("focus_active") else "NOT CONFIGURED"
        print(f"Project {pf['project']} · focus: {status} · described: {pf['described_library_skills']}/{l['skills']} "
              f"(≈{pf['estimated_listing_chars']:,} chars)")
    for key, label in (("format_issues", "format"), ("ungrouped", "not in library.json"),
                       ("grouped_but_missing", "in library.json but absent"), ("grouped_twice", "in two groups"),
                       ("shared_reference_drift", "shared reference out of sync (run sync_skill_references.py)")):
        if l[key]:
            print(f"  ! {label}: {l[key] if not isinstance(l[key], dict) else json.dumps(l[key], ensure_ascii=False)}")
    print()
    total = l["skills"]
    for agent, a in rep["agents"].items():
        d = a["discovery"]
        vis_tag = d.get("description_visibility", "not-probed")
        disc = (f"{len(d['discovered'])}/{total} ({d['status']}; descriptions: {vis_tag})" if "discovered" in d
                else d["status"])
        print(f"{a['label']:<20} installed {len(a['installed'])}/{total}   discovered {disc}")
        print(f"  {a['method']:<8} {a['target']}" + ("" if a["target_writable"] else "  (not writable)"))
        if "visible_total" in d:
            print(f"  visible total: {d['visible_total']} (external/plugin: {d.get('external_or_plugin_visible', 0)})"
                  + (f" · full desc: {d['descriptions_full']}, dropped: {len(d.get('descriptions_dropped', []))}"
                     if "descriptions_full" in d else ""))
        if a.get("manifest", {}).get("ours_stale"):
            print(f"  ! manifest entry points at another checkout: {a['manifest']['ours_stale']}")
        if a["missing"]:
            shown = a["missing"] if len(a["missing"]) <= 12 else a["missing"][:6] + [f"… +{len(a['missing']) - 6} more"]
            print(f"  missing: {', '.join(shown)}")
        for p in a["problems"]:
            print(f"  ! {p['kind']}: {p['path']}" + (f" -> {p.get('target')}" if p.get("target") else ""))
        for dup in a["duplicates"]:
            print(f"  ! duplicate '{dup['name']}' in {', '.join(dup['dirs'])}")
        for key in ("not_discovered", "listed_twice"):
            if d.get(key):
                print(f"  ! {key.replace('_', ' ')}: {', '.join(d[key])}")
        if d.get("descriptions_dropped"):
            print(f"  ! descriptions dropped to name-only: {len(d['descriptions_dropped'])}/{total}")
        elif d.get("descriptions_shortened"):
            print(f"  ~ descriptions truncated: {len(d['descriptions_shortened'])}/{total}")
        for note in a.get("budget_notes") or []:
            print(f"  ~ [{a['budget_risk']}] {note}")
        if a.get("plugin_duplicates"):
            print(f"  ~ plugin duplicates with ~/.agents/skills: {len(a['plugin_duplicates'])} ({', '.join(a['plugin_duplicates'][:5])})")
        if a.get("external_overlaps"):
            ov = ", ".join(f"{x['external']}~{x['library']}" for x in a["external_overlaps"][:6])
            print(f"  ~ external/plugin functional overlaps: {ov}")
        if a["external"]:
            print(f"  external skills left untouched: {len(a['external'])}")
        print(f"  listing budget: {a['listing_budget']}")
    status = rep.get("health_status", "healthy" if rep["healthy"] else "unhealthy")
    print("\n" + (status if status != "degraded" else f"degraded ({len(rep.get('degraded_reasons', []))} budget/visibility warnings; install links ok)"))


# --------------------------------------------------------------------------- install


def selected_skills(profile: str | None, skills: list[str] | None) -> list[str]:
    lib = library_skills(include_hash=False)
    if skills:
        unknown = sorted(set(skills) - set(lib))
        if unknown:
            sys.exit(f"unknown skills: {', '.join(unknown)}")
        return sorted(skills)
    library = load_library()
    groups = {g["id"]: g["skills"] for g in library["groups"]}
    prof = library["profiles"].get(profile or "all")
    if not prof:
        sys.exit(f"unknown profile {profile}; choose from {', '.join(library['profiles'])}")
    return sorted(({s for g in prof["groups"] for s in groups[g]} | set(prof.get("skills", []))) & set(lib))


def install(agents: list[str], names: list[str], home: Path, dry: bool) -> int:
    lib, roots = library_skills(), known_roots()
    rc, done = 0, set()
    for agent in agents:
        spec = AGENTS[agent]
        if spec["method"] == "manifest":
            current = manifest_state(spec, home, roots)
            wanted = sorted(set(names) | (set(current["covers"]) if current["ours_current"] else set()))
            write_manifest(spec, home, roots, wanted, dry)
            continue
        tdir = expand(spec["install_dir"], home)
        if str(tdir) in done:
            continue
        done.add(str(tdir))
        for name in names:
            link, src = tdir / name, SKILLS_DIR / name
            if link.exists() or is_link(link):
                row = classify(link, lib, roots)
                if row["kind"] == "managed":
                    continue
                if row["kind"] in ("broken-link", "managed-other-worktree") and is_link(link):
                    print(f"relink  {link} (was {row['kind']} -> {row.get('target')})")
                    if not dry:
                        remove_link(link)
                        make_link(link, src)
                    continue
                print(f"skip    {link}: {row['kind']} not created by this library; left untouched")
                rc = 1
                continue
            print(f"link    {link} -> {src}")
            if not dry:
                make_link(link, src)
    return rc


def uninstall(agents: list[str], names: list[str], home: Path, dry: bool) -> int:
    lib, roots = library_skills(), known_roots()
    done = set()
    for agent in agents:
        spec = AGENTS[agent]
        if spec["method"] == "manifest":
            current = manifest_state(spec, home, roots)
            write_manifest(spec, home, roots, sorted(set(current["covers"]) - set(names)) or None, dry)
            continue
        tdir = expand(spec["install_dir"], home)
        if str(tdir) in done:
            continue
        done.add(str(tdir))
        for name in names:
            link = tdir / name
            if is_link(link) and classify(link, lib, roots)["kind"] in ("managed", "managed-other-worktree", "broken-link"):
                print(f"unlink  {link}")
                if not dry:
                    remove_link(link)
    return 0


def focus(profiles: list[str], project: Path, clear: bool, dry: bool,
          suppress_plugin_overlaps: bool = False) -> int:
    """Keep full descriptions only for the chosen profiles plus `core` in one
    project; every other library skill stays listed and callable by name.

    Writes Claude Code's documented `skillOverrides` ("name-only") into the
    project's .claude/settings.local.json and records exactly which entries it
    wrote in .claude/skills-focus.json. Only those entries are ever changed or
    removed: any value that was already there (including "on" or "name-only"),
    other settings and other agents' files are left as they are. With
    `--suppress-plugin-overlaps`, external plugin skills that collide with an
    active library skill (e.g. `web-perf` vs `web-performance-engineer`) are
    set to "name-only" in project-local scope (never touching global plugins)
    and cleanly undone by `--clear`."""
    project = project.resolve()
    if project == Path.home().resolve():
        sys.exit("focus applies to one project; run it inside a project folder, not your home directory")
    lib = library_skills(include_hash=False)
    keep = set()
    if not clear:
        keep = set(selected_skills("core", None))
        for prof in profiles:
            keep |= set(selected_skills(prof, None))
    path = project / ".claude" / "settings.local.json"
    record_path = project / ".claude" / "skills-focus.json"
    try:
        settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.exists() else {}
    except (OSError, ValueError) as exc:
        sys.exit(f"{path.parent}: unreadable settings ({exc}); left untouched")
    if not isinstance(settings, dict) or not isinstance(settings.get("skillOverrides", {}), dict) or not isinstance(record, dict):
        sys.exit(f"{path}: not a settings object this tool understands; left untouched")
    created = record.get("created_settings", not path.exists())
    overrides = dict(settings.get("skillOverrides", {}))
    ours = {n for n in record.get("written", []) if overrides.get(n) == "name-only"}
    ours_plugins = {n for n in record.get("written_plugin_overrides", []) if overrides.get(n) == "name-only"}
    for name in lib:
        if name in ours and (clear or name in keep):
            del overrides[name]
            ours.discard(name)
        elif not clear and name not in keep and name not in overrides:
            overrides[name] = "name-only"
            ours.add(name)
    for ext, lib_skill in KNOWN_EXTERNAL_OVERLAPS.items():
        if ext in ours_plugins and (clear or not suppress_plugin_overlaps or lib_skill not in keep):
            del overrides[ext]
            ours_plugins.discard(ext)
        elif not clear and suppress_plugin_overlaps and lib_skill in keep and ext not in overrides:
            overrides[ext] = "name-only"
            ours_plugins.add(ext)
    if overrides:
        settings["skillOverrides"] = dict(sorted(overrides.items()))
    else:
        settings.pop("skillOverrides", None)
    quiet = sorted(n for n in lib if overrides.get(n) == "name-only")
    saved = sum(len(lib[n]["description"]) + 2 for n in quiet)
    plug_msg = f", {len(ours_plugins)} overlapping plugin skills quieted" if ours_plugins else ""
    print(f"{path}: {len(lib) - len(quiet)} library skills with descriptions, {len(quiet)} name-only"
          f"{plug_msg} (≈{saved:,} chars less per session)")
    if dry:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    if ours or ours_plugins:
        path.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rec_payload: dict = {"profiles": sorted(set(profiles)), "created_settings": created, "written": sorted(ours)}
        if ours_plugins:
            rec_payload["written_plugin_overrides"] = sorted(ours_plugins)
        record_path.write_text(json.dumps(rec_payload, indent=2) + "\n", encoding="utf-8")
        if git("rev-parse", "--is-inside-work-tree", cwd=project) == "true" and \
                git("check-ignore", "-q", str(path), cwd=project) is None:
            print("  note: .claude/settings.local.json is not git-ignored here; add it and .claude/skills-focus.json "
                  "to .gitignore to keep this personal")
    else:
        if created and not settings and path.exists():
            path.unlink()
        elif path.exists() or settings:
            path.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if record_path.exists():
            record_path.unlink()
    return 0


# --------------------------------------------------------------------------- routing

STOP = set("""a an and are as at be by for from in into is it of on or the this to use used using when with without not
o a os as um uma de da do das dos e em no na nos nas para por com sem que se ou ao aos sua seu suas seus como quando
mais muito este esta isso use usar""".split())

# Small bilingual bridge so a Portuguese request can reach an English description
# (and vice versa). Keys and values are prefix stems (see `stem`).
BRIDGE = {
    "segur": "secur", "desem": "perfo", "acess": "acces", "anima": "anima", "marca": "brand", "logot": "logo",
    "video": "video", "teste": "test", "carro": "carou", "campa": "campa", "ident": "ident", "vetor": "vecto",
    "diagr": "diagr", "image": "image", "fotog": "photo", "audit": "audit", "revis": "revie", "pagin": "page",
    "inter": "inter", "venda": "sales", "negoc": "busin", "proje": "proje", "risco": "risk", "amea": "threa",
    "vulne": "vulne", "backu": "backu", "recup": "recov", "incid": "incid", "forne": "vendo", "dados": "data",
    "contr": "contr", "landi": "landi", "paine": "dashb", "movim": "motio", "conve": "conve", "busca": "searc",
    "taxon": "taxon", "exper": "exper", "lanca": "launc", "adoca": "adopt", "proce": "proce", "merca": "marke",
    "concor": "compe", "pecas": "piece", "impre": "print", "entre": "deliv", "legib": "legib", "tipog": "typog",
    "rolag": "scrol", "celul": "mobil", "quebr": "broke", "presa": "stick",
}


def stem(tok: str) -> str:
    return tok[:5]


def tokens(text: str) -> list[str]:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    out = []
    for t in re.findall(r"[a-z0-9]+", text):
        if t in STOP or len(t) < 3:
            continue
        s = stem(t)
        out.append(s)
        if s in BRIDGE:
            out.append(BRIDGE[s])
    return out


def route(task: str, top: int = 5, head: int | None = None, lib: dict | None = None) -> list[dict]:
    """Rank skills for a task. `head` keeps only the first N characters of each
    description, which is what an agent over its listing budget may show."""
    lib = lib if lib is not None else library_skills(include_hash=False)
    docs = {n: tokens(n.replace("-", " ")) * 2 + tokens(i["description"][:head] if head else i["description"])
            for n, i in lib.items()}
    df = Counter(t for d in docs.values() for t in set(d))
    n_docs, avg = len(docs), sum(len(d) for d in docs.values()) / len(docs)
    q = Counter(tokens(task))
    scored = []
    for name, d in docs.items():
        tf, score, hits = Counter(d), 0.0, []
        for t in q:
            if t in tf:
                idf = math.log(1 + (n_docs - df[t] + 0.5) / (df[t] + 0.5))
                score += idf * tf[t] * 2.2 / (tf[t] + 1.2 * (0.25 + 0.75 * len(d) / avg))
                hits.append(t)
        if score > 0:
            scored.append({"skill": name, "score": round(score, 2), "matched": sorted(hits)})
    scored.sort(key=lambda r: -r["score"])
    return scored[:top]


def route_check(head: int | None = None) -> dict:
    """Score the router on the selection suite in evals/activation.json: does a
    prompt that never names a skill rank an expected skill first or in the top 3?"""
    lib = library_skills(include_hash=False)
    cases = json.loads((ROOT / "evals" / "activation.json").read_text(encoding="utf-8"))["cases"]
    rows = []
    for c in cases:
        if not c["expect"]:
            continue
        ranked = [r["skill"] for r in route(c["prompt"], 3, head, lib=lib)]
        rank = next((i + 1 for i, s in enumerate(ranked) if s in c["expect"]), None)
        rows.append({"id": c["id"], "language": c["language"], "rank": rank, "top": ranked})
    return {"head": head, "cases": len(rows), "first": sum(r["rank"] == 1 for r in rows),
            "top3": sum(r["rank"] is not None for r in rows), "misses": [r for r in rows if r["rank"] is None]}


# --------------------------------------------------------------------------- activation lint

WHEN_CUES = re.compile(r"\b(use (when|for|to)|quando|abra antes|open before|use para|use ao|ao |when )", re.I)
BOUNDARY_CUES = re.compile(r"\b(not for|not when|não|nao|instead|em vez|without|sem )", re.I)


def states_boundary(name: str, description: str, library: set[str]) -> bool:
    """True when the description says what it is not for.

    Besides the cue words ("not for ..."), two forms of exclusion count, each from an alert that
    proved false on 2026-12-16:
    - a clause "for <another job>, use <neighbour>" ("for funnel friction alone use web-conversion-ux"),
      where the neighbour is another skill of the library;
    - "not as <something>" ("not as generic visual polish").
    "use <skill>" or "to <skill>" alone does not count: it may name a companion.
    Known limit: "for best results use <skill>" has the same shape and passes; a reader must catch it.
    """
    handoffs = re.findall(r"(?:^|[.;]\s+)(?:for|para) [^.;]*?\buse ([a-z0-9]+(?:-[a-z0-9]+)+)", description, re.I)
    return bool(BOUNDARY_CUES.search(description) or set(handoffs) & (library - {name})
                or re.search(r"\bnot as [a-z]", description, re.I))


PT_WORDS = re.compile(r"\b(de|da|do|para|com|que|não|uma|os|as|ao|em|quando|use|por)\b", re.I)
EN_WORDS = re.compile(r"\b(the|of|and|to|for|with|that|not|a|when|in|use|by|is|or)\b", re.I)


def body_language(text: str) -> str:
    return "pt-BR" if len(PT_WORDS.findall(text)) > len(EN_WORDS.findall(text)) else "en"


def language_deviations() -> list[dict]:
    """Skills written in a language other than the one library.json sets for their group."""
    out = []
    for g in load_library()["groups"]:
        for s in g["skills"]:
            md = SKILLS_DIR / s / "SKILL.md"
            if "language" in g and md.is_file():
                got = body_language(md.read_text(encoding="utf-8"))
                if got != g["language"]:
                    out.append({"skill": s, "group": g["id"], "is": got, "standard": g["language"]})
    return out


def lint_activation() -> dict:
    lib = library_skills(include_hash=False)
    vecs = {n: Counter(tokens(i["description"])) for n, i in lib.items()}
    df = Counter(t for v in vecs.values() for t in v)
    n = len(vecs)

    def weight(v):
        w = {t: c * math.log(n / df[t]) for t, c in v.items()}
        norm_ = math.sqrt(sum(x * x for x in w.values())) or 1.0
        return {t: x / norm_ for t, x in w.items()}

    w = {k: weight(v) for k, v in vecs.items()}
    names = sorted(lib)
    pairs = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            sim = sum(w[a][t] * w[b].get(t, 0) for t in w[a])
            if sim >= 0.30:
                cross = b in lib[a]["description"] or a in lib[b]["description"]
                pairs.append({"a": a, "b": b, "similarity": round(sim, 2), "names_each_other": cross})
    pairs.sort(key=lambda p: -p["similarity"])
    per_skill = {}
    for name, info in lib.items():
        d = info["description"]
        flags = []
        if len(d) < 90:
            flags.append("short: may not say when to use it")
        if re.match(r"(?i)use (when|to|for|ao|para)\b", d):
            flags.append("opens with 'Use …': agents over budget show only the first ~60 chars, so lead with the job")
        if len(d) > 295:  # Antigravity listed the five longest (296+ chars) as name-only on 2026-12-12
            flags.append("long: costs listing budget every turn; the longest are shortened or shown name-only first")
        if not WHEN_CUES.search(d) and not re.match(r"^[A-ZÁÉÍÓÚ][a-záéíóúãõç]+(a|e)\b", d):
            flags.append("no explicit when-to-use cue")
        if not states_boundary(name, d, set(lib)):
            flags.append("no boundary (what it is not for)")
        per_skill[name] = {"chars": len(d), "body_chars": info["body_chars"], "flags": flags}
    return {"pairs": pairs, "skills": per_skill, "language": language_deviations(),
            "listing_chars": sum(len(k) + len(i["description"]) + 4 for k, i in lib.items())}


# --------------------------------------------------------------------------- reference lint & profile recommender

MANDATORY_REF_RE = re.compile(r"\b(must read|required before|read before|mandatory|obrigat[oó]ri[ao]|leia antes|exigid[ao] antes|aplique .* antes)\b", re.I)
CONDITIONAL_REF_RE = re.compile(r"\b(when |if |quando |se houver|para |for |on scroll|when syncing|when designing)\b", re.I)


def lint_references() -> dict:
    """Audit progressive disclosure across all skills/*/references/*.md.

    Classifies every reference file as:
      - shared-guide (quality-gates.md)
      - worked-example (worked-scenario.md / worked-example.md)
      - mandatory-gated (domain reference linked with an explicit read-before/mandatory cue)
      - conditional-gated (domain reference linked with a clear condition cue)
      - advisory-only (domain reference linked passively, e.g. 'Consult ...', without trigger)
      - unlinked (file exists in references/ but SKILL.md never links to it)
    """
    lib = library_skills(include_hash=False)
    library = load_library()
    skill_group = {s: g["id"] for g in library["groups"] for s in g["skills"]}
    rows = []
    counts: Counter = Counter()
    by_group: dict[str, Counter] = {}
    for name in sorted(lib):
        sdir = SKILLS_DIR / name
        rdir = sdir / "references"
        if not rdir.is_dir():
            continue
        body = (sdir / "SKILL.md").read_text(encoding="utf-8")
        grp = skill_group.get(name, "unknown")
        by_group.setdefault(grp, Counter())
        for rf in sorted(rdir.glob("*.md")):
            rel = f"references/{rf.name}"
            if rf.name == "quality-gates.md":
                cls = "shared-guide"
            elif rf.name in ("worked-scenario.md", "worked-example.md"):
                cls = "worked-example"
            elif rel not in body:
                cls = "unlinked"
            else:
                # Inspect the sentence/line containing the link
                matches = [line for line in body.splitlines() if rel in line]
                ctx = " ".join(matches)
                if MANDATORY_REF_RE.search(ctx):
                    cls = "mandatory-gated"
                elif CONDITIONAL_REF_RE.search(ctx):
                    cls = "conditional-gated"
                else:
                    cls = "advisory-only"
            counts[cls] += 1
            by_group[grp][cls] += 1
            rows.append({
                "skill": name, "group": grp, "file": rf.name,
                "bytes": rf.stat().st_size, "classification": cls,
            })
    return {
        "total_references": len(rows),
        "counts": dict(counts),
        "unlinked": [f"{r['skill']}/{r['file']}" for r in rows if r["classification"] == "unlinked"],
        "advisory_only": [f"{r['skill']}/{r['file']}" for r in rows if r["classification"] == "advisory-only"],
        "by_group": {g: dict(c) for g, c in sorted(by_group.items())},
        "references": rows,
    }


def recommend_profile(project: Path) -> dict:
    """Inspect a project folder read-only and recommend focus profiles without modifying config."""
    proj = project.resolve()
    if not proj.is_dir():
        raise SystemExit(f"Project directory not found: {proj}")
    signals: list[str] = []
    scores: Counter = Counter()

    def has_any(*globs: str) -> bool:
        return any(any(proj.glob(g)) for g in globs)

    pkg_path = proj / "package.json"
    pkg_text = pkg_path.read_text(encoding="utf-8", errors="replace").lower() if pkg_path.is_file() else ""
    if pkg_text:
        signals.append("package.json")
        if any(k in pkg_text for k in ("next", "react", "vite", "astro", "svelte", "vue", "tailwindcss", "playwright")):
            scores["web"] += 3
            signals.append("frontend-framework")
        if any(k in pkg_text for k in ("express", "fastify", "nestjs", "prisma", "drizzle", "supabase", "postgres", "hono")):
            scores["engineering"] += 2
            signals.append("backend-js")
    if has_any("next.config.*", "vite.config.*", "tailwind.config.*", "index.html", "src/app/**/page.*"):
        scores["web"] += 2
        signals.append("web-config-or-html")
    if has_any("pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "pom.xml", "Dockerfile", "migrations/*"):
        scores["engineering"] += 2
        signals.append("backend-runtime-or-migrations")
    if has_any("*.tf", ".github/workflows/*", "security/*", "SECURITY.md"):
        scores["security"] += 1
        signals.append("security-or-ci")
    if has_any("skills/*/SKILL.md"):
        scores["engineering"] += 2
        signals.append("agent-skills-library")
    # Domain clues from README / AGENTS.md / docs (read-only)
    readme_text = ""
    for fname in ("README.md", "AGENTS.md", "CLAUDE.md"):
        fp = proj / fname
        if fp.is_file():
            readme_text += "\n" + fp.read_text(encoding="utf-8", errors="replace")[:4000].lower()
    if any(k in readme_text for k in ("learning", "edital", "concurso", "flashcard", "study", "tutor", "spaced repetition", "aprendizagem")):
        scores["education"] += 3
        signals.append("learning-domain-keywords")
    if any(k in readme_text for k in ("dfir", "malware", "osint", "yara", "sigma", "pentest", "threat hunting")):
        scores["cyber-investigation"] += 3
        signals.append("cyber-investigation-keywords")
    if any(k in readme_text for k in ("brand", "logo", "carousel", "instagram", "motion", "campaign")):
        scores["creative"] += 2
        signals.append("creative-domain-keywords")
    if any(k in readme_text for k in ("kpi", "power bi", "dax", "okrs", "spreadsheet", "diretoria")):
        scores["executive"] += 2
        signals.append("executive-bi-keywords")

    recommended = [p for p, sc in scores.most_common(2) if sc >= 2]
    if not recommended:
        recommended = ["engineering"]
    lib = library_skills(include_hash=False)
    keep = set(selected_skills("core", None))
    for prof in recommended:
        keep |= set(selected_skills(prof, None))
    est_chars = (
        sum(len(n) + len(lib[n]["description"]) + 4 for n in keep)
        + sum(len(n) + 4 for n in lib if n not in keep)
    )
    prof_flags = " ".join(f"--profile {p}" for p in recommended)
    cmd = f"python scripts/skills.py focus {prof_flags} --project \"{proj}\""
    return {
        "project": str(proj),
        "signals": sorted(set(signals)),
        "recommended_profiles": recommended,
        "core_always_included": True,
        "described_skills_count": len(keep),
        "name_only_skills_count": len(lib) - len(keep),
        "estimated_listing_chars": est_chars,
        "full_library_chars": sum(len(n) + len(i["description"]) + 4 for n, i in lib.items()),
        "suggested_command": cmd,
        "applied": False,
    }


PROJECT_CONTEXT_REL = Path(".ai") / "skills-context.json"

# Localized trivial changes — never trigger orchestration unless a high-impact risk signal is present.
MICRO_TASK_RE = re.compile(
    r"(?:^\s*(?:renomeie|rename|converta|convert|redimensione|resize|corrija apenas|fix typo|"
    r"erro de digit|what time is|quanto [eé]|o que significa|troque o padding|change padding|margin)\b|"
    r"\b(?:padding-top|padding-bottom|margin-top|margin-bottom|typo|concord[aâ]ncia|webp|csv string|"
    r"apenas (?:o |a )?(?:padding|margin|cor|texto|label|copy|typo|docstring|coment[aá]rio)|"
    r"only change (?:the )?(?:padding|margin|color|copy|typo|label|docstring|comment))\b)",
    re.I,
)

# Impact/risk signals decoupled from prompt length: a 5-word prompt touching money, auth, or migrations is high-risk.
HIGH_IMPACT_RE = re.compile(
    r"\b(pagamento\w*|payment\w*|estornos?|reembolso\w*|refund\w*|cobran[cç]a\w*|billing|checkout|fatura\w*|"
    r"auth\w*|autentica\w*|autoriza\w*|jwt|oauth|passkey|rls|multi-?tenant|isolamento de tenant|"
    r"migra[cç][aã]o|migre|migration|schema|concorr[eê]ncia|concurrency|idempot[eê]ncia|webhook\w*|"
    r"transa[cç][aã]o|transaction|criptograf\w*|segredo\w*|secret\w*|lgpd|pii|pentest|dfir|malware|"
    r"prompt injection|design system|arquitetura|architecture|greenfield|do zero|redesign completo)\b",
    re.I,
)

WEB_WORDS_RE = re.compile(r"\b(site|website|web|p[aá]gina|page|landing|navegador|browser|webgl|three\.?js|r3f|scroll\w*|app|portf[oó]lio)\b", re.I)

# Multi-domain intent rules with priority & optional stage hints for multidisciplinary composition.
DISCOVERY_INTENTS = [
    (re.compile(r"\b(dfir|forense|timeline utc|malware|prompt injection|pentest|auditoria de seguran[cç]a|owasp)\b", re.I),
     {"domain": "security", "workflow": "security-audit", "tier": "deep", "surface": None, "priority": 95,
      "stage_hint": "security-audit-and-evidence",
      "boost": ["security-audit", "dfir-investigation", "malware-artifact-analysis"]}),
    (re.compile(r"\b(reembolso\w*|refund\w*|webhook\w*|idempot[eê]ncia|migra[cç][aã]o|migre|rls|transa[cç][aã]o|concorr[eê]ncia|checkout|tabela de pagamento\w*|gateway de pagamento\w*|api backend|fila\w*|worker\w*)\b", re.I),
     {"domain": "backend", "workflow": "backend-change", "tier": "high-risk", "surface": None, "priority": 90,
      "stage_hint": "contract-and-invariants",
      "boost": ["backend-service-engineering", "engineering-tdd-implementer", "secure-coding-baseline"]}),
    (re.compile(r"\b(app\w*\s+web\s+educacion\w*|app\w*\s+educacion\w*|plataforma\w*\s+educacion\w*|learning os|revis[aã]o espa[cç]ada|flashcard\w*|estudo\w*|study workspace)\b", re.I),
     {"domain": "web-learn", "workflow": "web-product", "tier": "product", "surface": "learn", "priority": 85,
      "stage_hint": "design-system+build-learn-ui",
      "boost": ["web-design-orchestrator", "design-system-architect", "premium-dashboard-builder", "frontend-visual-qa"]}),
    (re.compile(r"\b(pdv|pos|comanda\w*|caixa|cupom t[eé]rmico|mobile-first|app operacional|balc[aã]o|saas|dashboard\w*|painel administrativo)\b", re.I),
     {"domain": "web-operate", "workflow": "web-product", "tier": "product", "surface": "operate", "priority": 84,
      "stage_hint": "design-system+build-operate-ui",
      "boost": ["web-design-orchestrator", "premium-dashboard-builder", "design-system-architect", "frontend-visual-qa"]}),
    (re.compile(r"\b(portf[oó]lio|showcase|scroll[- ]driven|storytelling|webgl|3d)\b", re.I),
     {"domain": "web-experience", "workflow": "web-product", "tier": "flagship", "surface": "experience", "priority": 86,
      "stage_hint": "art-direction+build-experience-ui",
      "boost": ["web-design-orchestrator", "product-art-direction", "premium-landing-builder", "web-motion-engineer", "frontend-visual-qa"]}),
    # Creative work. Films outrank the web rule above: "3D" alone used to send a product film to a site builder.
    (re.compile(r"\b(blender|(?:v[ií]deo|filme|abertura|vinheta|anima[cç][aã]o|cena|render|film|scene)\w*(?:\s+\w+){0,2}\s+(?:em\s+)?3d|3d\s+(?:render|film|animation|scene|cinem\w*))\b", re.I),
     {"domain": "creative-film-3d", "workflow": "creative-production", "tier": "product", "surface": "film-3d", "priority": 89,
      "stage_hint": "shot+look+motion+sound",
      "boost": ["3d-scene-and-motion-production", "sound-design-and-audio-production"]}),
    (re.compile(r"\b(corte (?:uma|a) vers[aã]o|vers[aã]o (?:curta|vertical|reduzida)|editar? (?:o|um|este|meu) v[ií]deo|edi[cç][aã]o de v[ií]deo|legendar?\b.{0,20}v[ií]deo|color grad\w*|cutdown|edit (?:this|the|my) (?:video|footage))\b", re.I),
     {"domain": "creative-edit", "workflow": "creative-production", "tier": "standard", "surface": "edit", "priority": 88,
      "stage_hint": "log+cut+finish",
      "boost": ["video-editing-and-post-production"]}),
    (re.compile(r"\b(efeitos? sonoros?|sound design|trilha sonora|sonoplastia|(?:logo|identidade) sonor[ao]|sonic logo|mixagem|foley|"
                r"(?:[aá]udio|som|grava[cç][aã]o) (?:(?:t[aá]|est[aá]|ficou|com|tem) ){0,2}(?:chiado|ru[ií]do)|"
                r"chiado (?:n[oa]|d[oa]) (?:reels?|[aá]udio|v[ií]deo|grava[cç][aã]o)|limpar (?:o )?[aá]udio (?:do|da) (?:reels?|v[ií]deo|grava[cç][aã]o)|remove hiss from (?:this |the )?(?:recording|audio))\b", re.I),
     {"domain": "creative-sound", "workflow": "creative-production", "tier": "standard", "surface": "film-2d", "priority": 87,
      "stage_hint": "spot+source+mix",
      "boost": ["sound-design-and-audio-production"]}),
    (re.compile(r"\b(roteiro (?:de|para|do) (?:um |uma |o |a )?(?:\w+ )?(?:v[ií]deo|comercial|filme|reels?|explicativo|institucional)|locu[cç][aã]o|storyboard|video script)\b", re.I),
     {"domain": "creative-script", "workflow": "creative-production", "tier": "standard", "surface": "film-2d", "priority": 87,
      "stage_hint": "premise+two-columns",
      "boost": ["audiovisual-scriptwriting"]}),
    (re.compile(r"\b((?:crie|fa[cç]a|produza|anime|create|make|quero|preciso de)\b.{0,40}\b(?:v[ií]deo|filme|(?<!site )(?<!página )(?<!pagina )(?<!apresentação )(?<!apresentacao )comercial|anima[cç][aã]o|motion|video|animation)|v[ií]deo (?:animado|explicativo|publicit[aá]rio)|motion graphics)\b", re.I),
     {"domain": "creative-film-2d", "workflow": "creative-production", "tier": "product", "surface": "film-2d", "priority": 87.5,
      "stage_hint": "script+motion+sound",
      "boost": ["audiovisual-scriptwriting", "code-driven-motion-storytelling", "sound-design-and-audio-production"]}),
    (re.compile(r"\b(cartaz\w*|p[oô]ster\w*|flyer\w*|panfleto\w*|banner\w*|outdoor|infogr[aá]fico\w*|capa de (?:livro|disco|revista)|embalage(?:m|ns)|rótulo\w*)\b", re.I),
     {"domain": "creative-still", "workflow": "creative-production", "tier": "standard", "surface": "still", "priority": 82,
      "stage_hint": "idea+words+composition",
      "boost": ["graphic-design-production", "commercial-copywriting"]}),
    (re.compile(r"\b(?:posts? est[aá]ticos?|feed (?:do |no )?(?:instagram|insta)|instagram (?:feed )?(?:posts?|carousel)|"
                r"(?:posts?|v[ií]deos?) (?:para|pro|no|do|de) (?:o |meu |nosso )?(?:insta|instagram|reels?)|"
                r"carross?el|carross[eé]is|stories|reels?|(?:conte[uú]dos?|publica[cç](?:[aã]o|[oõ]es)) (?:para|pro|no|do|de) (?:o |meu |nosso )?instagram|(?:um |dois |meus |no |para |crie |fa[cç]a )reals|(?:um|uma|o|a|novo|pr[oó]ximo|de|instagram) story(?! points?)|(?:post|an[uú]ncio)s? (?:para|de|do|no) (?:o |meu |nosso )?(?:instagram|linkedin|feed|facebook|tiktok))\b", re.I),
     {"domain": "creative-sequence", "workflow": "creative-production", "tier": "standard", "surface": "sequence", "priority": 81,
      "stage_hint": "point+sequence",
      "boost": ["social-content-production", "commercial-copywriting"]}),
    (re.compile(r"\b(slogan\w*|copy(?:writing)?|headline\w*|campanha (?:publicit[aá]ria|de lan[cç]amento)|texto (?:do|de|para) (?:um )?an[uú]ncio|t[ií]tulo (?:do|de|para) (?:um |o |meu )?an[uú]ncio)\b", re.I),
     {"domain": "creative-copy", "workflow": "creative-production", "tier": "standard", "surface": "still", "priority": 80,
      "stage_hint": "truth+words",
      "boost": ["commercial-copywriting"]}),
    # A bare "ad" names no medium: a still unless a more specific rule (film, sequence, copy) also matched.
    (re.compile(r"\b(?:crie|cria|fa[cç]a|faz|produza|desenhe|monte|quero|preciso de)\b.{0,25}\ban[uú]ncios?\b", re.I),
     {"domain": "creative-still", "workflow": "creative-production", "tier": "standard", "surface": "still", "priority": 78,
      "stage_hint": "idea+words+composition",
      "boost": ["graphic-design-production"]}),
    (re.compile(r"\b(?:crie|cria|fa[cç]a|faz|desenhe|redesenhe|refa[cç]a|quero|preciso de|create|design|make)\s+(?:(?:um|uma|o|a|meu|minha|novo|nova|an|the|my|new)\s+){0,2}(?:logo|logotipo|logomarca|wordmark|monograma)\b(?!\s+(?:animad|em movimento|sonor|anima))", re.I),
     {"domain": "logo", "workflow": None, "tier": "standard", "surface": None, "priority": 78,
      "stage_hint": "mark",
      "boost": ["logo-design"]}),
    (re.compile(r"\b(slides?|decks?|pitch|keynote|powerpoint|pptx|apresenta[cç][aã]o (?:de vendas|comercial|executiva|para (?:a |o |os |as )?\w+))\b", re.I),
     {"domain": "creative-deck", "workflow": "creative-production", "tier": "standard", "surface": "deck", "priority": 79,
      "stage_hint": "titles+slides+every-page",
      "boost": ["executive-presentation-design"]}),
    (re.compile(r"\b(landing page|p[aá]gina (?:de vendas|comercial)|launch site|pricing page|site comercial)\b", re.I),
     {"domain": "web-persuade", "workflow": "web-product", "tier": "product", "surface": "persuade", "priority": 83,
      "stage_hint": "art-direction+build-landing-ui",
      "boost": ["web-design-orchestrator", "product-art-direction", "premium-landing-builder", "frontend-visual-qa"]}),
    (re.compile(r"\b(design system|tokens de design|vari[aá]veis css|escala tipogr[aá]fica|componentes base)\b", re.I),
     {"domain": "design-system", "workflow": "web-product", "tier": "standard", "surface": "operate", "priority": 70,
      "stage_hint": "design-system",
      "boost": ["design-system-architect"]}),
    (re.compile(r"\b(bi|kpi\w*|okr\w*|m[eé]trica\w*|an[aá]lise de dados|dax|power bi|funil|coorte|planilha\w*|concilia[cç][aã]o)\b", re.I),
     {"domain": "data-bi", "workflow": "research-and-decision", "tier": "standard", "surface": None, "priority": 65,
      "stage_hint": "kpi-and-data-model",
      "boost": ["business-intelligence-analysis", "spreadsheet-analysis-engineering"]}),
    (re.compile(r"\b(edital|concurso|simulado|certifica[cç][aã]o|curso corporativo|trilha de aprendizagem)\b", re.I),
     {"domain": "learning", "workflow": "learning-program", "tier": "multi-goal", "surface": None, "priority": 75,
      "stage_hint": "learning-design-and-assessment",
      "boost": ["instructional-design", "exam-preparation", "adaptive-learning-tutor"]}),
    (re.compile(r"\b(vaga de|entrevista t[eé]cnica|carreira|portf[oó]lio profissional|curr[ií]culo|desenvolvimento profissional)\b", re.I),
     {"domain": "career", "workflow": "learning-program", "tier": "standard", "surface": None, "priority": 62,
      "stage_hint": "career-positioning",
      "boost": ["career-development-and-interviews"]}),
    (re.compile(r"\b(pesquisa de mercado|concorr[eê]ncia|revis[aã]o sistem[aá]tica|literatura cient[ií]fica|doi|business case|roi|vpl|negocia[cç][aã]o)\b", re.I),
     {"domain": "research", "workflow": "research-and-decision", "tier": "standard", "surface": None, "priority": 66,
      "stage_hint": "evidence-synthesis",
      "boost": ["market-competitive-research", "academic-evidence-research", "business-case-investment"]}),
    (re.compile(r"\b(documenta[cç][aã]o t[eé]cnica|manual corporativo|relat[oó]rio executivo|parecer|proposta comercial|apresenta[cç][aã]o executiva)\b", re.I),
     {"domain": "docs", "workflow": None, "tier": "standard", "surface": None, "priority": 55,
      "stage_hint": "documentation-and-comms",
      "boost": ["corporate-document-production", "executive-presentation-design", "executive-communication"]}),
]


def load_project_context(project: Path | None) -> dict:
    """Load platform-neutral project context shared by Claude Code, Codex, and Antigravity.

    Precedence:
      1. `<project>/.ai/skills-context.json` (canonical platform-neutral context)
      2. `<project>/.claude/skills-focus.json` (backward-compatible Claude focus adapter)
      3. Read-only `recommend_profile(project)` heuristic fallback
    """
    empty = {
        "source": "none",
        "project": str(project.resolve()) if project and project.is_dir() else None,
        "purpose": "",
        "profiles": [],
        "preferred_workflows": [],
        "constraints": [],
        "architectural_decisions": [],
        "suppressed_plugin_overlaps": False,
    }
    if project is None or not project.is_dir():
        return empty
    proj = project.resolve()
    def _str_list(val: object) -> list[str]:
        return [str(x) for x in val if isinstance(x, str)] if isinstance(val, list) else []

    neutral = proj / PROJECT_CONTEXT_REL
    if neutral.is_file():
        try:
            data = json.loads(neutral.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {
                    "source": PROJECT_CONTEXT_REL.as_posix(),
                    "project": str(proj),
                    "purpose": str(data.get("purpose") or ""),
                    "profiles": _str_list(data.get("profiles")),
                    "preferred_workflows": _str_list(data.get("preferred_workflows")),
                    "constraints": _str_list(data.get("constraints")),
                    "architectural_decisions": _str_list(data.get("architectural_decisions")),
                    "suppressed_plugin_overlaps": bool(data.get("suppressed_plugin_overlaps", False)),
                }
        except (ValueError, OSError):
            pass
    claude_focus = proj / ".claude" / "skills-focus.json"
    if claude_focus.is_file():
        try:
            data = json.loads(claude_focus.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {
                    **empty,
                    "source": ".claude/skills-focus.json",
                    "profiles": _str_list(data.get("profiles")),
                    "suppressed_plugin_overlaps": bool(data.get("written_plugin_overrides")),
                }
        except (ValueError, OSError):
            pass
    rec = recommend_profile(proj)
    return {
        **empty,
        "source": "heuristic",
        "profiles": rec["recommended_profiles"],
    }


def write_project_context(project: Path, profiles: list[str] | None = None, purpose: str | None = None,
                          workflows: list[str] | None = None, constraints: list[str] | None = None,
                          decisions: list[str] | None = None, suppress_overlaps: bool | None = None) -> Path:
    """Create or update canonical `.ai/skills-context.json` without touching app code."""
    proj = project.resolve()
    existing = load_project_context(proj)
    lib_profiles = load_library()["profiles"]
    final_profiles = list(profiles) if profiles else existing["profiles"]
    for prof in final_profiles:
        if prof not in lib_profiles:
            raise SystemExit(f"unknown profile: {prof} (available: {', '.join(lib_profiles)})")
    payload = {
        "schema_version": 1,
        "project": proj.name,
        "purpose": purpose if purpose is not None else existing["purpose"],
        "profiles": sorted(set(final_profiles)),
        "preferred_workflows": list(workflows) if workflows else existing["preferred_workflows"],
        "constraints": list(constraints) if constraints is not None else existing["constraints"],
        "architectural_decisions": list(decisions) if decisions is not None else existing["architectural_decisions"],
        "suppressed_plugin_overlaps": (
            suppress_overlaps if suppress_overlaps is not None else existing["suppressed_plugin_overlaps"]
        ),
    }
    target = proj / PROJECT_CONTEXT_REL
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def _active_workflow_context(project: Path | None) -> dict | None:
    """Read active `.skills-workflow/<task>.json` (read-only) for stage-aware, dedup-aware routing."""
    if project is None or not project.is_dir():
        return None
    sd = project.resolve() / ".skills-workflow"
    ptr = sd / "active-task.txt"
    if not ptr.is_file():
        return None
    try:
        tid = ptr.read_text(encoding="utf-8").strip()
        p = (sd / f"{tid}.json").resolve()
        if not p.is_relative_to(sd.resolve()) or not p.is_file():
            return None
        state = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(state, dict):
            return None
    except (ValueError, OSError):
        return None
    stages = state.get("stages") or []
    req_pending = [s for s in stages if s.get("required") and s.get("status") in ("in_progress", "pending", "blocked")]
    opt_pending = [s for s in stages if not s.get("required") and s.get("status") in ("in_progress", "pending", "blocked")]
    next_stage = (req_pending or opt_pending or [None])[0]
    loaded = set(state.get("loaded_skills") or [])
    consulted = set(state.get("consulted_references") or [])
    stage_skills = list((next_stage or {}).get("owner_skills") or [])
    stage_refs = [r for r in ((next_stage or {}).get("required_references") or []) if r not in consulted]
    return {
        "task_id": state.get("task_id"),
        "workflow_id": state.get("workflow_id"),
        "tier": state.get("tier"),
        "surface_mode": state.get("surface_mode"),
        "loaded_skills": loaded,
        "consulted_references": consulted,
        "next_stage": (next_stage or {}).get("id"),
        "next_stage_skills": stage_skills,
        "next_stage_unread_refs": stage_refs,
    }


def local_project_rules(project: Path | None, prompt: str, lib: dict) -> list[dict]:
    """Optional operator-owned hints. Never import instructions from a target repository."""
    registry = CODE_ROOT / ".skills-local" / "contexts.json"
    if not project or not registry.is_file() or not project.is_dir():
        return []
    try:
        roots = json.loads(registry.read_text(encoding="utf-8-sig"))
        if not isinstance(roots, dict):
            return []
        current = project.resolve()
        resolved = {}
        for key, value in roots.items():
            path = Path(key)
            if path.is_absolute():
                try:
                    resolved[path.resolve()] = value
                except (OSError, ValueError, RuntimeError):
                    continue
        for folder in (current, *current.parents):
            rules = resolved.get(folder)
            if rules is not None or (folder / ".git").exists():
                break
    except (OSError, ValueError, RuntimeError):
        return []
    if not isinstance(rules, list):
        return []

    def words(value: str) -> str:
        plain = "".join(c for c in unicodedata.normalize("NFKD", value.casefold()) if not unicodedata.combining(c))
        return " " + " ".join(re.findall(r"[a-z0-9]+", plain)) + " "

    query = words(prompt)
    hits = []
    for rule in rules:
        if not isinstance(rule, dict) or not isinstance(rule.get("terms"), list):
            continue
        skill, check = rule.get("skill"), rule.get("check")
        if not isinstance(skill, str) or skill not in lib or not isinstance(check, str) or not check.strip():
            continue
        terms = [words(term) for term in rule["terms"] if isinstance(term, str) and term.strip()]
        if any(term.strip() and term in query for term in terms):
            hits.append({"skill": skill, "check": " ".join(check.split())[:400]})
    return hits[:2]


def discover(prompt: str, project: Path | None = None, top: int | None = None) -> dict:
    """Dynamic, impact-aware, multidisciplinary & stage-aware skill discovery.

    - Impact-based complexity: decoupled from prompt length (short high-impact prompts escalate;
      verbose localized CSS/typo fixes stay `micro` with 0 skills).
    - Multidisciplinary composition: collects all matched domains into `primary_workflow` +
      `secondary_domains` + minimal `composed_stages` without launching redundant workflows.
    - Stage-aware & deduplicated: when `.skills-workflow/` has an active task, skips already-loaded
      skills and surfaces the immediate pending stage's owner skill(s) + unread essential refs.
    - Dynamic shortlist sizing (`top=None`): prefers the smallest sufficient combination (0 for
      micro, 1-2 for single-domain standard, 2-3 for product/high-risk, up to 5 for multidisciplinary).
    """
    lib = library_skills(include_hash=False)
    matched_intents = [(rx, meta) for rx, meta in DISCOVERY_INTENTS if rx.search(prompt)]
    # Technical uses of marketing vocabulary should not start a production workflow.
    exclusions = {
        "creative-sequence": r"\b(?:user stories|storybook)\b",
        "creative-copy": r"\bcopy (?:the |a |this |my )?(?:config(?:uration)?|files?|folder|directory|path|repo|command)\b",
        "creative-still": r"\b(?:cookie[s -]*(?:consent )?banner|banner de cookies?|banner component)\b",
        "creative-film-2d": r"\b(?:css|keyframes|video player|player de v[ií]deo)\b",
    }
    matched_intents = [(rx, m) for rx, m in matched_intents
                       if m["domain"] not in exclusions or not re.search(exclusions[m["domain"]], prompt, re.I)]
    # Route by the requested operation. A platform or an HTTP path alone does not imply a brief.
    http_reels = re.search(r"\b(?:post|get|delete|patch|put)\s+/\S*reels?\b", prompt, re.I)
    if http_reels:
        matched_intents = [(rx, m) for rx, m in matched_intents if m["domain"] != "creative-sequence"]
        matched_intents.append((http_reels.re, {"domain": "api-route", "workflow": None, "surface": None,
                                                "priority": 86, "tier": "standard", "stage_hint": "contract",
                                                "boost": ["api-contract-design"]}))
    elif any(m["domain"] == "creative-sequence" for _, m in matched_intents) or re.search(r"\binstagram\b", prompt, re.I):
        # Generic video creation yields to the named distribution format. Keep specialist intents.
        if any(m["domain"] == "creative-sequence" for _, m in matched_intents):
            matched_intents = [(r, m) for r, m in matched_intents if m["domain"] != "creative-film-2d"]
        operations = (
            (r"\b(?:calend[aá]rio (?:editorial|de posts|de conte[uú]do)|content calendar|planejar (?:posts|reels))\b",
             "social-campaign-planning", "plan"),
            (r"\bquant[oa]s (?:pedidos|vendas|cliques|visitas|mensagens)\b.{0,45}\b(?:stories|story|reels?|posts?|instagram)\b",
             "social-campaign-planning", "measure"),
            (r"\b(?:analis(?:ar|e)|medir|avaliar|compare|analyze)\b.{0,32}\b(?:desempenho|reten[cç][aã]o|alcance|m[eé]tricas|performance|insights)\b",
             "social-campaign-planning", "measure"),
            (r"\b(?:editar|edite|cortar|recortar|edit|trim) (?:um |o |este |meu |the |this )?reels?\b",
             "video-editing-and-post-production", "edit"),
        )
        for pattern, skill, stage in operations:
            rx = re.compile(pattern, re.I)
            if rx.search(prompt):
                matched_intents = [(r, m) for r, m in matched_intents if m["domain"] != "creative-sequence"]
                editing = stage == "edit"
                matched_intents.append((rx, {"domain": "social-" + stage, "workflow": "creative-production" if editing else None,
                                             "tier": "standard", "surface": "edit" if editing else None, "priority": 88,
                                             "stage_hint": stage, "boost": [skill]}))
                break
    # A film or a render that mentions 3D or storytelling is not a website unless the request says so.
    if any(m["domain"].startswith("creative-") for _, m in matched_intents) and not WEB_WORDS_RE.search(prompt):
        matched_intents = [(rx, m) for rx, m in matched_intents if m["domain"] != "web-experience"]
    high_impact = bool(HIGH_IMPACT_RE.search(prompt))
    is_localized_micro = bool(MICRO_TASK_RE.search(prompt)) and not matched_intents and not high_impact
    if is_localized_micro:
        return {
            "prompt": prompt,
            "tier": "micro",
            "workflow": None,
            "surface_mode": None,
            "secondary_domains": [],
            "composed_stages": [],
            "project_profiles": [],
            "project_context_source": "none",
            "active_stage": None,
            "skipped_already_loaded": [],
            "recommended_references": [],
            "candidates": [],
            "plugin_conflicts": [],
            "reason": "localized micro-task without high-impact risk signals; skip ceremony",
        }

    # Platform-neutral project context (read-only; never blocks out-of-profile skills)
    pctx = load_project_context(project)
    proj_profiles = pctx["profiles"]
    proj_skills: set[str] = set()
    lib_profiles = load_library()["profiles"]
    for prof in proj_profiles:
        if prof in lib_profiles:
            proj_skills |= set(selected_skills(prof, None))

    wf_ctx = _active_workflow_context(project)
    already_loaded = wf_ctx["loaded_skills"] if wf_ctx else set()

    max_pool = max(14, (top or 5) * 3)
    ranked = route(prompt, top=max_pool, lib=lib)

    if http_reels:
        ranked = [r for r in ranked if r["skill"] != "social-content-production"]
    score_map = {r["skill"]: float(r["score"]) for r in ranked}
    matched_map = {r["skill"]: r["matched"] for r in ranked}

    # Multidisciplinary intent collection (sorted by priority, not first-regex-wins)
    # A film inside a page is part of the page: the page keeps the lead.
    page_leads = bool(WEB_WORDS_RE.search(prompt)) and any(m["domain"].startswith("web-") for _, m in matched_intents)
    sorted_intents = sorted([meta for _, meta in matched_intents],
                            key=lambda m: -m["priority"] + (20 if page_leads and m["domain"].startswith("creative-") else 0))
    primary_intent = sorted_intents[0] if sorted_intents else None
    secondary_domains: list[str] = []
    composed_stages: list[str] = []
    seen_domains: set[str] = set()

    for idx_i, meta in enumerate(sorted_intents):
        dom = meta["domain"]
        if dom not in seen_domains:
            seen_domains.add(dom)
            if idx_i > 0:
                secondary_domains.append(dom)
        if meta.get("stage_hint") and meta["stage_hint"] not in composed_stages:
            composed_stages.append(meta["stage_hint"])
        # Primary intent gets full boost; secondary domains contribute only their top 1-2 anchor skills
        boost_list = meta["boost"] if idx_i == 0 else meta["boost"][:2]
        base_boost = 9.0 if idx_i == 0 else 6.2
        for idx_s, sk in enumerate(boost_list):
            if sk in lib:
                score_map[sk] = max(score_map.get(sk, 0.0), 0.0) + (base_boost - idx_s * 0.7)

    guidance = local_project_rules(project, prompt, lib)
    if not wf_ctx:
        for index, hint in enumerate(guidance):
            sk = hint["skill"]
            # Keep explicit intent and risk classification authoritative.
            boost = 4.0 if primary_intent else (5.5 if high_impact else 9.0)
            score_map[sk] = score_map.get(sk, 0.0) + boost / (index + 1)

    # Active workflow stage awareness: prioritize immediate pending stage owner skills
    if wf_ctx and wf_ctx["next_stage_skills"]:
        for sk in wf_ctx["next_stage_skills"]:
            if sk in lib and sk not in already_loaded:
                score_map[sk] = score_map.get(sk, 0.0) + 10.5

    for sk in list(score_map):
        if sk in proj_skills:
            score_map[sk] += 1.2

    # In a creative request the craft that makes the piece leads; words it shares with a companion do not outrank it.
    if primary_intent and primary_intent["domain"].startswith("creative-") and primary_intent["boost"][0] in score_map:
        score_map[primary_intent["boost"][0]] = max(score_map.values()) + 0.1

    # Remove skills already loaded in the active workflow to stop redundant re-injection
    skipped_loaded = sorted(sk for sk in score_map if sk in already_loaded)
    eligible = [(sk, sc) for sk, sc in score_map.items() if sk not in already_loaded and sc >= 2.0]
    eligible.sort(key=lambda kv: (-kv[1], kv[0]))

    # Determine complexity tier decoupled from prompt length
    if primary_intent:
        tier = primary_intent["tier"]
        workflow_id = primary_intent["workflow"]
        surface_mode = primary_intent["surface"]
    elif high_impact:
        tier = "high-risk"
        workflow_id = "backend-change"
        surface_mode = None
    elif wf_ctx and wf_ctx.get("tier"):
        tier = wf_ctx["tier"]
        workflow_id = wf_ctx.get("workflow_id")
        surface_mode = wf_ctx.get("surface_mode")
    else:
        tier = "standard" if eligible else "micro"
        workflow_id = None
        surface_mode = None

    # Dynamic shortlist sizing (smallest sufficient combination; respects explicit `top` cap)
    is_multidisciplinary = len(secondary_domains) >= 1
    if top is not None:
        dynamic_cap = max(0, top)
    elif wf_ctx and wf_ctx["next_stage"]:
        # Mid-workflow: only surface skills needed for the current pending stage (1-2)
        dynamic_cap = 2 if not is_multidisciplinary else 3
    elif seen_domains in ({"social-measure"}, {"social-plan"}, {"social-edit"}, {"api-route"}):
        # A generic word like performance can otherwise add an unrelated engineering skill.
        dynamic_cap = 1
    elif is_multidisciplinary:
        dynamic_cap = min(5, 2 + len(secondary_domains))
    elif tier in ("product", "flagship", "high-risk", "deep", "multi-goal"):
        dynamic_cap = 3
    elif tier == "standard":
        dynamic_cap = 2
    else:
        dynamic_cap = 0

    selected_pairs: list[tuple[str, float]] = []
    if eligible and dynamic_cap > 0:
        top_score = eligible[0][1]
        # Score-elbow cutoff: drop weak tail matches unless needed to cover a matched domain
        min_ratio = 0.52 if is_multidisciplinary else 0.62
        for sk, sc in eligible:
            if len(selected_pairs) >= dynamic_cap:
                break
            if len(selected_pairs) == 0 or sc >= top_score * min_ratio:
                selected_pairs.append((sk, sc))

    candidates = [
        {
            "skill": sk,
            "score": round(sc, 2),
            "in_project_profile": sk in proj_skills,
            "matched": matched_map.get(sk, []),
            "description": lib[sk]["description"],
            "skill_path": f"skills/{sk}/SKILL.md",
        }
        for sk, sc in selected_pairs
    ]
    cand_names = {c["skill"] for c in candidates}
    conflicts = [
        {"external_plugin_skill": ext, "canonical_library_skill": canonical,
         "guidance": f"Prefer canonical `{canonical}` over external plugin `{ext}` unless explicitly targeting that vendor tool."}
        for ext, canonical in KNOWN_EXTERNAL_OVERLAPS.items()
        if canonical in cand_names
    ]

    # Stage-gated mandatory references are NEVER truncated; soft cap (<=2) applies only to inferred hints
    if wf_ctx and wf_ctx["next_stage_unread_refs"]:
        rec_refs: list[str] = list(wf_ctx["next_stage_unread_refs"])
    else:
        rec_refs = []
        if candidates and candidates[0]["skill"] == "social-campaign-planning" and "social-measure" in seen_domains:
            rec_refs.append("social-campaign-planning/audience-and-learning.md")
        if candidates and candidates[0]["skill"] == "social-content-production":
            if re.search(r"\b(?:reels?|reals|v[ií]deos? (?:para|pro|no|do) (?:o )?insta(?:gram)?)\b", prompt, re.I):
                rec_refs.append("social-content-production/reels.md")
            if re.search(r"\b(?:carross?el|carross[eé]is|carousel)\b", prompt, re.I):
                rec_refs.append("social-content-production/carousel.md")
            if len(rec_refs) < 2 and re.search(r"\b(?:posts?|feed)\b", prompt, re.I):
                rec_refs.append("social-content-production/social-art-direction.md")
        if tier in ("product", "flagship", "high-risk", "deep"):
            ref_hints = {
                "design-system-architect": "design-system-architect/interface-craft.md",
                "premium-dashboard-builder": "premium-dashboard-builder/operational-craft.md",
                "premium-landing-builder": "premium-landing-builder/landing-craft.md",
                "backend-service-engineering": "backend-service-engineering/migration-and-concurrency.md",
                "security-audit": "security-audit/evidence-contract.md",
            }
            for c in candidates:
                ref = ref_hints.get(c["skill"])
                if ref and ref not in rec_refs and len(rec_refs) < 2:
                    rec_refs.append(ref)

    return {
        "prompt": prompt,
        "tier": tier,
        "workflow": workflow_id,
        "surface_mode": surface_mode,
        "high_impact": high_impact,
        "secondary_domains": secondary_domains,
        "composed_stages": composed_stages,
        "project_profiles": proj_profiles,
        "project_context_source": pctx["source"],
        "project_guidance": guidance,
        "project_constraints": pctx["constraints"][:4],
        "active_stage": wf_ctx["next_stage"] if wf_ctx else None,
        "skipped_already_loaded": skipped_loaded,
        "recommended_references": rec_refs,
        "candidates": candidates,
        "plugin_conflicts": conflicts,
    }


def compact_index() -> dict:
    """Two-tier grouped index of all library skills (~87% smaller than full descriptions)."""
    lib = library_skills(include_hash=False)
    library = load_library()
    lines = [f"# Compact Skills Index ({len(lib)} skills · {len(library['groups'])} groups · load full SKILL.md on demand)", ""]
    groups_out = []
    for g in library["groups"]:
        names = [s for s in g["skills"] if s in lib]
        lines.append(f"- **{g['id']}** ({g['title']}): {', '.join(names)}")
        groups_out.append({"id": g["id"], "title": g["title"], "skills": names})
    text = "\n".join(lines) + "\n"
    full_chars = sum(len(n) + len(i["description"]) + 4 for n, i in lib.items())
    return {
        "skills": len(lib),
        "groups": groups_out,
        "compact_chars": len(text),
        "full_listing_chars": full_chars,
        "savings_pct": round((1 - len(text) / max(1, full_chars)) * 100, 1),
        "text": text,
    }


# --------------------------------------------------------------------------- catalog

START, END = "<!-- catalog:start -->", "<!-- catalog:end -->"


def render_catalog() -> str:
    lib, library = library_skills(), load_library()
    groups = {g["id"]: g for g in library["groups"]}
    lines = [START, "", "| Perfil | Grupos | Skills | Para |", "| --- | --- | ---: | --- |"]
    for pid, p in library["profiles"].items():
        count = len({s for gid in p["groups"] for s in groups[gid]["skills"]} | set(p.get("skills", [])))
        lines.append(f"| `{pid}` | {', '.join(p['groups']) or ', '.join(p.get('skills', []))} | {count} | {p['description']} |")
    lines.append("")
    for g in library["groups"]:
        lines += ["<details>", f"<summary><b>{g['title']}</b> · {len(g['skills'])} skills · <code>{g['id']}</code></summary>",
                  "", "| Skill | Quando usar |", "| --- | --- |"]
        for s in g["skills"]:
            desc = lib[s]["description"].replace("|", "\\|")
            lines.append(f"| [`{s}`](skills/{s}/SKILL.md) | {desc} |")
        lines += ["", "</details>", ""]
    lines.append(END)
    return "\n".join(lines)


def catalog(check: bool) -> int:
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print("README has no catalog markers")
        return 1
    total = len(library_skills())
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: render_catalog(), text, flags=re.S)
    new = re.sub(r"<!-- count -->\d+<!-- /count -->", f"<!-- count -->{total}<!-- /count -->", new)
    if check:
        if new != text:
            print("README catalog is stale: run `python scripts/skills.py catalog`")
            return 1
        print(f"README catalog current ({total} skills)")
        return 0
    README.write_text(new, encoding="utf-8", newline="\n")
    print(f"README catalog written ({total} skills)")
    return 0


# --------------------------------------------------------------------------- cli


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    p.add_argument("--source", type=Path, help="checkout that agents should link to (default: this one)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def agent_arg(sp):
        sp.add_argument("--agent", action="append", choices=sorted(AGENTS), help="repeatable; default: all")

    d = sub.add_parser("doctor", help="inventory, health and discovery per agent")
    agent_arg(d)
    d.add_argument("--project", type=Path, help="optional project folder to inspect for active Claude Code focus")
    d.add_argument("--probe", action="store_true", help="ask each installed agent what it actually sees")
    d.add_argument("--json", action="store_true")
    for cmd in ("install", "uninstall"):
        sp = sub.add_parser(cmd)
        agent_arg(sp)
        sp.add_argument("--profile", help="profile from library.json (default: all)")
        sp.add_argument("--skill", action="append")
        sp.add_argument("--dry-run", action="store_true")
    f = sub.add_parser("focus", help="Claude Code: describe only one project's profiles; the rest stay callable by name")
    f.add_argument("--profile", action="append", default=[], help="repeatable; `core` is always kept")
    f.add_argument("--project", type=Path, default=Path.cwd(), help="project folder (default: current)")
    f.add_argument("--suppress-plugin-overlaps", action="store_true",
                   help="also set colliding external plugin skills to name-only in project-local settings")
    f.add_argument("--clear", action="store_true", help="remove the name-only entries this command writes")
    f.add_argument("--dry-run", action="store_true")
    rp = sub.add_parser("recommend-profile", help="inspect a project read-only and recommend focus profiles")
    rp.add_argument("--project", type=Path, default=Path.cwd(), help="project folder (default: current)")
    rp.add_argument("--json", action="store_true")
    ds = sub.add_parser("discover", help="dynamic, impact-aware & stage-aware skill discovery for a prompt")
    ds.add_argument("prompt")
    ds.add_argument("--project", type=Path, help="optional project folder for neutral context & active workflow awareness")
    ds.add_argument("--top", type=int, default=None, help="optional max cap (default: dynamic 0-5)")
    ds.add_argument("--json", action="store_true")
    cx = sub.add_parser("context", help="inspect or initialize platform-neutral project context (.ai/skills-context.json)")
    cx.add_argument("--project", type=Path, default=Path.cwd(), help="project folder (default: current)")
    cx.add_argument("--init", action="store_true", help="write/update .ai/skills-context.json")
    cx.add_argument("--purpose", help="short description of the project's purpose")
    cx.add_argument("--profile", action="append", default=[], help="repeatable profile name")
    cx.add_argument("--workflow", action="append", default=[], help="repeatable preferred workflow id")
    cx.add_argument("--constraint", action="append", default=None, help="repeatable project guardrail")
    cx.add_argument("--decision", action="append", default=None, help="repeatable architectural decision")
    cx.add_argument("--suppress-plugin-overlaps", action="store_true")
    cx.add_argument("--sync-claude", action="store_true", help="also sync .claude/settings.local.json via focus")
    cx.add_argument("--json", action="store_true")
    ci = sub.add_parser("compact-index", help="emit ultra-compact 2-tier grouped catalog of all skills")
    ci.add_argument("--json", action="store_true")
    r = sub.add_parser("route", help="rank skills for a task without any model")
    r.add_argument("task")
    r.add_argument("--top", type=int, default=5)
    r.add_argument("--json", action="store_true")
    rc = sub.add_parser("route-check", help="score the router on evals/activation.json")
    rc.add_argument("--head", type=int, action="append",
                    help="also score with descriptions cut to N chars (repeatable), as an agent over budget shows them")
    rc.add_argument("--json", action="store_true")
    la = sub.add_parser("lint-activation", help="description overlap, cues and listing cost")
    la.add_argument("--json", action="store_true")
    lr = sub.add_parser("lint-references", help="audit progressive disclosure and reference gating across all skills")
    lr.add_argument("--json", action="store_true")
    c = sub.add_parser("catalog", help="regenerate the README catalog and counts")
    c.add_argument("--check", action="store_true")
    a = p.parse_args(argv)

    if a.source:
        global ROOT, SKILLS_DIR
        ROOT = a.source.resolve()
        SKILLS_DIR = ROOT / "skills"
        if not SKILLS_DIR.is_dir():
            sys.exit(f"no skills/ folder in {ROOT}")
    agents = getattr(a, "agent", None) or list(AGENTS)
    if a.cmd == "doctor":
        rep = doctor(agents, a.home, a.probe, project=a.project)
        print(json.dumps(rep, ensure_ascii=False, indent=2) if a.json else "", end="")
        if not a.json:
            print_doctor(rep)
        return 0 if rep["healthy"] else 1
    if a.cmd == "recommend-profile":
        rep = recommend_profile(a.project)
        if a.json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(f"Project: {rep['project']}")
            print(f"Signals: {', '.join(rep['signals']) or 'none'}")
            print(f"Recommended profiles: {', '.join(rep['recommended_profiles'])} (+ core)")
            print(f"Listing: {rep['full_library_chars']:,} -> ~{rep['estimated_listing_chars']:,} chars "
                  f"({rep['described_skills_count']} described, {rep['name_only_skills_count']} name-only)")
            print(f"Dry suggestion (not applied): {rep['suggested_command']}")
        return 0
    if a.cmd == "lint-references":
        rep = lint_references()
        if a.json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(f"References audited: {rep['total_references']} · counts: {rep['counts']}")
            if rep["unlinked"]:
                print(f"  ! unlinked ({len(rep['unlinked'])}): {', '.join(rep['unlinked'])}")
            if rep["advisory_only"]:
                print(f"  ~ advisory-only ({len(rep['advisory_only'])}): {', '.join(rep['advisory_only'][:15])}"
                      + (f" ... +{len(rep['advisory_only']) - 15} more" if len(rep["advisory_only"]) > 15 else ""))
        return 0
    if a.cmd in ("install", "uninstall"):
        names = selected_skills(a.profile, a.skill)
        fn = install if a.cmd == "install" else uninstall
        return fn(agents, names, a.home, a.dry_run)
    if a.cmd == "route":
        res = route(a.task, a.top)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            for row in res:
                print(f"{row['score']:>6}  {row['skill']:<36} {' '.join(row['matched'])}")
        return 0
    if a.cmd == "focus":
        if not a.profile and not a.clear:
            sys.exit("focus needs --profile (repeatable) or --clear")
        return focus(a.profile, a.project, a.clear, a.dry_run, a.suppress_plugin_overlaps)
    if a.cmd == "context":
        if a.init:
            p = write_project_context(
                a.project,
                profiles=a.profile or None,
                purpose=a.purpose,
                workflows=a.workflow or None,
                constraints=a.constraint,
                decisions=a.decision,
                suppress_overlaps=a.suppress_plugin_overlaps if a.suppress_plugin_overlaps else None,
            )
            ctx = load_project_context(a.project)
            if a.sync_claude and ctx["profiles"]:
                focus(ctx["profiles"], a.project, clear=False, dry=False,
                      suppress_plugin_overlaps=ctx["suppressed_plugin_overlaps"])
            if a.json:
                print(json.dumps(ctx, ensure_ascii=False, indent=2))
            else:
                print(f"Wrote {p} · profiles={ctx['profiles']} · workflows={ctx['preferred_workflows']}")
            return 0
        ctx = load_project_context(a.project)
        if a.json:
            print(json.dumps(ctx, ensure_ascii=False, indent=2))
        else:
            print(f"Project: {ctx['project']} · source: {ctx['source']}")
            if ctx["purpose"]:
                print(f"Purpose: {ctx['purpose']}")
            print(f"Profiles: {', '.join(ctx['profiles']) or 'none'}")
            if ctx["preferred_workflows"]:
                print(f"Workflows: {', '.join(ctx['preferred_workflows'])}")
            if ctx["constraints"]:
                print(f"Constraints: {'; '.join(ctx['constraints'])}")
        return 0
    if a.cmd == "discover":
        rep = discover(a.prompt, a.project, a.top)
        if a.json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            wf_tag = f" · workflow={rep['workflow']} ({rep['tier']}" + (f"/{rep['surface_mode']}" if rep["surface_mode"] else "") + ")" if rep["workflow"] else f" · tier={rep['tier']}"
            extra = f" + domains={','.join(rep['secondary_domains'])}" if rep.get("secondary_domains") else ""
            stage = f" · stage={rep['active_stage']}" if rep.get("active_stage") else ""
            print(f"Adaptive discovery{wf_tag}{extra}{stage}")
            if not rep["candidates"]:
                print(f"  no skills needed ({rep.get('reason', 'all stage skills already loaded or no strong match')})")
            for c in rep["candidates"]:
                star = "*" if c["in_project_profile"] else " "
                print(f" {star} {c['score']:>5}  {c['skill']:<34} {c['description']}")
            for hint in rep.get("project_guidance", []):
                print(f"  [{hint['skill']}] {hint['check']}")
            if rep.get("recommended_references"):
                print(f"  refs (essential): {', '.join(rep['recommended_references'])}")
            for cf in rep["plugin_conflicts"]:
                print(f"  ~ conflict: {cf['guidance']}")
        return 0
    if a.cmd == "compact-index":
        rep = compact_index()
        if a.json:
            print(json.dumps({k: v for k, v in rep.items() if k != "text"}, ensure_ascii=False, indent=2))
        else:
            print(rep["text"], end="")
            print(f"\n({rep['compact_chars']:,} chars vs {rep['full_listing_chars']:,} full — {rep['savings_pct']}% smaller)")
        return 0
    if a.cmd == "route-check":
        reps = [route_check(h) for h in [None] + (a.head or [])]
        if a.json:
            print(json.dumps(reps, ensure_ascii=False, indent=2))
        else:
            for rep in reps:
                label = f"first {rep['head']} chars" if rep["head"] else "full descriptions"
                print(f"{label:<20} first {rep['first']}/{rep['cases']}  top-3 {rep['top3']}/{rep['cases']}")
                for m in rep["misses"]:
                    print(f"    miss {m['id']:<28} got {', '.join(m['top']) or '-'}")
        return 0
    if a.cmd == "lint-activation":
        rep = lint_activation()
        if a.json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print(f"listing ≈ {rep['listing_chars']:,} chars for {len(rep['skills'])} skills")
            if rep["listing_chars"] > 8000:
                # Claude Code: 1% of a 200k window ≈ 8,000 chars. Past it, descriptions are cut (seen at
                # about 60 chars on 2026-12-12), so the opening words have to carry the routing.
                print("  over ~8,000 chars: agents with a 1-2% listing budget show only the opening words of most descriptions")
            print("\nconfusable pairs (description similarity ≥ 0.30):")
            for pr in rep["pairs"]:
                print(f"  {pr['similarity']:.2f}  {pr['a']} ~ {pr['b']}" + ("" if pr["names_each_other"] else "   (no boundary between them)"))
            print("\nper-skill flags:")
            for name, s in sorted(rep["skills"].items()):
                if s["flags"]:
                    print(f"  {name:<36} {s['chars']:>4}c  " + "; ".join(s["flags"]))
        if rep["language"]:
            print("\nnot yet in the language of their group (library.json):")
            for d in rep["language"]:
                print(f"  {d['skill']:<36} {d['is']} -> {d['standard']}  ({d['group']})")
        return 0
    if a.cmd == "catalog":
        return catalog(a.check)
    return 2


if __name__ == "__main__":
    sys.exit(main())
