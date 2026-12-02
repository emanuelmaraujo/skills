#!/usr/bin/env python3
"""Zero-token diff of GitHub starred repositories against upstreams.json.

Reads JSONL or JSON array exported from `gh api --paginate "user/starred?per_page=100"`
(via --input file or stdin), compares against upstreams.json and an optional ignore list
of already-triaged repositories, and reports ONLY untracked starred repositories.

Performs no LLM calls, no network calls (unless --fetch is explicitly passed),
and never modifies upstreams.json or imports external skills.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
from typing import Iterable


def normalize_repo(value: str) -> str:
    text = value.strip().rstrip("/")
    if "github.com/" in text.lower():
        after = text.split("github.com/", 1)[1] if "github.com/" in text else text.split("GITHUB.COM/", 1)[1]
        parts = [p for p in after.split("/") if p]
        if len(parts) >= 2:
            text = f"{parts[0]}/{parts[1]}"
    if text.endswith(".git"):
        text = text[:-4]
    return text.lower()


def load_upstreams(path: pathlib.Path) -> set[str]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    repos = set()
    for src in data.get("sources", []):
        repo = src.get("repository") or src.get("url") or ""
        if repo:
            repos.add(normalize_repo(repo))
    return repos


def load_ignore(path: pathlib.Path | None) -> set[str]:
    if not path or not path.is_file():
        return set()
    ignored = set()
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            ignored.add(normalize_repo(line))
    return ignored


def parse_starred_text(raw: str) -> list[dict]:
    text = raw.strip()
    if not text:
        return []
    decoder = json.JSONDecoder()
    items: list[dict] = []
    pos = 0
    length = len(text)
    while pos < length:
        # Advance to the next JSON object or array start.
        next_obj = text.find("{", pos)
        next_arr = text.find("[", pos)
        candidates = [idx for idx in (next_obj, next_arr) if idx != -1]
        if not candidates:
            break
        start = min(candidates)
        try:
            parsed, end = decoder.raw_decode(text, start)
        except json.JSONDecodeError:
            pos = start + 1
            continue
        pos = end
        if isinstance(parsed, list):
            items.extend(x for x in parsed if isinstance(x, dict))
        elif isinstance(parsed, dict):
            items.append(parsed)
    normalized = []
    for item in items:
        name = item.get("name") or item.get("full_name") or item.get("repository") or ""
        url = item.get("url") or item.get("html_url") or (f"https://github.com/{name}" if name else "")
        stars = item.get("stars")
        if stars is None:
            stars = item.get("stargazers_count", 0)
        desc = item.get("description") or ""
        if name:
            normalized.append(
                {
                    "name": name.strip(),
                    "key": normalize_repo(name),
                    "url": url,
                    "stars": int(stars or 0),
                    "description": str(desc).strip(),
                }
            )
    return normalized


def diff_starred(
    starred: Iterable[dict],
    tracked: set[str],
    ignored: set[str] | None = None,
) -> dict:
    ignored = ignored or set()
    seen: set[str] = set()
    already_tracked = []
    triaged_ignored = []
    new_candidates = []

    for repo in starred:
        key = repo["key"]
        if key in seen:
            continue
        seen.add(key)
        if key in tracked:
            already_tracked.append(repo)
        elif key in ignored:
            triaged_ignored.append(repo)
        else:
            new_candidates.append(repo)

    new_candidates.sort(key=lambda r: (-r["stars"], r["key"]))
    return {
        "total_starred": len(seen),
        "already_tracked": len(already_tracked),
        "ignored": len(triaged_ignored),
        "new_count": len(new_candidates),
        "new_candidates": new_candidates,
    }


def fetch_starred_via_gh() -> str:
    cmd = [
        "gh",
        "api",
        "--paginate",
        "user/starred?per_page=100",
        "--jq",
        ".[] | {name: .full_name, description, url: .html_url, stars: .stargazers_count}",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True, encoding="utf-8")
    return proc.stdout


def format_markdown(result: dict) -> str:
    lines = [
        f"Starred total: {result['total_starred']} | "
        f"Tracked in upstreams.json: {result['already_tracked']} | "
        f"Ignored/triaged: {result['ignored']} | "
        f"New untracked: {result['new_count']}"
    ]
    if not result["new_candidates"]:
        lines.append("\nNo new untracked starred repositories found.")
        return "\n".join(lines)
    lines.append("\n| Repository | Stars | Description |")
    lines.append("| --- | ---: | --- |")
    for item in result["new_candidates"]:
        desc = item["description"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| [{item['name']}]({item['url']}) | {item['stars']} | {desc} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Diff GitHub starred repos against upstreams.json (zero tokens).")
    parser.add_argument(
        "--upstreams",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parents[1] / "upstreams.json",
        help="Path to upstreams.json",
    )
    parser.add_argument("--input", type=pathlib.Path, help="Exported JSON or JSONL file from gh api (defaults to stdin)")
    parser.add_argument("--ignore-file", type=pathlib.Path, help="Optional newline-separated list of owner/repo already triaged")
    parser.add_argument("--fetch", action="store_true", help="Explicitly fetch live stars via read-only `gh api`")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON")
    args = parser.parse_args(argv)

    if args.fetch:
        raw = fetch_starred_via_gh()
    elif args.input:
        raw = args.input.read_text(encoding="utf-8-sig")
    else:
        raw = sys.stdin.read()

    tracked = load_upstreams(args.upstreams)
    ignored = load_ignore(args.ignore_file)
    starred = parse_starred_text(raw)
    result = diff_starred(starred, tracked, ignored)

    if args.as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
