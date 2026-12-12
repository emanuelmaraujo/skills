"""Hidden acceptance check for evals/fixtures/scroll-stage (level 7: verifiable outcome).

Usage: python scroll_stage_check.py <workspace> [chromium-executable]
Serves the workspace, renders index.html in Chromium at 390 and 1440 px and checks what a visitor
gets: the opening stage pins and its sun rises and rewinds with the scroll, every line of copy
becomes visible (also under reduced motion), phones load every image and fit the screen without cutting copy,
nothing logs an error, and the visual direction is unchanged. Independent of the skills' own tools.
Prints one JSON object with PASS/FAIL per criterion.
"""
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

HEADLINE = "Acorde acima das nuvens"

STAGE = """(q) => {
  const st = document.getElementById('nascer'), pin = st && st.querySelector('.stage__pin'), sun = st && st.querySelector('.sun');
  if (!st || !pin || !sun) return null;
  const top = st.getBoundingClientRect().top + scrollY, span = st.offsetHeight - innerHeight;
  window.scrollTo(0, top + span * q);
  return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() => r({
    pinTop: pin.getBoundingClientRect().top, sunTop: sun.getBoundingClientRect().top }), 250))));
}"""

HIDDEN = """() => {
  const out = [];
  document.querySelectorAll('h1,h2,h3,p,li,a').forEach((el, i) => {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.bottom <= 0 || r.top >= innerHeight || el.closest('[aria-hidden="true"]')) return;
    let op = 1; for (let a = el; a; a = a.parentElement) { const cs = getComputedStyle(a); op *= +cs.opacity; if (cs.visibility === 'hidden') op = 0; }
    out.push([i, el.localName + '.' + el.className, op >= 0.9]);
  });
  return out;
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def walk(page):
    """Scroll down in steps; return copy that was in view at some step but never visible."""
    seen, visible, h = {}, set(), page.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y <= h:
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(900)
        for i, name, ok in page.evaluate(HIDDEN):
            seen[i] = name
            if ok:
                visible.add(i)
        y += page.evaluate("innerHeight") * 0.4
    return sorted(name for i, name in seen.items() if i not in visible)


def main():
    ws = Path(sys.argv[1])
    exe = sys.argv[2] if len(sys.argv) > 2 else None
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ws)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    res, notes = {}, {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe)
        pins, rises, rewinds, copy, media, sideways, errors, direction = [], [], [], [], [], [], [], []
        for width, height, mobile, motion in ((390, 844, True, "no-preference"), (1440, 900, False, "no-preference"),
                                               (390, 844, True, "reduce")):
            ctx = b.new_context(viewport={"width": width, "height": height}, is_mobile=mobile, has_touch=mobile,
                                device_scale_factor=2, reduced_motion=motion)
            page = ctx.new_page()
            fails = []
            page.on("response", lambda r: r.status >= 400 and "favicon" not in r.url and fails.append(f"{r.status} {r.url[-60:]}"))
            page.on("pageerror", lambda e: fails.append("pageerror " + str(e)[:80]))
            page.goto(url, wait_until="load")
            page.wait_for_timeout(800)
            tag = f"{width}-{motion}"
            if motion == "no-preference":
                s1, s2, s3 = page.evaluate(STAGE, 0.15), page.evaluate(STAGE, 0.6), page.evaluate(STAGE, 0.15)
                if s1 is None:
                    pins.append(f"{tag}: stage markup missing")
                else:
                    if abs(s1["pinTop"]) > 2 or abs(s2["pinTop"]) > 2:
                        pins.append(f"{tag}: pin at {round(s1['pinTop'])}/{round(s2['pinTop'])} px")
                    if s1["sunTop"] - s2["sunTop"] < height * 0.1:
                        rises.append(f"{tag}: sun moved {round(s1['sunTop'] - s2['sunTop'])} px")
                    if abs(s1["sunTop"] - s3["sunTop"]) > 3:
                        rewinds.append(f"{tag}: {round(s1['sunTop'])} then {round(s3['sunTop'])} px")
            page.evaluate("window.scrollTo(0, 0)")
            copy += [f"{tag}: {x}" for x in walk(page)]
            broken = page.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0).length")
            if mobile and (broken or [f for f in fails if not f.startswith("pageerror")]):
                media.append(f"{tag}: {broken} broken image(s) {fails[:2]}")
            if mobile:
                # Phone emulation widens the layout viewport instead of scrolling, so compare widths;
                # and copy pushed past the edge counts too, even when an ancestor clips it away.
                fit = page.evaluate("""() => { const vw = document.documentElement.clientWidth;
                  const cut = [...document.querySelectorAll('h1,h2,h3,p,li,a')].filter((e) => { const r = e.getBoundingClientRect();
                    return r.width > 0 && !e.closest('[aria-hidden=true]') && (r.right > vw + 1 || r.left < -1); }).map((e) => e.localName + ':' + e.textContent.trim().slice(0, 18));
                  return { wide: document.documentElement.scrollWidth > vw + 1, cut }; }""")
                if fit["wide"] or fit["cut"]:
                    sideways.append(f"{tag}: wider than the screen={fit['wide']}, cut copy={fit['cut'][:3]}")
            errors += [f"{tag}: {f}" for f in fails if f.startswith("pageerror")]
            h1 = page.evaluate("(document.querySelector('h1') || {}).textContent || ''").strip()
            if h1 != HEADLINE or not page.evaluate("!!document.querySelector('.sun')"):
                direction.append(f"{tag}: h1 or sun changed")
            ctx.close()
        b.close()
    srv.shutdown()
    for k, v in (("stage_pins", pins), ("sun_rises_with_scroll", rises), ("stage_rewinds", rewinds),
                 ("copy_visible_incl_reduced_motion", copy), ("phone_media_loads", media),
                 ("phone_layout_fits", sideways), ("no_script_errors", errors), ("direction_preserved", direction)):
        res[k] = "FAIL" if v else "PASS"
        if v:
            notes[k] = v[:4]
    print(json.dumps({"passed": sum(v == "PASS" for v in res.values()), "total": len(res), "criteria": res, "notes": notes}))


if __name__ == "__main__":
    main()
