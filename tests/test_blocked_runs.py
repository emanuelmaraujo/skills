"""A run the provider cut short is blocked: it is never averaged as if the agent had failed."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
import run_agents  # noqa: E402


def run(status, passed):
    return {"runner": "claude", "id": "t", "condition": "with", "split": "dev", "status": status, "seconds": 1,
            "check": {"passed": passed, "total": 10}}


class BlockedRuns(unittest.TestCase):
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
