"""Creative builds get 1800 s, simple tasks keep the shorter default, and the env var overrides both."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evals"), str(ROOT / "scripts")]
import run_agents  # noqa: E402


class ExecTimeout(unittest.TestCase):
    def setUp(self):
        self.tasks = {t["id"]: t for t in json.loads((ROOT / "evals/agents.json").read_text(encoding="utf-8"))["tasks"]}

    def test_creative_builds_get_1800_and_simple_tasks_keep_the_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("EVAL_EXEC_TIMEOUT", None)
            self.assertEqual(run_agents.exec_timeout(self.tasks["creative-prumo"]), 1800)
            self.assertEqual(run_agents.exec_timeout(self.tasks["creative-tara-e1"]), 1800)
            self.assertEqual(run_agents.exec_timeout(self.tasks["verify-checkout"]), run_agents.EXEC_TIMEOUT)
            self.assertLess(run_agents.EXEC_TIMEOUT, 1800)

    def test_env_overrides_every_task(self):
        with mock.patch.dict(os.environ, {"EVAL_EXEC_TIMEOUT": "120"}):
            self.assertEqual(run_agents.exec_timeout(self.tasks["creative-prumo"]), 120)


if __name__ == "__main__":
    unittest.main()
