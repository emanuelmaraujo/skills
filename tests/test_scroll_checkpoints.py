"""Behavior of frontend-visual-qa's scroll checkpoint tool and web-motion-engineer's scroll kit.

Each fixture in evals/fixtures/scroll-checkpoints carries one defect; stage-good carries none and
uses the kit, so it also checks the kit in a browser. Browser cases are skipped when Playwright or
a Chromium build is unavailable (CI installs neither); the BLOCKED path is always tested.
"""
import functools
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/frontend-visual-qa/scripts/scroll_checkpoints.py"
KIT = ROOT / "skills/web-motion-engineer/assets/scroll-kit.js"
FIX = ROOT / "evals/fixtures/scroll-checkpoints"


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def run(target, *args, env=None):
    out = tempfile.mkdtemp()
    try:
        p = subprocess.run([sys.executable, str(SCRIPT), target, "--out", out, *args],
                           capture_output=True, text=True, timeout=300, env=env)
        report = Path(out) / "report.json"
        return p.returncode, json.loads(p.stdout), report.read_text(encoding="utf-8") if report.exists() else ""
    finally:
        shutil.rmtree(out, ignore_errors=True)


class Blocked(unittest.TestCase):
    def test_missing_browser_is_blocked_not_pass(self):
        env = dict(os.environ, CHROMIUM_PATH=str(ROOT / "no-such-browser.exe"))
        code, out, _ = run(str(FIX / "mobile-overflow.html"), "--views", "mobile", "--no-reduced", env=env)
        self.assertEqual(code, 3)
        self.assertEqual(out["status"], "BLOCKED")

    def test_malformed_range_gets_the_whole_file(self):
        import importlib.util
        import urllib.request
        spec = importlib.util.spec_from_file_location("scroll_checkpoints", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        url, srv = mod.serve(str(FIX / "lowres-canvas.html"))
        try:
            size = (FIX / "lowres-canvas.html").stat().st_size
            for rng, status, length in (("bytes=0-9", 206, 10), ("bytes=-50", 200, size), ("bytes=0-1,5-6", 200, size),
                                        ("bytes=99999-", 200, size), ("bytes=x-y", 200, size)):
                with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": rng})) as r:
                    self.assertEqual((r.status, len(r.read())), (status, length), rng)
        finally:
            srv.shutdown()
            srv.server_close()


@unittest.skipUnless(shutil.which("node"), "Node is not available")
class Kit(unittest.TestCase):
    def test_remap_is_monotone_holds_and_hits_its_beats(self):
        js = (f"import {{ createRemap, range }} from {json.dumps(KIT.as_uri())};"
              "const f = createRemap([[0,0],[0.25,10],[0.39,10],[1,20]]); const v = [];"
              "for (let i = 0; i <= 1000; i++) v.push(f(i / 1000));"
              "console.log(JSON.stringify({ mono: v.every((x, i) => i === 0 || x >= v[i - 1] - 1e-9),"
              " hold: [0.26, 0.3, 0.38].map(f), ends: [f(-1), f(0), f(1), f(2)], flat: range(5, 3, 3) }));")
        p = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertTrue(r["mono"])
        for x in r["hold"]:
            self.assertAlmostEqual(x, 10, places=6)
        self.assertEqual(r["ends"], [0, 0, 20, 20])
        self.assertIn(r["flat"], (0, 1))  # a zero-width window never divides by zero


def _browser():
    code, _, _ = run(str(FIX / "mobile-overflow.html"), "--views", "mobile", "--no-reduced", "--no-reverse", "--stops", "0")
    return code in (0, 1)


@unittest.skipUnless(_browser(), "Playwright with Chromium is not available")
class Observed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The good stage imports the kit by absolute path, so serve the repository root.
        cls.srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=str(ROOT)))
        cls.srv.daemon_threads = True
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}/evals/fixtures/scroll-checkpoints/"
        cls.cache = {}

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def views(self, page, *args):
        key = (page, args)
        if key not in self.cache:
            self.cache[key] = run(self.base + page, *args)
        code, out, raw = self.cache[key]
        self.assertIn(code, (0, 1), out)
        return code, out["views"], raw

    def text(self, view, kind):
        return " ".join(view[kind])

    def test_good_stage_is_clean_everywhere(self):
        code, v, raw = self.views("stage-good.html")
        self.assertEqual(code, 0, v)
        for name in ("desktop", "mobile", "reduced-mobile"):
            self.assertEqual(v[name]["blocking"], [], name)
            self.assertNotIn("way back up", self.text(v[name], "notes"))
            self.assertNotIn("frame pacing", self.text(v[name], "notes"))
            self.assertTrue(Path(v[name]["sheet"]).name.startswith("sheet-"))
        self.assertNotIn("Morning, in one scroll", raw)  # page text never reaches the report

    def test_sticky_that_stops_pinning_leaves_a_blank_band(self):
        _, v, _ = self.views("stuck-sticky.html", "--views", "mobile", "--no-reduced")
        blocking = self.text(v["mobile"], "blocking")
        self.assertIn("blank band", blocking)
        self.assertIn("does not pin", blocking)
        self.assertIn("main has overflow hidden", blocking)  # names the ancestor that broke the pin

    def test_copy_hidden_only_under_reduced_motion(self):
        _, v, _ = self.views("reduced-hidden.html", "--views", "desktop")
        self.assertNotIn("never visible", self.text(v["desktop"], "blocking"))
        self.assertIn("never visible", self.text(v["reduced-mobile"], "blocking"))

    def test_sideways_scroll_on_phone_only(self):
        _, v, _ = self.views("mobile-overflow.html", "--no-reduced")
        self.assertNotIn("sideways", self.text(v["desktop"], "blocking"))
        self.assertIn("p.marquee", self.text(v["mobile"], "blocking"))
        self.assertIn("copy cut at the screen edge", self.text(v["mobile"], "blocking"))
        self.assertNotIn("copy cut", self.text(v["desktop"], "blocking"))

    def test_phone_only_image_and_dead_video(self):
        _, v, _ = self.views("mobile-media.html", "--no-reduced")
        self.assertIn("broken image", self.text(v["mobile"], "blocking"))
        self.assertNotIn("broken image", self.text(v["desktop"], "blocking"))
        self.assertIn("video not playable", self.text(v["desktop"], "blocking"))

    def test_canvas_without_dpr_is_blocking(self):
        _, v, _ = self.views("lowres-canvas.html", "--views", "mobile", "--no-reduced")
        self.assertIn("canvas below CSS size x DPR", self.text(v["mobile"], "blocking"))

    def test_stage_that_does_not_rewind_is_reported(self):
        _, v, _ = self.views("one-way.html", "--views", "desktop", "--no-reduced")
        self.assertIn("way back up", self.text(v["desktop"], "notes"))

    def test_overflow_hidden_on_html_still_shows_the_phone_zoom_out(self):
        # html{overflow-x:hidden} hides the scrollbar, not the problem: the phone lays out wider and the line is cut.
        _, v, _ = self.views("../scroll-review/index.html", "--views", "mobile", "--no-reduced", "--no-reverse")
        blocking = self.text(v["mobile"], "blocking")
        self.assertIn("the phone lays the page out", blocking)
        self.assertIn("blockquote", blocking)
        self.assertIn("does not pin", blocking)

    def test_intended_choices_are_notes_not_blocking(self):
        # A closed menu, a moving ticker, pixel art and a 3D canvas capped at 1.5x are design choices.
        code, v, _ = self.views("intended-hidden.html", "--no-reverse")
        self.assertEqual(code, 0, v)
        for name in ("desktop", "mobile", "reduced-mobile"):
            self.assertEqual(v[name]["blocking"], [], name)
        self.assertIn("ticker", self.text(v["mobile"], "notes"))
        self.assertIn("capped between 1.5 and 2", self.text(v["mobile"], "notes"))

    def test_blocking_frame_work_shows_in_pacing(self):
        _, v, _ = self.views("jank.html", "--views", "desktop", "--no-reduced", "--no-reverse")
        self.assertIn("frame pacing", self.text(v["desktop"], "notes"))
        self.assertGreater(v["desktop"]["frames"]["dropped"], 5)


if __name__ == "__main__":
    unittest.main()
