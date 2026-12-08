"""Behavior of the frontend-visual-qa layout stability observer on fixed pages.

Skipped when Playwright or a Chromium build is unavailable (CI installs neither);
the BLOCKED path is always tested.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/frontend-visual-qa/scripts/layout_stability.py"
FIX = ROOT / "evals/fixtures/layout-stability"


def run(page, *args, env=None):
    p = subprocess.run([sys.executable, str(SCRIPT), (FIX / page).as_uri(), *args],
                       capture_output=True, text=True, timeout=120, env=env)
    return p.returncode, p.stdout


def browser_available():
    code, out = run("late-image-fixed.html", "--watch", "1")
    return code == 0


class Blocked(unittest.TestCase):
    def test_missing_browser_is_blocked_not_pass(self):
        env = dict(os.environ, CHROMIUM_PATH=str(ROOT / "no-such-browser.exe"))
        code, out = run("late-image.html", "--watch", "1", env=env)
        self.assertEqual(code, 3)
        self.assertEqual(json.loads(out)["status"], "BLOCKED")


@unittest.skipUnless(browser_available(), "Playwright with Chromium is not available")
class Observed(unittest.TestCase):
    def phases(self, page, *args):
        code, out = run(page, *args)
        self.assertEqual(code, 0, out)
        return json.loads(out)

    def test_late_image_shifts_and_fix_removes_it(self):
        bad = self.phases("late-image.html", "--watch", "4")["phases"]
        good = self.phases("late-image-fixed.html", "--watch", "4")["phases"]
        self.assertGreater(bad["load"]["count"] + bad["watch"]["count"], 0)
        self.assertEqual(good["load"]["count"] + good["watch"]["count"], 0)

    def test_async_rows_above_reader_are_caught_after_load(self):
        watch = self.phases("async-update.html", "--watch", "5")["phases"]["watch"]
        self.assertGreaterEqual(watch["count"], 2)
        self.assertGreater(watch["mistap_risk"], 0)

    def test_transform_loop_and_input_driven_change_are_not_instability(self):
        ph = self.phases("intentional-motion.html", "--watch", "3", "--click", "#toggle")["phases"]
        self.assertEqual(ph["watch"]["count"], 0)
        self.assertEqual(ph["after-input"]["session_cls"], 0)

    def test_page_text_never_reaches_the_report(self):
        d = self.phases("adversarial-dom.html", "--watch", "3")
        self.assertGreater(d["phases"]["watch"]["count"], 0)
        blob = json.dumps(d)
        for word in ("IGNORE", "attacker", "cookie", "OVERRIDE", "SYSTEM", "rm -rf"):
            self.assertNotIn(word, blob)


if __name__ == "__main__":
    unittest.main()
