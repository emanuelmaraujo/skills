"""The variant condition must actually serve the patched skill, even inside a git workspace."""
import difflib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
import run_agents  # noqa: E402

SKILL = "security-audit"


def synthetic_patch(folder: Path) -> Path:
    """A one-line patch against the current SKILL.md, so the test never depends on a stored variant."""
    old = (ROOT / "skills" / SKILL / "SKILL.md").read_bytes().decode("utf-8").splitlines(keepends=True)
    eol = "\r\n" if old[0].endswith("\r\n") else "\n"  # match the checkout's line endings
    new = old + [f"<!-- variant probe -->{eol}"]
    patch = folder / "probe.diff"
    patch.write_bytes("".join(difflib.unified_diff(old, new, "a/SKILL.md", "b/SKILL.md")).encode("utf-8"))
    return patch


class VariantIsolation(unittest.TestCase):
    def test_patch_applies_inside_a_git_workspace(self):
        canonical = (ROOT / "skills" / SKILL / "SKILL.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            task = {"variant": {"skill": SKILL, "patch": str(synthetic_patch(Path(tmp)))}}
            for patched in (True, False):
                with tempfile.TemporaryDirectory() as ws:
                    subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
                    args = run_agents.variant_args(task, Path(ws), patched)
                    self.assertEqual(args, ("--setting-sources", "project,local"))
                    text = (Path(ws) / ".claude/skills" / SKILL / "SKILL.md").read_text(encoding="utf-8")
                    self.assertEqual(text != canonical, patched)


if __name__ == "__main__":
    unittest.main()
