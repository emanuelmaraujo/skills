"""The spend stop of the selection suite: no model is called here."""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
import run_agents as ra  # noqa: E402


class BudgetTests(unittest.TestCase):
    def test_stops_starting_runs_at_the_limit(self):
        b = ra.Budget(1.0)
        b.add(0.6)
        self.assertTrue(b.open())
        b.add(0.4)
        self.assertFalse(b.open())

    def test_unpriced_runs_are_counted_not_hidden(self):
        b = ra.Budget(1.0)
        for _ in range(4):  # timeouts never report a cost; they must still close the budget
            b.add(None)
        self.assertEqual(b.unpriced, 4)
        self.assertFalse(b.open())

    def test_a_closed_budget_never_starts_the_agent(self):
        b = ra.Budget(0.0)
        with tempfile.TemporaryDirectory() as tmp:
            case = {"id": "x", "prompt": "p", "expect": ["a"]}
            r = ra.run_one("claude", case, pathlib.Path(tmp), pathlib.Path(tmp), "t", {"a"}, budget=b)
        self.assertEqual((r["status"], r["correct"]), ("skipped-budget", False))

    def test_staging_copies_this_checkout_and_drops_user_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = ra.stage_selection(pathlib.Path(tmp))
            staged = {p.parent.name for p in pathlib.Path(tmp, ".claude/skills").glob("*/SKILL.md")}
        self.assertEqual(staged, set(ra.skills.library_skills()))
        self.assertIn("project,local", args)



class Isolation(unittest.TestCase):
    def test_an_isolated_run_that_reaches_an_installed_library_is_named(self):
        def used(command):
            return json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": command}}]}})
        root = str(ra.ROOT)
        for path in (root + "\\skills\\ai-governance\\SKILL.md", root.replace("\\", "/") + "/skills/ai-governance/SKILL.md"):
            self.assertEqual(len(ra.leaked(used("cat " + path))), 1, path)
        self.assertEqual(ra.leaked(used("cat .claude/skills/ai-governance/SKILL.md; ls C:/tmp/skills/x")), [])
        self.assertIn("claudeMdExcludes", " ".join(ra.ISOLATED))


if __name__ == "__main__":
    unittest.main()
