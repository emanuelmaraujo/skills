#!/usr/bin/env python3
"""Refresh the shared references carried by standalone skill packages.

  python scripts/sync_skill_references.py            write stale copies
  python scripts/sync_skill_references.py --check    only report drift and orphans; exit 1 if any
  python scripts/sync_skill_references.py --prune    also delete orphan copies

`quality-gates.md` is assembled: the core in docs/quality-gates.md plus the parts of the family
that library.json gives the skill. The other shared files are copied as they are. An orphan is a
top-level copy of a shared file (same name and title) that no link reaches from the package's SKILL.md: nothing would ever refresh it.
"""
from __future__ import annotations

import argparse
import functools
import json
import pathlib
import re

SHARED = ['quality-gates.md', 'evaluation.md', 'creative-gates.md', 'visual-thesis.md', 'brand-memory.md']
DEFAULT_FAMILY = 'engineering'
PART = re.compile(r'^<!-- part:([a-z]+) -->\n', re.M)
DOCS_ONLY = re.compile(r'<!-- docs-only -->\n.*?<!-- /docs-only -->\n\n?', re.S)
# [text](target) and the reference form, [label]: target
LINK = re.compile(r'\[[^\]]*\]\(<?([^)#\s>]+)|^ {0,3}\[[^\]]+\]:\s*<?([^#\s>]+)', re.M)


def family_of(skill: str, library: dict) -> str:
    """The skill's own entry wins over its group's."""
    families = library.get('guide_families', {})
    for name, f in families.items():
        if skill in f.get('skills', []):
            return name
    groups = {g['id'] for g in library.get('groups', []) if skill in g['skills']}
    for name, f in families.items():
        if groups & set(f.get('groups', [])):
            return name
    return DEFAULT_FAMILY


def assemble(core: str, family: str) -> str:
    """Core with each part marker replaced by the family's part; a missing or unused part is an error."""
    pieces = PART.split(family)
    parts = dict(zip(pieces[1::2], pieces[2::2]))
    wanted = PART.findall(core)
    if sorted(parts) != sorted(wanted):
        raise ValueError(f'guide parts differ: core wants {sorted(wanted)}, family has {sorted(parts)}')
    return PART.sub(lambda m: parts[m.group(1)].rstrip('\n') + '\n', DOCS_ONLY.sub('', core))


@functools.lru_cache(maxsize=None)
def _guide(root: pathlib.Path, family: str) -> bytes:
    docs = root / 'docs'
    return assemble((docs / 'quality-gates.md').read_text(encoding='utf-8'),
                    (docs / 'quality-gates' / f'{family}.md').read_text(encoding='utf-8')).encode('utf-8')


@functools.lru_cache(maxsize=None)
def _library(root: pathlib.Path) -> dict:
    f = root / 'library.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.is_file() else {}


def expected(root: pathlib.Path, skill: str, name: str) -> bytes | None:
    """What the package's copy of a shared file must contain; None when the library has no source for it."""
    if not (root / 'docs' / name).is_file():
        return None
    if name == 'quality-gates.md' and (root / 'docs' / 'quality-gates').is_dir():
        return _guide(root, family_of(skill, _library(root)))
    return (root / 'docs' / name).read_text(encoding='utf-8').encode('utf-8')


def same(path: pathlib.Path, want: bytes) -> bool:
    """Equal apart from line endings, which git may convert on checkout."""
    return path.is_file() and path.read_bytes().replace(b'\r\n', b'\n') == want


def is_shared_copy(root: pathlib.Path, f: pathlib.Path) -> bool:
    """Same title as the library's document. A package's own file that only shares the name is not ours to delete."""
    title = lambda p: next((l.strip() for l in p.read_text(encoding='utf-8').splitlines() if l.startswith('# ')), None)
    source = root / 'docs' / f.name
    return source.is_file() and title(source) is not None and title(f) == title(source)


def reachable(package: pathlib.Path) -> set[pathlib.Path]:
    """Files of the package that links reach from SKILL.md, through other references too."""
    seen, todo = set(), [(package / 'SKILL.md').resolve()]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        if f.suffix == '.md' and f.is_file():
            urls = [a or b for a, b in LINK.findall(f.read_text(encoding='utf-8'))]
            todo += [(f.parent / u).resolve() for u in urls if '://' not in u]
    return seen


def inspect(root: pathlib.Path) -> tuple[list, list, list]:
    """(stale shared copies, orphan shared copies, other references nothing links to)"""
    stale, orphans, unlinked = [], [], []
    for skill in sorted((root / 'skills').glob('*/SKILL.md')):
        package, seen = skill.parent, reachable(skill.parent)
        for name in SHARED:
            copy = package / 'references' / name
            want = expected(root, package.name, name)
            if copy.resolve() in seen and want is not None and not same(copy, want):
                stale.append((copy, want))
        for f in sorted((package / 'references').rglob('*')):
            if f.is_file() and f.suffix == '.md' and f.resolve() not in seen:
                ours = f.name in SHARED and f.parent == package / 'references' and is_shared_copy(root, f)
                (orphans if ours else unlinked).append(f)
    return stale, orphans, unlinked


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 allow_abbrev=False)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='write nothing; exit 1 on stale or orphan copies')
    mode.add_argument('--prune', action='store_true', help='also delete orphan copies of shared files')
    ap.add_argument('--root', type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1],
                    help='repository to work on (default: this one)')
    a = ap.parse_args(argv)
    root = a.root.resolve()
    stale, orphans, unlinked = inspect(root)
    rel = lambda f: f.relative_to(root).as_posix()
    for copy, want in stale:
        if not a.check:
            copy.parent.mkdir(exist_ok=True)
            copy.write_bytes(want)
        print(f"{'stale' if a.check else 'updated'}: {rel(copy)}")
    for f in orphans:
        if a.prune:
            f.unlink()
        print(f"{'deleted' if a.prune else 'orphan'}: {rel(f)}" + ('' if a.prune else ' (link it or run --prune)'))
    for f in unlinked:
        print(f'unlinked: {rel(f)} (no link reaches it; not a shared file, so never deleted here)')
    if not stale and not orphans:
        print('shared references up to date')
    return 1 if (a.check and stale) or (orphans and not a.prune) else 0


if __name__ == '__main__':
    raise SystemExit(main())
