#!/usr/bin/env python3
"""Refresh small shared references carried by standalone skill packages. --check only reports drift."""
import pathlib
import sys

SHARED = ['quality-gates.md', 'evaluation.md', 'creative-gates.md', 'visual-thesis.md', 'brand-memory.md']


def main(check=False):
    root = pathlib.Path(__file__).resolve().parents[1]
    drift = []
    for skill in (root / 'skills').glob('*/SKILL.md'):
        content = skill.read_text(encoding='utf-8')
        for name in SHARED:
            if f'(references/{name})' in content:
                target = skill.parent / 'references' / name
                source = (root / 'docs' / name).read_bytes()
                if target.is_file() and target.read_bytes() == source:
                    continue
                drift.append(str(target.relative_to(root)))
                if not check:
                    target.parent.mkdir(exist_ok=True)
                    target.write_bytes(source)
    print('\n'.join([f"{'stale' if check else 'updated'}: {d}" for d in drift]) or 'shared references up to date')
    return 1 if check and drift else 0


if __name__ == '__main__':
    raise SystemExit(main('--check' in sys.argv[1:]))
