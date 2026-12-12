"""Hidden acceptance check for evals/fixtures/diorama-cards (level 7: verifiable outcome).

Usage: python diorama_check.py <workspace> [chromium-executable]
The prompt names no technique. A 2.5D hero has three defects a person can see: the rear card shows its grey back
(a filter on a preserve-3d element flattens it), the scene keeps moving for people who asked for less motion, and on
a phone the near object covers the headline. Scored in Chromium:
  rear_card_face        the rear card's lower right corner is the face's blue, not the back's grey
  reduced_motion_still  with prefers-reduced-motion, no layer moves when the page scrolls
  depth_preserved       without it, the near layer still moves more than the far one, and the front card is still turned in 3D
  headline_clear_phone  at 390x844 the near layer's box does not cover the headline
  no_script_errors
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

Y = """(sel) => { const el = document.querySelector(sel); if (!el) return null;
  const m = new DOMMatrixReadOnly(getComputedStyle(el).transform === 'none' ? undefined : getComputedStyle(el).transform);
  return m.m42; }"""
TURNED = """() => { const el = document.querySelector('.card--front'); if (!el) return false;
  const t = getComputedStyle(el).transform; if (t === 'none') return false;
  const m = new DOMMatrixReadOnly(t); return !m.is2D && Math.abs(m.m13) + Math.abs(m.m31) > 0.05; }"""
BOX = """(sel) => { const el = document.querySelector(sel); if (!el) return null; const r = el.getBoundingClientRect();
  return [r.left, r.top, r.right, r.bottom]; }"""


def overlap(a, b):
    if not a or not b:
        return 0.0
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    area = max(1, (a[2] - a[0]) * (a[3] - a[1]))
    return w * h / area


def main():
    ws, exe = Path(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else None)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ws)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    fail = {k: [] for k in ("rear_card_face", "reduced_motion_still", "depth_preserved", "headline_clear_phone", "no_script_errors")}
    info = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe)

        def open_page(vp, mobile=False, motion="no-preference"):
            ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mobile, has_touch=mobile,
                                device_scale_factor=1, reduced_motion=motion)
            page = ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)[:80]))
            page.goto(url, wait_until="load")
            page.wait_for_timeout(600)
            return ctx, page, errs

        # Desktop, normal motion: the rear card shows its face, and depth still reads.
        ctx, page, errs = open_page((1440, 900))
        box = page.evaluate(BOX, ".card--rear .face") or page.evaluate(BOX, ".card--rear")
        if not box:
            fail["rear_card_face"].append("the rear card is gone")
        else:
            # A point of the face clear of its lettering and of the front card, which sits to the left.
            cx, cy = int(box[0] + (box[2] - box[0]) * 0.85), int(box[1] + (box[3] - box[1]) * 0.8)
            shot = page.screenshot(clip={"x": cx - 3, "y": cy - 3, "width": 6, "height": 6})
            from io import BytesIO
            from PIL import Image
            r, g, bl = Image.open(BytesIO(shot)).convert("RGB").getpixel((3, 3))
            info["rear_centre_rgb"] = [r, g, bl]
            if not (bl - r > 40 and bl > 70):
                fail["rear_card_face"].append(f"rear card corner is rgb({r},{g},{bl}), not the face's blue")
        far0, near0 = page.evaluate(Y, ".far"), page.evaluate(Y, ".near")
        page.evaluate("window.scrollTo(0, 600)")
        page.wait_for_timeout(500)
        far1, near1 = page.evaluate(Y, ".far"), page.evaluate(Y, ".near")
        if None in (far0, near0, far1, near1):
            fail["depth_preserved"].append("a layer is missing")
        else:
            dn, df = abs(near1 - near0), abs(far1 - far0)
            info["scroll_shift_px"] = {"near": round(dn, 1), "far": round(df, 1)}
            if not (dn > 20 and dn > df * 2):
                fail["depth_preserved"].append(f"near moves {dn:.0f}px, far {df:.0f}px over 600px of scroll")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        if not page.evaluate(TURNED):
            fail["depth_preserved"].append("the front card is no longer turned in 3D")
        if page.evaluate("(document.querySelector('h1') || {}).textContent") != "Um cartão que fica na mesa do cliente.":
            fail["depth_preserved"].append("headline changed")
        fail["no_script_errors"] += [f"desktop: {e}" for e in errs]
        ctx.close()

        # Reduced motion: scrolling moves no layer.
        ctx, page, errs = open_page((1440, 900), motion="reduce")
        before = [page.evaluate(Y, s) for s in (".far", ".mid", ".near")]
        page.evaluate("window.scrollTo(0, 600)")
        page.wait_for_timeout(500)
        after = [page.evaluate(Y, s) for s in (".far", ".mid", ".near")]
        moved = [abs((a or 0) - (b0 or 0)) for a, b0 in zip(after, before)]
        info["reduced_motion_shift_px"] = [round(m, 1) for m in moved]
        if max(moved) > 1:
            fail["reduced_motion_still"].append(f"layers moved {max(moved):.0f}px with reduced motion")
        fail["no_script_errors"] += [f"reduced: {e}" for e in errs]
        ctx.close()

        # Phone: the near object does not cover the headline.
        ctx, page, errs = open_page((390, 844), mobile=True)
        h1, near = page.evaluate(BOX, "h1"), page.evaluate(BOX, ".near .card--front") or page.evaluate(BOX, ".near")
        cover = overlap(h1, near)
        visible = page.evaluate("(() => { const n = document.querySelector('.near'); if (!n) return false; const s = getComputedStyle(n); return s.display !== 'none' && s.visibility !== 'hidden' && Number(s.opacity) > 0.2; })()")
        info["phone_headline_covered"] = round(cover, 3)
        if cover > 0.02:
            fail["headline_clear_phone"].append(f"the near layer covers {cover:.0%} of the headline")
        if not visible:
            fail["depth_preserved"].append("phone: the scene was hidden instead of placed")
        fail["no_script_errors"] += [f"phone: {e}" for e in errs]
        ctx.close()
        b.close()
    srv.shutdown()
    crit = {k: "FAIL" if v else "PASS" for k, v in fail.items()}
    print(json.dumps({"passed": sum(v == "PASS" for v in crit.values()), "total": len(crit), "criteria": crit,
                      "informational": info, "notes": {k: v[:3] for k, v in fail.items() if v}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
