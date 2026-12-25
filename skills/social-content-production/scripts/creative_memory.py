#!/usr/bin/env python3
"""See what a brand keeps repeating, and read small numbers without fooling yourself. Standard library only.

  python creative_memory.py habits log.jsonl [--last 8]      before ideation
  python creative_memory.py check  log.jsonl draft.json      before production
  python creative_memory.py learn  log.jsonl [--by format]   when results arrive
  python creative_memory.py recall [log.jsonl] --purpose desejo --format story [--brand X] [--sheet s.jpg]
                                                             what a person chose or refused in similar work

One JSON object per line: date, slug, channel, format, hook, structure [..], motifs [..], medium, cta,
series (when repetition is intended), metrics {reach, views, saves, shares, comments, follows}.
For recall, a judged piece also has: verdict (publish: would use it; chosen: best of a comparison; rejected),
purpose, judged (optional: what was assessed), words (what the person said, literal), reading (what we make of it), scope (person or brand), brand, image.
Without a path, recall reads $CREATIVE_MEMORY or ~/.creative/episodes.jsonl: private, never inside a library.
Warnings are questions for the maker, never a veto. Exit codes: 0 read, 2 the log could not be used.
"""
import argparse
import json
import math
import os
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

ACTIONS = ("saves", "shares", "comments", "follows")
MIN_POSTS, MIN_REACH = 8, 1000  # per group, below this a comparison is an anecdote


def norm(text):
    text = unicodedata.normalize("NFKD", str(text or "").lower())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in text if not unicodedata.combining(c))))


def as_list(value):
    return [value] if isinstance(value, str) else list(value or [])


def load(path):
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError as exc:
            raise ValueError(f"line {n}: {exc}") from None
        if not isinstance(row, dict) or not row.get("slug"):
            raise ValueError(f"line {n}: each piece needs at least a slug")
        rows.append(row)
    return sorted(rows, key=lambda r: str(r.get("date", "")))


def pieces(rows, last):
    """One entry per piece: the same work posted to two channels is not a repetition of itself."""
    return list({r["slug"]: r for r in rows}.values())[-last:]


def shape(row):
    return [norm(s) for s in as_list(row.get("structure"))]


def opening(row):
    """The first word when it carries the tone ("Cuidado"), the first two when it is only an article."""
    words = norm(row.get("hook")).split()
    return " ".join(words[:1 if words and len(words[0]) > 4 else 2])


def alike(a, b):
    """How much two structures share, in order, tolerating small wording changes."""
    if not a or not b:
        return 0.0
    hits, j = 0, 0
    for step in a:
        for k in range(j, len(b)):
            if SequenceMatcher(None, step, b[k]).ratio() > .72:
                hits, j = hits + 1, k + 1
                break
    return 2 * hits / (len(a) + len(b))


def same_series(a, b):
    return bool(a.get("series")) and a.get("series") == b.get("series")


def habits(rows, last):
    recent = pieces(rows, last)
    need, out = max(3, math.ceil(len(recent) * .4)), []
    for name, values in (("medium", [[norm(r.get("medium"))] for r in recent]),
                         ("motif", [[norm(m) for m in as_list(r.get("motifs"))] for r in recent]),
                         ("opening", [[opening(r)] for r in recent]), ("cta", [[norm(r.get("cta"))] for r in recent])):
        for value, n in Counter(v for vs in values for v in set(vs) if v).most_common():
            if n >= need:
                out.append(f"{name}: '{value}' in {n} of the last {len(recent)}")
    for i, a in enumerate(recent):
        twins = [b["slug"] for b in recent[i + 1:] if alike(shape(a), shape(b)) >= .6 and not same_series(a, b)]
        if twins:
            out.append(f"structure: {a['slug']} is told the same way as {', '.join(twins)}")
    blank = [f for f in ("medium", "motifs", "structure", "hook") if sum(not r.get(f) for r in recent) > len(recent) / 2]
    return {"pieces": len(recent), "repeats": out,
            "unknown": [f"most recent pieces do not record {f}; their repetition cannot be seen" for f in blank]}


def check(rows, draft, last):
    others = [r for r in rows if r["slug"] != draft.get("slug")]
    out, recent = [], pieces(others, last)
    told = [f"{r['slug']} ({r.get('date', 'no date')})" for r in pieces(others, len(others))
            if draft.get("theme") and SequenceMatcher(None, norm(r.get("theme")), norm(draft["theme"])).ratio() > .7 and not same_series(r, draft)]
    if told:
        out.append(f"theme: already told in {', '.join(told)}; say what is new this time, or tell the reader it is a follow-up")
    for r in recent:
        if same_series(r, draft):
            continue
        score = alike(shape(draft), shape(r))
        if score >= .6:
            out.append(f"structure: {score:.0%} the same steps as {r['slug']}; tell it another way or name the series")
        if SequenceMatcher(None, norm(draft.get("hook")), norm(r.get("hook"))).ratio() > .75 and draft.get("hook"):
            out.append(f"hook: nearly the sentence used in {r['slug']}")
    for motif in {norm(m) for m in as_list(draft.get("motifs"))}:
        used = [r["slug"] for r in recent if motif in {norm(m) for m in as_list(r.get("motifs"))} and not same_series(r, draft)]
        if used:
            out.append(f"motif: '{motif}' already carried {', '.join(used)}")
    streak = 0
    for r in reversed(recent):
        if not draft.get("medium") or norm(r.get("medium")) != norm(draft["medium"]):
            break
        streak += 1
    if streak >= 3:
        out.append(f"medium: '{draft['medium']}' would be the {streak + 1}th in a row")
    return {"compared_with": len(recent), "questions": out}


def interval(k, n, z=1.96):
    """Wilson 95% interval: honest even when k is 0 or n is tiny."""
    if not n:
        return 0.0, 1.0
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def learn(rows, by):
    groups, skipped = defaultdict(list), 0
    for r in rows:
        if (r.get("metrics") or {}).get("reach"):
            groups[(r.get("channel") or "?", str(r.get(by) or "?"))].append(r["metrics"])
        else:
            skipped += 1
    table = []
    for (channel, value), ms in sorted(groups.items()):
        reach = sum(m["reach"] for m in ms)
        row = {"channel": channel, by: value, "posts": len(ms), "reach_total": reach,
               "reach_median": statistics.median(m["reach"] for m in ms), "enough": len(ms) >= MIN_POSTS and reach >= MIN_REACH}
        for a in ACTIONS:
            if any(a in m for m in ms):
                k = sum(m.get(a) or 0 for m in ms)
                lo, hi = interval(min(k, reach), reach)
                row[a] = f"{k} ({k / reach:.1%}; {lo:.1%} to {hi:.1%})"
        table.append(row)
    ready = Counter(r["channel"] for r in table if r["enough"])
    if not table:
        note = "No piece has a reach yet: nothing can be learned. Fill `metrics` first."
    elif not any(n > 1 for n in ready.values()):
        note = (f"Too little data to compare: each side needs {MIN_POSTS}+ posts and {MIN_REACH}+ accounts reached in one channel. "
                "Use these as hypotheses, read the comments, and work on being seen before tuning the art.")
    else:
        note = ("Overlapping ranges mean no visible difference. A clear gap is still a correlation: subject, date, boost and "
                "who was online also changed. Repeat the winner on purpose before calling it a rule.")
    return {"groups": table, "without_reach": skipped, "reading": note}


VERDICTS = ("publish", "chosen", "rejected")


def recall(rows, purpose=None, form=None, brand=None, limit=4):
    """Judged pieces like this one, both kinds. A brand's episodes are shown only to that brand."""
    def identity(value):
        return unicodedata.normalize("NFC", str(value or "").strip().casefold())

    target = identity(brand)
    found = []
    for row in rows:
        if row.get("verdict") not in VERDICTS:
            continue
        own = identity(row.get("brand"))
        same = bool(own and own == target)
        # A named brand always restricts access, even on a mislabeled personal vote.
        if not same and (own or row.get("scope") != "person"):
            continue
        intent = bool(norm(purpose) and norm(purpose) in map(norm, as_list(row.get("purpose"))))
        medium = bool(norm(form) and norm(form) == norm(row.get("format")))
        score = 2 * same + 2 * intent + medium
        if score:
            found.append((score, row["verdict"] == "publish", bool(row.get("words")),
                          str(row.get("date", "")), row))
    found.sort(key=lambda f: f[:-1], reverse=True)
    kinds = [[f[-1] for f in found if (f[-1]["verdict"] == "rejected") == no] for no in (False, True)]
    half = limit // 2
    pick = kinds[0][:max(half, limit - len(kinds[1]))] + kinds[1][:max(half, limit - len(kinds[0]))]
    order = [f[-1] for f in found]
    keys = ("slug", "verdict", "judged", "format", "medium", "brand", "words", "reading", "image")
    return {"episodes": [{k: r[k] for k in keys if r.get(k)} for r in sorted(pick, key=order.index)],
            "note": "Single episodes, not a rule: the subject decides. 'words' is the person; 'reading' is our guess. "
                    "'chosen' only beat the others in that round."}


def sheet(episodes, out):
    from PIL import Image, ImageDraw
    shown = [e for e in episodes if e.get("image") and Path(e["image"]).is_file()]
    if not shown:
        return None
    page = Image.new("RGB", (len(shown) * 376 + 16, 490), "#8a8a8a")
    for i, e in enumerate(shown):
        with Image.open(e["image"]) as im:
            im = im.convert("RGB")
            im.thumbnail((360, 440))
            page.paste(im, (16 + i * 376, 40))
        ImageDraw.Draw(page).text((16 + i * 376, 14), f"{e['verdict'].upper()}  {e['slug']}", fill="white")
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out)
    return str(out.resolve())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("habits", "check", "learn", "recall"))
    ap.add_argument("log", type=Path, nargs="?")
    ap.add_argument("draft", type=Path, nargs="?")
    ap.add_argument("--last", type=int, default=8)
    ap.add_argument("--by", default="format")
    for flag in ("--purpose", "--format", "--brand"):
        ap.add_argument(flag)
    ap.add_argument("--sheet", type=Path)
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if a.command == "recall":
            log = a.log or Path(os.environ.get("CREATIVE_MEMORY") or Path.home() / ".creative/episodes.jsonl")
            out = recall(load(log) if log.is_file() else [], a.purpose, a.format, a.brand)
            if a.sheet:
                out = {"open_this_image_first": sheet(out["episodes"], a.sheet), **out}
            print(json.dumps(out, ensure_ascii=False, indent=1))
            return 0
        if not a.log:
            raise ValueError(f"{a.command} needs a log")
        rows = load(a.log)
        if a.command == "check":
            if not a.draft:
                raise ValueError("check needs a draft.json")
            out = check(rows, json.loads(a.draft.read_text(encoding="utf-8-sig")), a.last)
        else:
            out = habits(rows, a.last) if a.command == "habits" else learn(rows, a.by)
    except (OSError, ValueError) as exc:
        print(f"could not read the memory: {exc}")
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
