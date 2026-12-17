"""A run the provider cut short is blocked: it is never averaged as if the agent had failed."""
<<<<<<< HEAD
import json
import sys
import unittest
from pathlib import Path
=======
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
>>>>>>> origin/main

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
import run_agents  # noqa: E402


def run(status, passed):
    return {"runner": "claude", "id": "t", "condition": "with", "split": "dev", "status": status, "seconds": 1,
            "check": {"passed": passed, "total": 10}}


<<<<<<< HEAD
class BlockedRuns(unittest.TestCase):
=======
LIMIT = json.dumps({"type": "result", "subtype": "success", "is_error": True, "api_error_status": 429})


def agent_printing(*lines):
    """Replaces the agent by a process that only prints these events."""
    code = "print(" + repr("\n".join(lines)) + ")"
    return mock.patch.object(run_agents, "command", lambda *a, **k: ([sys.executable, "-c", code], dict(os.environ)))


class BlockedRuns(unittest.TestCase):
    def test_a_rejected_request_is_not_a_provider_cut(self):
        for code in (400, 401, None):
            event = json.dumps({"type": "result", "is_error": True, "api_error_status": code})
            self.assertFalse(run_agents.api_blocked(event), code)

    def select(self, expect, *lines):
        with tempfile.TemporaryDirectory() as tmp, agent_printing(*lines):
            return run_agents.run_one("claude", {"id": "x", "prompt": "p", "expect": expect}, Path(tmp), Path(tmp), "t", {"a"})

    def test_a_cut_selection_is_neither_right_nor_wrong(self):
        for expect in (["a"], []):
            r = self.select(expect, LIMIT)
            self.assertEqual((r["status"], r["correct"]), ("blocked-api", False))

    def test_a_skill_loaded_before_the_cut_still_counts(self):
        call = json.dumps({"type": "tool_use", "name": "Skill", "input": {"skill": "a"}})
        r = self.select(["a"], call, LIMIT)
        self.assertEqual((r["status"], r["correct"]), ("observed", True))

    def test_another_skill_before_the_cut_does_not_make_a_miss(self):
        call = json.dumps({"type": "tool_use", "name": "Skill", "input": {"skill": "a"}})
        r = self.select(["b"], call, LIMIT)
        self.assertEqual((r["status"], r["correct"], r["wrong"]), ("blocked-api", False, ["a"]))
        r = self.select([], call, LIMIT)
        self.assertEqual((r["status"], r["correct"], r["wrong"]), ("observed", False, ["a"]))

    def test_an_agent_that_failed_to_start_is_not_right_for_staying_quiet(self):
        with mock.patch.object(run_agents, "command", lambda *a, **k: ([sys.executable, "-c", "raise SystemExit(1)"], dict(os.environ))), \
                tempfile.TemporaryDirectory() as tmp:
            r = run_agents.run_one("claude", {"id": "x", "prompt": "p", "expect": []}, Path(tmp), Path(tmp), "t", {"a"})
        self.assertEqual((r["status"], r["correct"]), ("exit-1", False))

    def test_a_cut_task_is_marked_and_left_out_of_the_printed_total(self):
        suite = ROOT / "evals/execution.json"
        task = next(t["id"] for t in json.loads(suite.read_text(encoding="utf-8"))["tasks"] if t.get("skill"))
        with tempfile.TemporaryDirectory() as tmp, agent_printing(LIMIT), contextlib.redirect_stdout(io.StringIO()) as out:
            argv = ["run_agents.py", "--suite", str(suite), "--label", "t", "--runner", "claude", "--case", task,
                    "--condition", "without", "--out", tmp]
            with mock.patch.object(sys, "argv", argv):
                run_agents.main()
            saved = json.loads(Path(tmp, "t.json").read_text(encoding="utf-8"))
        self.assertEqual([r["status"] for r in saved["results"]], ["blocked-api"])
        self.assertIn("criteria 0/0", out.getvalue())
        self.assertIn("blocked by the provider 1", out.getvalue())

>>>>>>> origin/main
    def test_only_a_provider_error_in_the_result_blocks_a_run(self):
        limit = json.dumps({"type": "result", "subtype": "success", "is_error": True, "api_error_status": 429})
        fine = json.dumps({"type": "result", "subtype": "success", "is_error": False})
        quoted = json.dumps({"type": "assistant", "text": limit})
        self.assertTrue(run_agents.api_blocked("noise\n" + limit + "\n"))
        self.assertFalse(run_agents.api_blocked(quoted + "\n" + fine))
        self.assertFalse(run_agents.api_blocked(""))

    def test_summary_leaves_blocked_runs_out_of_the_mean(self):
        row = run_agents.summarize([run("observed", 8), run("blocked-api", 0)])[0]
        self.assertEqual((row["n"], row["blocked"], row["mean_fraction"]), (1, 1, 0.8))

    def test_a_fully_blocked_cell_has_no_mean(self):
        row = run_agents.summarize([run("blocked-api", 0)])[0]
        self.assertEqual((row["n"], row["blocked"], row["mean_fraction"]), (0, 1, None))


if __name__ == "__main__":
    unittest.main()
