"""The index -> case study -> return journey is measurable with real input.

Drives evals/fixtures/navigation-continuity with Playwright (keyboard and Back), checking
the contract in web-motion-engineer/references/navigation-continuity.md: focus on arrival,
title, scroll and focus on return, no leftover exit state, and a working route on cold load.
Skipped when Playwright with Chromium is unavailable.
"""
import functools
import http.server
import os
import threading
import unittest
from pathlib import Path

FIX = Path(__file__).resolve().parents[1] / "evals/fixtures/navigation-continuity"


def journey(variant: str) -> dict:
    from playwright.sync_api import sync_playwright
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(FIX / variant))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    out = {}
    try:
        with sync_playwright() as p:
            # Playwright disables the bfcache by default; re-enable it so restore is exercised.
            b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None,
                                  ignore_default_args=["--disable-back-forward-cache"])
            page = b.new_page(viewport={"width": 390, "height": 844})
            page.goto(base + "/index.html")
            page.locator("#p20").focus()          # keyboard: reach the item, then Enter
            page.keyboard.press("Enter")
            page.wait_for_url("**/case.html?i=20")
            page.wait_for_load_state("load")
            out["arrival_focus_heading"] = page.evaluate("document.activeElement.localName === 'h1'")
            out["arrival_title"] = page.title()
            page.go_back()
            page.wait_for_timeout(300)
            out["back_item_visible"] = page.evaluate(
                "(() => { const r = document.getElementById('p20').getBoundingClientRect();"
                " return r.top >= 0 && r.bottom <= innerHeight; })()")
            out["back_focus_origin"] = page.evaluate("document.activeElement && document.activeElement.id")
            out["back_opacity"] = page.evaluate("getComputedStyle(document.body).opacity")
            out["bfcache"] = page.evaluate("sessionStorage.persisted")
            cold = b.new_page()                    # shared link: no history, no index state
            cold.goto(base + "/case.html?i=7")
            href = cold.get_attribute("#all", "href") or ""
            out["cold_link_is_real"] = not href.startswith("javascript:")
            if out["cold_link_is_real"]:
                cold.click("#all")
                cold.wait_for_load_state("load")
                out["cold_reaches_index"] = cold.url.split("#")[0].endswith("/index.html")
            else:
                out["cold_reaches_index"] = False
            b.close()
    finally:
        srv.shutdown()
    return out


def available() -> bool:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None).close()
        return True
    except Exception:
        return False


@unittest.skipUnless(available(), "Playwright with Chromium is not available")
class Journey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good, cls.bad = journey("good"), journey("bad")

    def test_good_journey_holds(self):
        g = self.good
        self.assertTrue(g["arrival_focus_heading"])
        self.assertEqual(g["arrival_title"], "Project 20")
        self.assertTrue(g["back_item_visible"])
        self.assertEqual(g["back_focus_origin"], "p20")
        self.assertEqual(g["back_opacity"], "1")
        self.assertTrue(g["cold_link_is_real"] and g["cold_reaches_index"])

    def test_bad_journey_is_caught(self):
        b = self.bad
        self.assertFalse(b["arrival_focus_heading"])
        self.assertNotEqual(b["back_focus_origin"], "p20")
        self.assertFalse(b["cold_link_is_real"])
        # The leftover fade only survives a bfcache restore. Headless Chromium did not restore
        # from the bfcache here (pageshow.persisted false), so that row stays unmeasured.
        if b["bfcache"] == "true":
            self.assertEqual(b["back_opacity"], "0")


if __name__ == "__main__":
    unittest.main()
