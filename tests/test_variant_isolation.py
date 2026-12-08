"""The variant condition must actually serve the patched skill, even inside a git workspace."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
import run_agents  # noqa: E402


class VariantIsolation(unittest.TestCase):
    def test_patch_applies_inside_a_git_workspace(self):
        task = next(t for t in json.loads((ROOT / "evals/agents.json").read_text(encoding="utf-8"))["tasks"]
                    if t.get("variant"))
        canonical = (ROOT / "skills" / task["variant"]["skill"] / "SKILL.md").read_text(encoding="utf-8")
        for patched in (True, False):
            with tempfile.TemporaryDirectory() as ws:
                subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
                args = run_agents.variant_args(task, Path(ws), patched)
                self.assertEqual(args, ("--setting-sources", "project,local"))
                text = (Path(ws) / ".claude/skills" / task["variant"]["skill"] / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(text != canonical, patched)


if __name__ == "__main__":
    unittest.main()
