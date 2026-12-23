#!/usr/bin/env python3
"""Where the time of a benchmark run went, from its stream-json log.

  python evals/creative/where_time_goes.py build/.../holdout [--brief cinema] [--calls 5]

Wall time is split between the model writing and each kind of tool call, on the main thread. Parallel calls are not
counted twice: each instant goes to one label. A subagent is one block for its caller.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from datetime import datetime
from pathlib import Path

KINDS = [("image", r"imagine\.py(?! check)|codex(\.exe)? exec"), ("review tool", r"visual_gate|pptx_preview|contact_sheet|audit|desvio\.py|lint|release\.json"),
         ("listen", r"listen\.py|\bagy\b"), ("wait", r"\bsleep\b|Start-Sleep|until |while "),
         ("render", r"playwright|chrome|--headless|render|film\.py|ffmpeg|blender|build|export|shot|captur"), ("read", r"^\s*(ls|cat|head|sed -n|grep|find|Get-C|cd [^&;]+ && (ls|cat))")]


def kind(name: str, inp: dict) -> str:
    if name in ("Agent", "Task"):
        return "subagent"
    if name == "Skill":
        return "skill load"
    if name in ("Read", "Glob", "Grep"):
        path = str(inp.get("file_path", ""))
        return "look at image" if re.search(r"\.(png|jpe?g|webp)$", path, re.I) else "read"
    if name in ("Write", "Edit"):
        return "write file"
    if name in ("TaskOutput", "BashOutput", "Monitor"):
        return "wait"
    cmd = str(inp.get("command", ""))
    return next((k for k, rx in KINDS if re.search(rx, cmd, re.I)), "other command")


def analyse(log: Path) -> dict:
    when = lambda d: datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()  # noqa: E731
    opened, spent, calls, marks, result = {}, collections.Counter(), [], [], {}
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "result":
            result = d
        if d.get("type") not in ("assistant", "user") or d.get("parent_tool_use_id") or "timestamp" not in d:
            continue
        t, content = when(d), d["message"]["content"]
        marks.append(t)
        for c in content if isinstance(content, list) else []:
            if c.get("type") == "tool_use":
                opened[c["id"]] = (t, kind(c["name"], c["input"]), c["name"], str(c["input"].get("command") or c["input"].get("description") or c["input"].get("file_path") or c["input"].get("skill") or "")[:150])
            elif c.get("type") == "tool_result" and c.get("tool_use_id") in opened:
                t0, k, name, what = opened.pop(c["tool_use_id"])
                calls.append((t0, t, k, name, what))
    if not marks:
        return {}
    edges = sorted({marks[0], marks[-1], *[x for c in calls for x in c[:2]]})
    for a, b in zip(edges, edges[1:]):
        live = [c for c in calls if c[0] <= a and c[1] >= b]
        spent[min(live, key=lambda c: c[0])[2] if live else "model"] += b - a
    use = result.get("usage", {})
    return {"total": marks[-1] - marks[0], "spent": spent, "calls": calls, "n": len(calls), "cost": result.get("total_cost_usd"),
            "models": {m: (u["outputTokens"], u["cacheReadInputTokens"] + u["cacheCreationInputTokens"] + u["inputTokens"]) for m, u in result.get("modelUsage", {}).items()}, "usage": use}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", type=Path)
    ap.add_argument("--brief", action="append")
    ap.add_argument("--calls", type=int, default=0, help="also print the N slowest calls")
    a = ap.parse_args()
    arms: dict[str, list] = collections.defaultdict(list)
    for log in sorted(a.runs.glob("*.jsonl")):
        brief, arm = log.stem.split("-")[:2]
        if a.brief and brief not in a.brief:
            continue
        r = analyse(log)
        if not r:
            continue
        arms[arm].append(r)
        out, inp = (sum(v[i] for v in r["models"].values()) for i in (0, 1))
        print(f"{log.stem:<20} {r['total']:5.0f}s calls {r['n']:3d} out {out/1000:5.1f}k in {inp/1e6:4.1f}M | " + ", ".join(f"{k} {v:.0f}" for k, v in r["spent"].most_common() if v >= 5))
        for c in sorted(r["calls"], key=lambda c: c[0] - c[1])[:a.calls]:
            print(f"      {c[1]-c[0]:5.0f}s {c[2]:<13} {c[4]!r}")
    for arm, rs in arms.items():
        tot = sum((r["spent"] for r in rs), collections.Counter())
        print(f"\n{arm}: {len(rs)} runs, mean {sum(tot.values())/len(rs):.0f}s | " + ", ".join(f"{k} {v/len(rs):.0f}s ({100*v/sum(tot.values()):.0f}%)" for k, v in tot.most_common(9)))


if __name__ == "__main__":
    main()
