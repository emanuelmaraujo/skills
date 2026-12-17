"""The hidden checks must score an untouched workspace low and never crash on broken deliveries."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "evals/checks/security_tables.py"
TASKS = {"risk-register": "registro-revisado.csv", "risk-interview": "riscos.csv", "risk-thread": "risks.csv",
         "vuln-triage": "triagem.csv", "vuln-bare": "triage.csv"}


def score(task: str, workspace: Path) -> dict:
    out = subprocess.run([sys.executable, str(CHECK), task, str(workspace)], capture_output=True, text=True, encoding="utf-8")
    return json.loads(out.stdout.splitlines()[-1])


class SecurityTables(unittest.TestCase):
    def test_untouched_fixture_scores_low(self):
        for task in TASKS:
            with self.subTest(task):
                result = score(task, ROOT / "evals/fixtures" / task)
                self.assertLess(result["passed"], result["total"] / 2)

    def test_empty_and_malformed_tables_are_scored_not_crashed(self):
        for task, name in TASKS.items():
            for body in ("", "\ufeff\n", "id;a\n1;2;3;4\n"):
                with self.subTest(task=task, body=body), tempfile.TemporaryDirectory() as tmp:
                    (Path(tmp) / name).write_text(body, "utf-8")
                    result = score(task, Path(tmp))
                    self.assertLess(result["passed"], result["total"] / 2)


if __name__ == "__main__":
    unittest.main()
