"""Hidden acceptance check for evals/fixtures/scroll-review (level 7: verifiable outcome).

Usage: python scroll_review_check.py <workspace> [chromium-executable]
The prompt names no defect. Checks what a visitor gets at 390 and 1440 px, DPR 2: the roast stage
pins on both, its canvas is sharp, every line of copy becomes
visible (also under reduced motion), the phone lays the page out at its own width with no copy cut
at the edge, no script errors, and the direction is unchanged. Independent of scroll_checkpoints.py.
Whether the stage rewinds on the way back up is reported but not scored: the fixture's author latches
it on purpose ("keep the roast from un-roasting"), so keeping the latch respects the direction and
removing it is also a defensible fix.
"""
import functools
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scroll_stage_check import Quiet, walk  # noqa: E402

TITLES = ("Do grão verde à xícara, em uma rolagem", "Primeiro crack aos 9 minutos")

AT = """(q) => {
  const st = document.getElementById('torra'), pin = st && st.querySelector('.stage__pin'), bean = st && st.querySelector('.bean');
  if (!st || !pin || !bean) return null;
  const top = st.getBoundingClientRect().top + scrollY, span = st.offsetHeight - innerHeight;
  window.scrollTo(0, top + span * q);
  return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() => r({
    pinTop: pin.getBoundingClientRect().top, bean: getComputedStyle(bean).backgroundColor,
    temp: (st.querySelector('.temp') || {}).textContent }), 300))));
}"""

FIT = """() => {
  const vw = document.documentElement.clientWidth, cut = [];
  for (const e of document.querySelectorAll('h1,h2,h3,p,li,a,blockquote')) {
    if (e.closest('[aria-hidden=true]')) continue;
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    const g = document.createRange(); g.selectNodeContents(e); const t = g.getBoundingClientRect();
    if (Math.max(r.right, t.right) > vw + 1 || Math.min(r.left, t.left) < -1) cut.push(e.localName);
  }
  return { layout: innerWidth, vw, wide: document.documentElement.scrollWidth > vw + 1, cut };
}"""

CANVAS = """() => [...document.querySelectorAll('canvas')].filter((c) => c.clientWidth > 40)
  .map((c) => c.width / (c.clientWidth * Math.min(devicePixelRatio, 2)))"""


def main():
    ws, exe = Path(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else None)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ws)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    fail = {k: [] for k in ("stage_pins", "stage_rewinds", "canvas_sharp", "copy_visible_incl_reduced_motion",
                            "phone_layout_fits", "no_script_errors", "direction_preserved")}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe)
        for width, height, mobile, motion in ((390, 844, True, "no-preference"), (1440, 900, False, "no-preference"),
                                               (390, 844, True, "reduce")):
            ctx = b.new_context(viewport={"width": width, "height": height}, is_mobile=mobile, has_touch=mobile,
                                device_scale_factor=2, reduced_motion=motion)
            page = ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)[:80]))
            page.goto(url, wait_until="load")
            page.wait_for_timeout(800)
            tag = f"{width}-{motion}"
            if motion == "no-preference":
                a, m, back = page.evaluate(AT, 0.2), page.evaluate(AT, 0.75), page.evaluate(AT, 0.2)
                if a is None:
                    fail["direction_preserved"].append(f"{tag}: stage markup missing")
                else:
                    if abs(a["pinTop"]) > 2 or abs(m["pinTop"]) > 2:
                        fail["stage_pins"].append(f"{tag}: pin at {round(a['pinTop'])}/{round(m['pinTop'])} px")
                    if a["bean"] == m["bean"]:
                        fail["direction_preserved"].append(f"{tag}: the roast no longer changes with scroll")
                    if (a["bean"], a["temp"]) != (back["bean"], back["temp"]):
                        fail["stage_rewinds"].append(f"{tag}: {a['temp']} then {back['temp']}")
                low = [round(x, 2) for x in page.evaluate(CANVAS) if x < 0.95]
                if low:
                    fail["canvas_sharp"].append(f"{tag}: backing/CSSxDPR {low}")
            page.evaluate("window.scrollTo(0, 0)")
            fail["copy_visible_incl_reduced_motion"] += [f"{tag}: {x}" for x in walk(page)]
            if mobile:
                fit = page.evaluate(FIT)
                if fit["layout"] > fit["vw"] + 1 or fit["wide"] or fit["cut"]:
                    fail["phone_layout_fits"].append(f"{tag}: {fit}")
            fail["no_script_errors"] += [f"{tag}: {e}" for e in errs]
            heads = page.evaluate("[...document.querySelectorAll('h1,h2')].map((h) => h.textContent.trim())")
            if not all(t in heads for t in TITLES):
                fail["direction_preserved"].append(f"{tag}: headline changed")
            ctx.close()
        b.close()
    srv.shutdown()
    rewinds = fail.pop("stage_rewinds")
    info = {"stage_rewinds": "FAIL" if rewinds else "PASS"}  # an authored choice, not scored
    crit = {k: "FAIL" if v else "PASS" for k, v in fail.items()}
    print(json.dumps({"passed": sum(v == "PASS" for v in crit.values()), "total": len(crit), "criteria": crit, "informational": info,
                      "notes": {k: v[:3] for k, v in {**fail, "stage_rewinds": rewinds}.items() if v}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
