#!/usr/bin/env python3
"""See every slide of a .pptx when no office suite is installed, and catch what a parser cannot.

  python pptx_preview.py deck.pptx --out DIR [--width 1600]

Reads the real file (positions, runs, fills, pictures, native charts), draws it in a browser and writes one PNG per slide, a contact
sheet and a JSON report: text that does not fit its box, text boxes that collide, lines struck through words, objects off the slide, small type, empty
placeholders, stretched pictures. It is an approximation: line breaks move a little between PowerPoint and a browser, and effects,
SmartArt, gradients and animations are not drawn. If PowerPoint, Keynote or LibreOffice is available, render with it instead.
Needs python-pptx, Pillow and Python Playwright with any Chromium, Chrome or Edge.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import os
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn
from pptx.util import Pt

EMU = 12700  # per point


def launch(pw):
    tries = [{}, {"channel": "chrome"}, {"channel": "msedge"}]
    if os.environ.get("FILM_BROWSER"):
        tries.insert(0, {"executable_path": os.environ["FILM_BROWSER"]})
    last = ""
    for how in tries:
        try:
            return pw.chromium.launch(**how)
        except Exception as error:  # noqa: BLE001 - each candidate may be missing
            last = str(error).splitlines()[0]
    sys.exit(f"no usable browser ({last})")


class Theme:
    def __init__(self, prs):
        self.colors, self.fonts = {}, {"+mj-lt": "Calibri", "+mn-lt": "Calibri"}
        for rel in prs.slide_masters[0].part.rels.values():
            if rel.reltype.endswith("/theme"):
                root = etree.fromstring(rel.target_part.blob)
                scheme = root.find(".//" + qn("a:clrScheme"))
                for c in scheme if scheme is not None else []:
                    self.colors[c.tag.split("}")[1]] = "#" + ((c[0].get("val") if c[0].tag == qn("a:srgbClr") else c[0].get("lastClr")) or "000000")
                for k, tag in (("+mj-lt", "a:majorFont"), ("+mn-lt", "a:minorFont")):
                    f = root.find(".//" + qn(tag) + "/" + qn("a:latin"))
                    if f is not None and f.get("typeface"):
                        self.fonts[k] = f.get("typeface")
        for a, b in (("tx1", "dk1"), ("bg1", "lt1"), ("tx2", "dk2"), ("bg2", "lt2")):
            self.colors.setdefault(a, self.colors.get(b, "#000000"))

    def of(self, parent):
        """Colour of an element that holds a:solidFill."""
        fill = parent.find(qn("a:solidFill")) if parent is not None else None
        if fill is None or not len(fill):
            return None
        c = fill[0]
        base = "#" + c.get("val", "000000") if c.tag == qn("a:srgbClr") else self.colors.get(c.get("val"), "#000000")
        rgb = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
        mod, off, alpha = (c.find(qn(t)) for t in ("a:lumMod", "a:lumOff", "a:alpha"))
        if mod is not None:
            rgb = [v * int(mod.get("val")) / 1e5 for v in rgb]
        if off is not None:
            rgb = [v + 255 * int(off.get("val")) / 1e5 for v in rgb]
        return f"rgba({','.join(str(min(255, round(v))) for v in rgb)},{int(alpha.get('val')) / 1e5 if alpha is not None else 1})"


def text_html(shape, theme, notes):
    base = 18
    if shape.is_placeholder:
        base = 40 if "TITLE" in str(shape.placeholder_format.type) else 24
    out = []
    for p in shape.text_frame.paragraphs:
        spans = []
        for r in p.runs:
            rp = r._r.find(qn("a:rPr"))
            size = r.font.size.pt if r.font.size else (p.font.size.pt if p.font.size else base)
            latin = rp.find(qn("a:latin")) if rp is not None else None
            face = theme.fonts.get(latin.get("typeface"), latin.get("typeface")) if latin is not None else theme.fonts["+mj-lt" if base == 40 else "+mn-lt"]
            notes["sizes"].append((size, r.text.strip()))
            sp = int(rp.get("spc", 0)) / 100 if rp is not None else 0
            style = f"font:{'italic ' if r.font.italic else ''}{700 if r.font.bold else 400} {size}px '{face}',sans-serif;line-height:inherit;letter-spacing:{sp}px;color:{theme.of(rp) or theme.colors.get('tx1', '#000')}"
            spans.append(f'<span style="{style}">{html.escape(r.text)}</span>')
        for br in p._p.findall(qn("a:br")):  # keep line breaks where the file has them
            spans.insert(sum(1 for e in br.itersiblings(qn("a:r"), preceding=True)) + spans.count("<br>"), "<br>")
        ls = p.line_spacing
        line = f"{ls.pt}px" if hasattr(ls, "pt") else str(1.2 * (ls or 1))
        align = {2: "center", 3: "right", 4: "justify"}.get(int(p.alignment) if p.alignment else 1, "left")
        size = max([r.font.size.pt for r in p.runs if r.font.size] or [base])
        before, after = (x.pt if x else 0 for x in (p.space_before, p.space_after))
        out.append(f"<p style='margin:{before}px 0 {after}px;text-align:{align};font-size:{size}px;line-height:{line}'>{''.join(spans) or '&nbsp;'}</p>")
    return "".join(out)


def chart_svg(chart, w, h, theme):
    """Bars and lines from the chart's own data, enough to judge size, order and emphasis."""
    plot = chart.plots[0]
    kind, cats, series = type(plot).__name__, [str(c) for c in plot.categories], list(plot.series)
    grouping = plot._element.find(qn("c:grouping"))
    stacked = grouping is not None and "tacked" in grouping.get("val", "")
    direction = plot._element.find(qn("c:barDir"))
    flat = direction is not None and direction.get("val") == "bar"
    vals = [[v or 0 for v in s.values] for s in series]
    top = max(max(0, *(sum(c) if stacked else max(c) for c in zip(*vals))), 1e-9) * 1.08
    low = min(0, min(min(v) for v in vals)) * 1.08
    try:
        ax = chart.value_axis
        top, low = (ax.maximum_scale if ax.maximum_scale is not None else top), (ax.minimum_scale if ax.minimum_scale is not None else low)
    except ValueError:
        pass
    pal = [theme.colors.get(f"accent{i}", "#888888") for i in range(1, 7)]
    left, bottom = (min(w * .32, 10 + 7 * max(map(len, cats))) if flat else 8), (8 if flat else 26)
    W, H, out, labels = w - left - 8, h - bottom - 18, [], plot.has_data_labels
    scale = lambda v: (v - low) / (top - low)
    show = lambda v: f"{v:g}".replace(".", ",")
    if kind == "BarPlot":
        slot = (H if flat else W) / len(cats)
        thick = slot / (1 + (plot.gap_width if plot.gap_width is not None else 150) / 100) / (1 if stacked else len(series))
        for i, cat in enumerate(cats):
            acc = 0
            for k, s in enumerate(series):
                col = theme.of(s._element.find(qn("c:spPr"))) or pal[k % 6]
                for d in s._element.findall(qn("c:dPt")):
                    if int(d.find(qn("c:idx")).get("val")) == i:
                        col = theme.of(d.find(qn("c:spPr"))) or col
                v = vals[k][i]
                a, b = sorted((scale(acc), scale(acc + v)))
                off = i * slot + (slot - thick * (1 if stacked else len(series))) / 2 + (0 if stacked else k * thick)
                if flat:
                    out.append(f"<rect x='{left + a * W}' y='{18 + off}' width='{(b - a) * W}' height='{thick}' fill='{col}'/>")
                    out.append(f"<text x='{left + b * W + 5}' y='{23 + off + thick / 2}' font-size='14'>{show(v)}</text>" if labels else "")
                else:
                    out.append(f"<rect x='{left + off}' y='{18 + (1 - b) * H}' width='{thick}' height='{(b - a) * H}' fill='{col}'/>")
                    out.append(f"<text x='{left + off + thick / 2}' y='{18 + ((1 - a) * H + 15 if v < 0 else (1 - b) * H - 5)}' font-size='15' text-anchor='middle'>{show(v)}</text>" if labels else "")
                acc += v if stacked else 0
            if flat:
                out.append(f"<text x='{left - 8}' y='{23 + i * slot + slot / 2}' font-size='13' text-anchor='end'>{html.escape(cat)}</text>")
    else:
        for k, s in enumerate(series):
            sp = s._element.find(qn("c:spPr"))
            ln = sp.find(qn("a:ln")) if sp is not None else None
            pts = " ".join(f"{left + W * i / max(1, len(cats) - 1):.1f},{18 + (1 - scale(v)) * H:.1f}" for i, v in enumerate(vals[k]))
            out.append(f"<polyline fill='none' stroke='{theme.of(ln) or pal[k % 6]}' stroke-width='{int(ln.get('w', 28575)) / EMU if ln is not None else 2.25}' stroke-linejoin='round' points='{pts}'/>")
    if not flat:
        every = max(1, math.ceil(len(cats) * 34 / W))
        for i, c in enumerate(cats):
            if i % every == 0:
                out.append(f"<text x='{left + (W * (i + .5) / len(cats) if kind == 'BarPlot' else W * i / max(1, len(cats) - 1))}' y='{h - 6}' font-size='14' text-anchor='middle'>{html.escape(c)}</text>")
    return f"<svg width='{w}' height='{h}' style=\"position:absolute;inset:0;font-family:'{theme.fonts['+mn-lt']}',sans-serif\" fill='{theme.colors.get('tx1', '#333')}'>{''.join(out)}</svg>"


def draw(shape, theme, notes, dx=0.0, dy=0.0, sx=1.0, sy=1.0):
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        x = shape._element.grpSpPr.find(qn("a:xfrm"))
        o, e, co, ce = (x.find(qn(t)) for t in ("a:off", "a:ext", "a:chOff", "a:chExt"))
        kx, ky = int(e.get("cx")) / max(1, int(ce.get("cx"))), int(e.get("cy")) / max(1, int(ce.get("cy")))
        ox, oy = dx + sx * (int(o.get("x")) - int(co.get("x")) * kx), dy + sy * (int(o.get("y")) - int(co.get("y")) * ky)
        return "".join(draw(s, theme, notes, ox, oy, sx * kx, sy * ky) for s in shape.shapes)
    pos = [getattr(shape, p) for p in ("left", "top", "width", "height")]
    if any(v is None for v in pos):
        notes["problems"].append(f"{shape.name}: no position")
        return ""
    x, y, w, h = (dx + pos[0] * sx) / EMU, (dy + pos[1] * sy) / EMU, pos[2] * sx / EMU, pos[3] * sy / EMU
    rot = getattr(shape, "rotation", 0) or 0
    css = f"position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;{f'transform:rotate({rot}deg);' if rot else ''}"
    sp = shape._element.find(qn("p:spPr"))
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        im, (cl, ct, cr, cb) = shape.image, (shape.crop_left, shape.crop_top, shape.crop_right, shape.crop_bottom)
        iw, ih = w / max(.01, 1 - cl - cr), h / max(.01, 1 - ct - cb)
        if not shape._element.find(".//" + qn("p:cNvPr")).get("descr"):
            notes["problems"].append(f"{shape.name}: picture without alternative text")
        stretch = abs((im.size[0] / im.size[1]) / (iw / ih) - 1)
        if stretch > .02:
            notes["problems"].append(f"{shape.name}: picture stretched {stretch * 100:.0f}%")
        data = base64.b64encode(im.blob).decode()
        return f"<div style='{css}overflow:hidden'><img src='data:{im.content_type};base64,{data}' style='position:absolute;left:{-cl * iw}px;top:{-ct * ih}px;width:{iw}px;height:{ih}px'></div>"
    if getattr(shape, "has_chart", False):
        return f"<div style='{css}'>{chart_svg(shape.chart, w, h, theme)}</div>"
    name_attr = html.escape(shape.name, quote=True)
    if getattr(shape, "has_table", False):
        rows = ""
        for r in shape.table.rows:
            rows += "<tr>"
            for c in r.cells:
                runs = c.text_frame.paragraphs[0].runs
                size = runs[0].font.size.pt if runs and runs[0].font.size else 18
                notes["sizes"].append((size, c.text))
                rows += f"<td style='border-bottom:1px solid #9998;padding:4px 7px;font-size:{size}px;background:{theme.of(c._tc.tcPr) or 'none'}'>{html.escape(c.text)}</td>"
            rows += "</tr>"
        return f"<table class='t' data-name='{name_attr}' style='{css}border-collapse:collapse'>{rows}</table>"
    ln = sp.find(qn("a:ln")) if sp is not None else None
    fill, line, lw = theme.of(sp), theme.of(ln), int(ln.get("w", 9525)) / EMU if ln is not None else 0
    geom = sp.find(qn("a:prstGeom")) if sp is not None else None
    kind = geom.get("prst") if geom is not None else "custom" if sp is not None and sp.find(qn("a:custGeom")) is not None else "rect"
    pen, art = f"fill='{fill or 'none'}' stroke='{line or 'none'}' stroke-width='{lw}'", ""
    if kind in ("line", "straightConnector1"):
        f = sp.find(qn("a:xfrm"))
        up = (f.get("flipV") == "1") != (f.get("flipH") == "1")
        art = f"<line class='rule' data-name='{name_attr}' x1='0' y1='{h if up else 0}' x2='{w}' y2='{0 if up else h}' {pen}/>"
    elif kind == "ellipse":
        art = f"<ellipse cx='{w / 2}' cy='{h / 2}' rx='{w / 2}' ry='{h / 2}' {pen}/>"
    elif kind == "custom":
        for path in sp.iter(qn("a:path")):
            kx, ky, d = w / max(1, int(path.get("w"))), h / max(1, int(path.get("h"))), ""
            for cmd in path:
                d += {"moveTo": "M", "cubicBezTo": "C", "close": "Z"}.get(cmd.tag.split("}")[1], "L") + " ".join(f"{int(p.get('x')) * kx:.2f} {int(p.get('y')) * ky:.2f}" for p in cmd.findall(qn("a:pt")))
            art += f"<path d='{d}' {pen}/>"
    elif fill or line:
        art = f"<rect width='{w}' height='{h}' rx='{min(w, h) * .1667 if kind == 'roundRect' else 0}' {pen}/>"
    # a straight rule has no width or no height, and a browser skips an SVG of size zero
    out = f"<svg style='{css}overflow:visible;min-width:1px;min-height:1px' width='{max(w, 1)}' height='{max(h, 1)}'>{art}</svg>" if art else ""
    if shape.has_text_frame:
        tf = shape.text_frame
        if tf.text.strip():
            pad = " ".join(f"{v.pt if v is not None else d}px" for v, d in ((tf.margin_top, 3.6), (tf.margin_right, 7.2), (tf.margin_bottom, 3.6), (tf.margin_left, 7.2)))
            anchor = {3: "center", 4: "flex-end"}.get(int(tf.vertical_anchor) if tf.vertical_anchor else 1, "flex-start")
            out += f"<div class='t' data-name='{name_attr}' style='{css}display:flex;flex-direction:column;justify-content:{anchor};box-sizing:border-box;padding:{pad};{'white-space:nowrap;' if tf.word_wrap is False else ''}'><div class='in'>{text_html(shape, theme, notes)}</div></div>"
        elif shape.is_placeholder:
            notes["problems"].append(f"{shape.name}: empty placeholder")
    return out


PROBE = """() => {
  const S = document.body.getBoundingClientRect(), out = [];
  const boxes = [...document.querySelectorAll('.t')].map(e => {
    const i = e.querySelector('.in') || e, w = [...i.querySelectorAll('span,td')];  // the words themselves, not the box around them
    const q = w.flatMap(x => [...x.getClientRects()]).filter(a => a.width > 1);
    const b = q.length ? { left: Math.min(...q.map(a => a.left)), top: Math.min(...q.map(a => a.top)), right: Math.max(...q.map(a => a.right)), bottom: Math.max(...q.map(a => a.bottom)) } : i.getBoundingClientRect();
    return { n: e.dataset.name, b, o: e.getBoundingClientRect(), free: getComputedStyle(e).whiteSpace === 'nowrap' };
  });
  for (const { n, b, o, free } of boxes) {
    const tall = Math.round(Math.max(b.bottom - o.bottom, o.top - b.top));
    if (tall > 6) out.push(`${n}: text taller than its box by ${tall} pt`);
    if (b.right > o.right + 3 && !free) out.push(`${n}: text wider than its box`);
    if (b.right > S.right + 1 || b.left < -1 || b.bottom > S.bottom + 1 || b.top < -1) out.push(`${n}: text off the slide`);
  }
  boxes.forEach((p, i) => boxes.slice(i + 1).forEach(q => {
    const w = Math.min(p.b.right, q.b.right) - Math.max(p.b.left, q.b.left), h = Math.min(p.b.bottom, q.b.bottom) - Math.max(p.b.top, q.b.top);
    if (w > 4 && h > 6) out.push(`${p.n} and ${q.n}: texts overlap ${Math.round(w)}x${Math.round(h)} pt`);
  }));
  // a straight rule or connector struck through words, unless an opaque shape drawn later hides it there
  const covered = (l, x, y) => [...document.querySelectorAll('ellipse,rect,path')].some(e => { const r = e.getBoundingClientRect(), f = e.getAttribute('fill') || 'none'; return f !== 'none' && !/,0(\\.\\d+)?\\)$/.test(f) && (l.compareDocumentPosition(e) & 4) && x > r.left && x < r.right && y > r.top && y < r.bottom });
  for (const l of document.querySelectorAll('.rule')) {
    const m = l.getScreenCTM(), P = (x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f];
    const [x1, y1] = P(+l.getAttribute('x1'), +l.getAttribute('y1')), [x2, y2] = P(+l.getAttribute('x2'), +l.getAttribute('y2'));
    for (const { n, b } of boxes) {
      const pad = (b.bottom - b.top) * .22;
      for (let i = 0; i <= 200; i++) { const x = x1 + (x2 - x1) * i / 200, y = y1 + (y2 - y1) * i / 200; if (x > b.left + 1 && x < b.right - 1 && y > b.top + pad && y < b.bottom - pad && !covered(l, x, y)) { out.push(`${l.dataset.name}: line runs through the text of ${n}`); break; } }
    }
  }
  return out;
}"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--width", type=int, default=1600)
    a = parser.parse_args()
    from PIL import Image
    from playwright.sync_api import sync_playwright
    prs = Presentation(str(a.deck))
    W, H, theme = prs.slide_width / EMU, prs.slide_height / EMU, Theme(prs)
    a.out.mkdir(parents=True, exist_ok=True)
    report, shots, forms = [], [], []
    with sync_playwright() as pw:
        browser = launch(pw)
        page = browser.new_page(viewport={"width": math.ceil(W), "height": math.ceil(H)}, device_scale_factor=a.width / W)
        for i, s in enumerate(prs.slides, 1):
            notes = {"sizes": [], "problems": []}
            color = next((c for c in (theme.of(e.find(".//" + qn("p:bgPr"))) for e in (s._element, s.slide_layout._element, s.slide_layout.slide_master._element)) if c), "#fff")
            under = [x for x in s.slide_layout.shapes if not x.is_placeholder]
            page.set_content(f"<body style='margin:0;position:relative;overflow:hidden;width:{W}px;height:{H}px;background:{color}'>" + "".join(draw(x, theme, notes) for x in [*under, *s.shapes]) + "</body>")
            page.evaluate("document.fonts.ready.then(() => 0)")
            problems = notes["problems"] + page.evaluate(PROBE)
            small = sorted({z for z, t in notes["sizes"] if z < 12 and t})
            if small:
                problems.append(f"type below 12 pt: {small}")
            shots.append(a.out / f"slide-{i:02d}.png")
            page.screenshot(path=str(shots[-1]))
            forms.append(tuple(sorted((str(x.shape_type), round((x.left or 0) / prs.slide_width, 1), round((x.top or 0) / prs.slide_height, 1)) for x in s.shapes)))
            report.append({"slide": i, "words": sum(len(t.split()) for _z, t in notes["sizes"]), "native_charts": sum(bool(getattr(x, "has_chart", False)) for x in s.shapes),
                           "notes": bool(s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()), "problems": problems})
        browser.close()
    ims = [Image.open(p).convert("RGB") for p in shots]
    tw, cols = 640, 3 if len(ims) > 4 else 2
    th = round(tw * H / W)
    sheet = Image.new("RGB", (cols * (tw + 12) + 12, -(-len(ims) // cols) * (th + 12) + 12), (32, 32, 34))
    for k, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (12 + k % cols * (tw + 12), 12 + k // cols * (th + 12)))
    sheet.save(a.out / "sheet.png")
    total = {"deck": a.deck.name, "slides": report, "distinct_compositions": f"{len(set(forms))} of {len(forms)}", "renderer": "approximation in a browser, not PowerPoint", "sheet": str(a.out / "sheet.png")}
    (a.out / "report.json").write_text(json.dumps(total, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(total, indent=1, ensure_ascii=False))
    return 1 if any(r["problems"] for r in report) else 0


if __name__ == "__main__":
    sys.exit(main())
