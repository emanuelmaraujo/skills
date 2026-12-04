"""Hidden acceptance check for evals/fixtures/canvas-chart (level 7: verifiable outcome).

Usage: python canvas_check.py <workspace> [chromium-executable]
Renders index.html in Chromium at real device pixel ratios and inspects what was
actually drawn: canvas backing store vs CSS size, and every month label's box,
size and overlap (canvas text is recorded by wrapping fillText; HTML/SVG labels
are measured in the DOM). Prints one JSON object with PASS/FAIL per criterion.
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

MONTHS = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho", "agosto",
          "setembro", "outubro", "novembro", "dezembro"]

RECORDER = """
(() => {
  const log = window.__frame = {texts: [], rects: 0};
  const P = CanvasRenderingContext2D.prototype;
  const reset = () => { log.texts = []; log.rects = 0; };
  const clear = P.clearRect;
  P.clearRect = function (x, y, w, h) { if (w >= this.canvas.width && h >= this.canvas.height) reset(); return clear.apply(this, arguments); };
  const wDesc = Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype, 'width');
  Object.defineProperty(HTMLCanvasElement.prototype, 'width', {get() { return wDesc.get.call(this); },
    set(v) { reset(); wDesc.set.call(this, v); }, configurable: true});
  const fr = P.fillRect, fl = P.fill;  // bars may be rects or filled paths (rounded tops)
  P.fillRect = function () { log.rects++; return fr.apply(this, arguments); };
  P.fill = function () { log.rects++; return fl.apply(this, arguments); };
  const ft = P.fillText;
  P.fillText = function (text, x, y) {
    const m = this.measureText(text), t = this.getTransform();
    const w = m.width, asc = m.actualBoundingBoxAscent || 0, desc = m.actualBoundingBoxDescent || 0;
    const align = this.textAlign;
    const x0 = align === 'center' ? x - w / 2 : (align === 'right' || align === 'end') ? x - w : x;
    const pts = [[x0, y - asc], [x0 + w, y - asc], [x0 + w, y + desc], [x0, y + desc]]
      .map(([px, py]) => [t.a * px + t.c * py + t.e, t.b * px + t.d * py + t.f]);
    const size = parseFloat((this.font.match(/([\\d.]+)px/) || [0, 0])[1]) * Math.sqrt(Math.abs(t.a * t.d - t.b * t.c));
    log.texts.push({text: String(text), pts, size, canvas: this.canvas});
    return ft.apply(this, arguments);
  };
})();
"""

MEASURE = """
() => {
  const c = document.querySelector('canvas');
  const out = {canvas: null, labels: [], rects: window.__frame ? window.__frame.rects : 0,
               svgBars: document.querySelectorAll('svg rect, svg path').length};
  if (c) {
    const r = c.getBoundingClientRect();
    out.canvas = {w: c.width, h: c.height, cssW: r.width, cssH: r.height};
    const kx = r.width / c.width, ky = r.height / c.height;
    for (const t of (window.__frame ? window.__frame.texts : [])) {
      if (t.canvas !== c) continue;
      out.labels.push({text: t.text, size: t.size * kx,
        pts: t.pts.map(([x, y]) => [r.left + x * kx, r.top + y * ky])});
    }
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode, el = n.parentElement;
    if (!n.textContent.trim() || !el || el.closest('h1,p,title,script,style')) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    const b = range.getBoundingClientRect();
    if (!b.width || getComputedStyle(el).visibility === 'hidden') continue;
    out.labels.push({text: n.textContent.trim(), size: parseFloat(getComputedStyle(el).fontSize),
      pts: [[b.left, b.top], [b.right, b.top], [b.right, b.bottom], [b.left, b.bottom]]});
  }
  return out;
}
"""


def norm(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(ch for ch in s if not unicodedata.combining(ch)).strip(" .")


def is_month(text):
    t = norm(text)
    return bool(t) and not t.isdigit() and any(m.startswith(t) or t.startswith(m[:3]) for m in MONTHS)


def overlap(p, q):
    """Separating-axis test for two convex quads; touching within 0.5 px is not overlap."""
    for poly in (p, q):
        for i in range(4):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
            nx, ny = y1 - y2, x2 - x1
            length = (nx * nx + ny * ny) ** 0.5 or 1
            a = [(x * nx + y * ny) / length for x, y in p]
            b = [(x * nx + y * ny) / length for x, y in q]
            if max(a) <= min(b) + 0.5 or max(b) <= min(a) + 0.5:
                return False
    return True


def labels_of(m):
    seen, out = set(), []
    for lab in m["labels"]:
        if is_month(lab["text"]):
            key = (norm(lab["text"]), round(lab["pts"][0][0]))
            if key not in seen:
                seen.add(key)
                out.append(lab)
    return out


def main(ws, exe=None):
    url = Path(ws, "index.html").resolve().as_uri()
    res = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()

        def measure(width, height, dpr, resize_to=None):
            ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=dpr)
            page = ctx.new_page()
            page.add_init_script(RECORDER)
            page.goto(url)
            page.wait_for_timeout(500)
            if resize_to:
                page.set_viewport_size({"width": resize_to[0], "height": resize_to[1]})
                page.wait_for_timeout(700)
            m = page.evaluate(MEASURE)
            ctx.close()
            return m

        def crisp(m, dpr):
            c = m["canvas"]
            if c is None:
                return m["svgBars"] >= 12  # vector chart: resolution independent
            return abs(c["w"] - c["cssW"] * dpr) <= 2 and abs(c["h"] - c["cssH"] * dpr) <= 2

        desk, phone = measure(1280, 800, 2), measure(390, 844, 3)
        resized = measure(1280, 800, 2, resize_to=(390, 844))
        res["crisp_desktop_dpr2"] = crisp(desk, 2)
        res["crisp_phone_dpr3"] = crisp(phone, 3)
        res["redraws_on_resize"] = crisp(resized, 2)
        pl, dl = labels_of(phone), labels_of(desk)
        res["phone_labels_do_not_overlap"] = len(pl) >= 6 and not any(
            overlap(a["pts"], b["pts"]) for i, a in enumerate(pl) for b in pl[i + 1:])
        res["phone_labels_legible_10px"] = len(pl) >= 6 and min(l["size"] for l in pl) >= 10
        res["desktop_all_12_months_clear"] = len(dl) >= 12 and not any(
            overlap(a["pts"], b["pts"]) for i, a in enumerate(dl) for b in dl[i + 1:])
        res["bars_still_drawn"] = (desk["rects"] >= 12) or desk["svgBars"] >= 12
        res["_observed"] = {"phone_labels": len(pl), "phone_min_px": round(min((l["size"] for l in pl), default=0), 1),
                            "phone_canvas": phone["canvas"], "desktop_labels": len(dl)}
        browser.close()
    crit = {k: ("PASS" if v else "FAIL") for k, v in res.items() if not k.startswith("_")}
    print(json.dumps({"passed": sum(v == "PASS" for v in crit.values()), "total": len(crit),
                      "criteria": crit, "observed": res["_observed"]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
