#!/usr/bin/env python3
"""Record layout shifts over time on a page and attribute them to elements.

Usage:
    python layout_stability.py URL [--width 390] [--watch 8] [--click SELECTOR]
                                   [--throttle] [--frames DIR] [--storage-state FILE]

Prints JSON: shifts by phase (load, watch, after-input), largest session-window
CLS per phase, and the moved elements as selector paths with before/after
rectangles. It never records page text: rendered content is untrusted and may
be personal. Frames, when requested, are screenshots and may contain personal
data; keep them out of git.

Set CHROMIUM_PATH to use a specific Chromium build. Chromium only: the Layout Instability API is not exposed by WebKit or Gecko,
so compare frames on those engines instead. Exit code 3 means BLOCKED (no
browser automation available), never a pass.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

OBSERVER = r"""
(() => {
  const path = (n) => {
    const parts = [];
    for (let el = n, depth = 0; el && el.nodeType === 1 && depth < 4; el = el.parentElement, depth++) {
      let s = el.localName;
      if (el.id && /^[A-Za-z][\w-]{0,40}$/.test(el.id)) s += '#' + el.id;
      const cls = [...el.classList].filter(c => /^[A-Za-z][\w-]{0,30}$/.test(c)).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const interactive = (n) => !!(n && n.nodeType === 1 && n.closest('a,button,input,select,textarea,label,[role=button],[tabindex]'));
  const r = (x) => x && [Math.round(x.x), Math.round(x.y), Math.round(x.width), Math.round(x.height)];
  window.__phase = 'load';
  window.__shifts = [];
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      window.__shifts.push({
        t: Math.round(e.startTime), value: e.value, recentInput: e.hadRecentInput, phase: window.__phase,
        sources: (e.sources || []).map(s => {
          const n = s.node && s.node.nodeType === 3 ? s.node.parentElement : s.node;
          return { el: n ? path(n) : '(removed)', interactive: interactive(n), from: r(s.previousRect), to: r(s.currentRect) };
        }),
      });
    }
  }).observe({ type: 'layout-shift', buffered: true });
})();
"""


def session_cls(shifts: list[dict]) -> float:
    """Largest session window: gaps under 1 s, window at most 5 s, input-driven shifts excluded."""
    best = cur = 0.0
    start = last = None
    for s in sorted((x for x in shifts if not x["recentInput"]), key=lambda x: x["t"]):
        if start is None or s["t"] - last >= 1000 or s["t"] - start >= 5000:
            start, cur = s["t"], 0.0
        cur += s["value"]
        last = s["t"]
        best = max(best, cur)
    return round(best, 4)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url")
    ap.add_argument("--width", type=int, default=390)
    ap.add_argument("--height", type=int, default=0)
    ap.add_argument("--watch", type=float, default=8, help="seconds to keep observing after load")
    ap.add_argument("--click", help="selector to activate after the watch phase")
    ap.add_argument("--throttle", action="store_true", help="slow network and 4x CPU (Chromium CDP)")
    ap.add_argument("--frames", help="directory for one screenshot per second")
    ap.add_argument("--storage-state", help="session saved by the user; never type credentials")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(json.dumps({"status": "BLOCKED", "reason": "playwright is not installed"}))
        return 3
    mobile = a.width < 768
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
            ctx = browser.new_context(
                viewport={"width": a.width, "height": a.height or (844 if mobile else 900)},
                device_scale_factor=2, is_mobile=mobile, has_touch=mobile,
                storage_state=a.storage_state or None,
            )
            page = ctx.new_page()
            page.add_init_script(OBSERVER)
            if a.throttle:
                cdp = ctx.new_cdp_session(page)
                cdp.send("Network.enable")
                cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
                cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150,
                         "downloadThroughput": 1.6e6 / 8, "uploadThroughput": 750e3 / 8})
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            frames = Path(a.frames) if a.frames else None
            if frames:
                frames.mkdir(parents=True, exist_ok=True)
            page.goto(a.url, wait_until="load")
            page.evaluate("window.__phase = 'watch'")
            for i in range(max(1, int(a.watch))):
                if frames:
                    page.screenshot(path=str(frames / f"t{i:02d}.png"))
                page.wait_for_timeout(1000)
            if a.click:
                page.evaluate("window.__phase = 'after-input'")
                page.locator(a.click).first.click()
                page.wait_for_timeout(1500)
            shifts = page.evaluate("window.__shifts")
            browser.close()
    except Exception as exc:  # browser missing, navigation failure
        print(json.dumps({"status": "BLOCKED", "reason": type(exc).__name__ + ": " + str(exc).splitlines()[0][:200]}))
        return 3
    phases = {}
    for ph in ("load", "watch", "after-input"):
        sub = [s for s in shifts if s["phase"] == ph]
        phases[ph] = {"count": len(sub), "session_cls": session_cls(sub),
                      "input_excluded": sum(s["recentInput"] for s in sub),
                      "mistap_risk": sum(any(x["interactive"] for x in s["sources"]) for s in sub if not s["recentInput"])}
    print(json.dumps({"status": "OK", "url": a.url, "width": a.width, "throttled": a.throttle,
                      "phases": phases, "shifts": shifts}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
