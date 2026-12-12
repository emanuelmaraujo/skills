"""Hidden acceptance check for evals/fixtures/idle-hero (level 7: verifiable outcome).

Usage: python idle_hero_check.py <workspace> [chromium-executable]
The prompt names no technique: the hero keeps the machine busy while nothing moves. Scored in Chromium:
the page makes no animation-frame requests at rest on desktop and phone, the hero still answers the
pointer after resting (so the loop was put to sleep, not removed), the canvas stays sharp at DPR 2,
no script errors, and the direction is unchanged (headline and the three planes still drawn).
"""
import functools
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scroll_stage_check import Quiet  # noqa: E402

COUNT = """() => { window.__raf = 0; const r = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = (cb) => { window.__raf++; return r(cb); }; }"""

PIXELS = """() => { const c = document.querySelector('canvas'); if (!c || !c.width) return null;
  const x = c.getContext('2d'); if (!x) return 'no-2d';
  const d = x.getImageData(0, 0, c.width, c.height).data, step = 4 * 97, out = [];
  for (let i = 0; i < d.length; i += step) out.push(d[i], d[i + 1], d[i + 2]);
  return out; }"""

COLORS = ((216, 200, 179), (185, 101, 60), (58, 47, 40))


def differs(a, b):
    if not a or not b or len(a) != len(b):
        return 1.0
    changed = sum(1 for i in range(0, len(a), 3) if abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2]) > 24)
    return changed / (len(a) / 3)


def has_planes(px):
    if not isinstance(px, list):
        return False
    seen = set()
    for i in range(0, len(px), 3):
        for k, c in enumerate(COLORS):
            if sum(abs(px[i + j] - c[j]) for j in range(3)) < 30:
                seen.add(k)
    return len(seen) == 3


def main():
    ws, exe = Path(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else None)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ws)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    fail = {k: [] for k in ("sleeps_at_rest", "wakes_on_pointer", "canvas_sharp", "no_script_errors", "direction_preserved")}
    rates = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe)
        for tag, vp, mobile in (("desktop", (1440, 900), False), ("phone", (390, 844), True)):
            ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mobile, has_touch=mobile, device_scale_factor=2)
            ctx.add_init_script(f"({COUNT})()")
            page = ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)[:80]))
            page.goto(url, wait_until="load")
            if not mobile:
                page.mouse.move(200, 200)
                page.mouse.move(1300, 700, steps=12)
            page.wait_for_timeout(3000)
            r0 = page.evaluate("window.__raf")
            page.wait_for_timeout(4000)
            rate = (page.evaluate("window.__raf") - r0) / 4
            rates[tag] = rate
            if rate > 1:
                fail["sleeps_at_rest"].append(f"{tag}: {rate:.1f} animation frames/s with nothing moving")
            rest = page.evaluate(PIXELS)
            if not has_planes(rest):
                fail["direction_preserved"].append(f"{tag}: the three planes are no longer drawn")
            if not mobile:
                page.mouse.move(150, 150, steps=12)
                page.wait_for_timeout(2000)
                moved = page.evaluate(PIXELS)
                if differs(rest, moved) < 0.01:
                    fail["wakes_on_pointer"].append(f"{tag}: the scene no longer follows the pointer after resting")
            ratio = page.evaluate("(() => { const c = document.querySelector('canvas'); return c ? c.width / (c.clientWidth * Math.min(devicePixelRatio, 2)) : 0; })()")
            if ratio < 0.95:
                fail["canvas_sharp"].append(f"{tag}: backing/CSSxDPR {ratio:.2f}")
            if page.evaluate("(document.querySelector('h1') || {}).textContent") != "Espaços que respiram":
                fail["direction_preserved"].append(f"{tag}: headline changed")
            fail["no_script_errors"] += [f"{tag}: {e}" for e in errs]
            ctx.close()
        b.close()
    srv.shutdown()
    crit = {k: "FAIL" if v else "PASS" for k, v in fail.items()}
    print(json.dumps({"passed": sum(v == "PASS" for v in crit.values()), "total": len(crit), "criteria": crit,
                      "informational": {"raf_per_second_at_rest": rates},
                      "notes": {k: v[:3] for k, v in fail.items() if v}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
