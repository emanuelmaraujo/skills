#!/usr/bin/env python3
"""See every slide of a .pptx when no office suite is installed, and catch what a parser cannot.

  python pptx_preview.py deck.pptx --out DIR [--width 1920]

Reads the real file (master, layout and placeholder inheritance, embedded fonts, runs, gradients, transparency, cropped and clipped pictures,
freeforms, tables, native charts), draws it in a browser and writes one PNG per slide, a contact sheet and a JSON report: text that does not
fit its box, text boxes that collide, lines struck through words, words too faint for what is behind them, objects off the slide, small type,
empty placeholders, stretched pictures, and what it could not draw. It is an approximation: line breaks move a little between PowerPoint and a
browser, charts are redrawn from their data, and SmartArt, shadows, 3D, transitions and animations are not drawn. If PowerPoint, Keynote or
LibreOffice is available, render with it instead. Needs python-pptx, Pillow and Python Playwright with any Chromium, Chrome or Edge.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import math
import os
import re
import struct
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

EMU = 12700  # per point
DASH = {"dash": (4, 3), "sysDash": (3, 1), "dot": (1, 3), "sysDot": (1, 1), "lgDash": (8, 3), "dashDot": (4, 3, 1, 3)}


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


def first(parent, *names):
    return next((e for e in (parent.find(qn(n)) for n in names) if e is not None), None) if parent is not None else None


class Theme:
    def __init__(self, prs):
        self.colors, self.fonts, self.css, self.left_out, self.uid = {}, {"+mj-lt": "Calibri", "+mn-lt": "Calibri"}, "", set(), 0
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
        for f in prs.part._element.iter(qn("p:embeddedFont")):
            name = f.find(qn("p:font")).get("typeface")
            for slot in f:
                kind = slot.tag.split("}")[1]
                if kind == "font":
                    continue
                blob = prs.part.related_part(slot.get(qn("r:id"))).blob
                size, version, flags = struct.unpack("<I", blob[4:8])[0], struct.unpack("<I", blob[8:12])[0], struct.unpack("<I", blob[12:16])[0]
                if flags or not 0x10000 <= version <= 0x20002:
                    self.left_out.add(f"embedded font {name} is compressed; drawn with whatever this computer has")
                    continue
                data = base64.b64encode(blob[-size:]).decode()
                self.css += f"@font-face{{font-family:'{name}';font-weight:{700 if 'bold' in kind.lower() else 400};font-style:{'italic' if 'talic' in kind else 'normal'};src:url(data:font/ttf;base64,{data})}}"

    def color(self, c):
        kind, val = c.tag.split("}")[1], c.get("val", "000000")
        base = "#" + (c.get("lastClr") or "000000") if kind == "sysClr" else "#" + val if kind == "srgbClr" else self.colors.get(val, "#000000")
        rgb = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
        mod, off, alpha = (c.find(qn(t)) for t in ("a:lumMod", "a:lumOff", "a:alpha"))
        if mod is not None:
            rgb = [v * int(mod.get("val")) / 1e5 for v in rgb]
        if off is not None:
            rgb = [v + 255 * int(off.get("val")) / 1e5 for v in rgb]
        return f"rgba({','.join(str(min(255, round(v))) for v in rgb)},{int(alpha.get('val')) / 1e5 if alpha is not None else 1})"

    def of(self, parent):
        """Flat colour of an element that holds a:solidFill."""
        fill = first(parent, "a:solidFill")
        return self.color(fill[0]) if fill is not None and len(fill) else None

    def paint(self, parent, w, h):
        """(paint, defs) for an SVG shape of w x h: flat colour or linear gradient."""
        g = first(parent, "a:gradFill")
        if g is None:
            if first(parent, "a:pattFill", "a:blipFill") is not None:
                self.left_out.add("pattern or picture fill inside a shape")
            return self.of(parent), ""
        self.uid += 1
        lin = g.find(qn("a:lin"))
        if lin is None:
            self.left_out.add("radial gradient drawn as linear")
        a = math.radians(int(lin.get("ang", 0)) / 60000 if lin is not None else 90)
        r = (abs(w * math.cos(a)) + abs(h * math.sin(a))) / 2
        x, y = math.cos(a) * r, math.sin(a) * r
        stops = "".join(f"<stop offset='{int(s.get('pos')) / 1000}%' stop-color='{self.color(s[0])}'/>" for s in sorted(g.iter(qn("a:gs")), key=lambda s: int(s.get("pos"))))
        return f"url(#g{self.uid})", f"<defs><linearGradient id='g{self.uid}' gradientUnits='userSpaceOnUse' x1='{w / 2 - x}' y1='{h / 2 - y}' x2='{w / 2 + x}' y2='{h / 2 + y}'>{stops}</linearGradient></defs>"


def chain(shape):
    """Elements that lend their text style to this shape, nearest first: its own list style, the layout's placeholder, the master's."""
    out, bodies = [], []
    if shape.is_placeholder:
        near, title = shape, "TITLE" in str(shape.placeholder_format.type)
        while near is not None:
            bodies.append(near._element.find(qn("p:txBody")))
            near = getattr(near, "_base_placeholder", None)
        part = shape.part
        master = getattr(getattr(part, "slide_layout", None), "slide_master", None) or getattr(getattr(part, "slide_master", None), "slide_master", None) or getattr(part, "slide_master", None)
        styles = master._element.find(qn("p:txStyles")) if master is not None else None
        out = [first(styles, "p:titleStyle" if title else "p:bodyStyle")]
    else:
        bodies.append(shape._element.find(qn("p:txBody")))
    lists = [first(b, "a:lstStyle") for b in bodies] + out
    return [x for x in (first(s, "a:lvl1pPr") for s in lists) if x is not None], [x for x in (first(b, "a:bodyPr") for b in bodies) if x is not None]


def text_html(shape, theme, notes, number):
    levels, _ = chain(shape)
    style = shape._element.find(qn("p:style"))
    lent = first(style, "a:fontRef")
    base = 40 if shape.is_placeholder and "TITLE" in str(shape.placeholder_format.type) else 18
    out = []
    for p in shape.text_frame.paragraphs:
        pPr = p._p.find(qn("a:pPr"))
        above = [x for x in (pPr, *levels) if x is not None]
        defs = [x for x in (first(q, "a:defRPr") for q in above) if x is not None]
        spans, sizes = [], []
        for r in p._p:
            tag = r.tag.split("}")[1]
            if tag == "br":
                spans.append("<br>")
            if tag not in ("r", "fld"):
                continue
            own = [x for x in (r.find(qn("a:rPr")), *defs) if x is not None]
            pick = lambda k, d=None: next((x.get(k) for x in own if x.get(k) is not None), d)
            size = int(pick("sz", base * 100)) / 100
            latin = next((x.find(qn("a:latin")).get("typeface") for x in own if x.find(qn("a:latin")) is not None), "+mj-lt" if base == 40 else "+mn-lt")
            ink = next((c for c in map(theme.of, own) if c), None) or (theme.color(lent[0]) if lent is not None and len(lent) else theme.colors.get("tx1", "#000"))
            words = str(number) if r.get("type") == "slidenum" else (r.findtext(qn("a:t")) or "")
            up, face = int(pick("baseline", 0)), theme.fonts.get(latin, latin)
            notes["sizes"].append((size, words.strip()))
            sizes.append((size, face, "700" if pick("b") in ("1", "true") else "400"))
            css = f"font:{'italic ' if pick('i') in ('1', 'true') else ''}{sizes[-1][2]} {size * (.66 if up else 1)}px '{face}',sans-serif;line-height:inherit;letter-spacing:{int(pick('spc', 0)) / 100}px;color:{ink};{'text-decoration:underline;' if pick('u', 'none') != 'none' else ''}{f'position:relative;top:{-up / 1e5}em;' if up else ''}white-space:pre-wrap"
            spans.append(f'<span style="{css}">{html.escape(words)}</span>')
        get = lambda k, d=None: next((x.get(k) for x in above if x.get(k) is not None), d)
        gap = lambda k: next((int(s.get("val")) / 100 for s in (x.find(f"{qn(k)}/{qn('a:spcPts')}") for x in above) if s is not None), 0)
        line, pct = next((x.find(qn("a:lnSpc")) for x in above if x.find(qn("a:lnSpc")) is not None), None), 1.0
        exact = f"line-height:{int(line[0].get('val')) / 100}px;" if line is not None and line[0].tag == qn("a:spcPts") else ""
        if line is not None and not exact:
            pct = int(line[0].get("val")) / 1e5
        size, face, weight = max(sizes, default=(base, theme.fonts["+mn-lt"], "400"))
        align = {"ctr": "center", "r": "right", "just": "justify"}.get(get("algn"), "left")
        bullet = next((x for x in (first(q, "a:buChar", "a:buNone", "a:buAutoNum") for q in above) if x is not None), None)
        hang = f"padding-left:{int(get('marL', 0)) / EMU}px;text-indent:{int(get('indent', 0)) / EMU}px;" if get("marL") else ""
        mark = f"<b style='display:inline-block;font-weight:400;text-indent:0;width:{-int(get('indent', -228600)) / EMU}px'>{html.escape(bullet.get('char'))}</b>" if bullet is not None and bullet.tag == qn("a:buChar") else ""
        out.append(f"<p {'' if exact else f'data-pct={pct}'} data-size='{size}' data-face=\"{face}\" data-weight='{weight}' style='position:relative;margin:{gap('a:spcBef')}px 0 {gap('a:spcAft')}px;text-align:{align};font-size:{size}px;{hang}{exact}'>{mark}{''.join(spans) or '&nbsp;'}</p>")
    return "".join(out)


def number(v, code):
    """A value the way a simple number format shows it, with a decimal comma."""
    code = (code or "General").split(";")[0]
    if code == "General":
        return f"{v:g}".replace(".", ",")
    core = re.search(r"[#0][#0,.]*", re.sub(r'"[^"]*"', lambda m: "\x01" * len(m[0]), code))
    if not core:
        return f"{v:g}"
    pat = code[core.start():core.end()]
    digits = len(pat.split(".")[1]) if "." in pat else 0
    s = f"{v * (100 if '%' in re.sub(chr(34) + '[^' + chr(34) + ']*' + chr(34), '', code) else 1):{',' if ',' in pat else ''}.{digits}f}".translate(str.maketrans(",.", ".,"))
    return (code[:core.start()] + s + code[core.end():]).replace('"', "").replace("\\", "")


def chart_svg(chart, w, h, theme):
    """Bars, lines, areas and rings from the chart's own data, colours and type; enough to judge size, order and emphasis."""
    plot = chart.plots[0]
    kind, cats, series = type(plot).__name__, [str(c) for c in plot.categories], list(plot.series)
    root, dark = chart._chartSpace, theme.colors.get("tx1", "#333")
    grouping, direction = plot._element.find(qn("c:grouping")), plot._element.find(qn("c:barDir"))
    stacked, flat = grouping is not None and "tacked" in grouping.get("val", ""), direction is not None and direction.get("val") == "bar"

    def look(el, d=(14, dark, "400", theme.fonts["+mn-lt"])):
        r = el.find(f"{qn('c:txPr')}//{qn('a:defRPr')}") if el is not None else None
        if r is None:
            return d
        lat = r.find(qn("a:latin"))
        return (int(r.get("sz", d[0] * 100)) / 100, theme.of(r) or d[1], "700" if r.get("b") == "1" else "400", theme.fonts.get(lat.get("typeface"), lat.get("typeface")) if lat is not None else d[3])

    base = look(root)
    word = lambda x, y, s, t, at="middle": f"<text x='{x:.1f}' y='{y:.1f}' font-size='{t[0]}' fill='{t[1]}' font-weight='{t[2]}' font-family=\"'{t[3]}',sans-serif\" text-anchor='{at}'>{html.escape(s)}</text>"
    cat_ax, val_ax = root.find(".//" + qn("c:catAx")), root.find(".//" + qn("c:valAx"))
    on = lambda ax: ax is not None and (ax.find(qn("c:delete")) is None or ax.find(qn("c:delete")).get("val") in ("0", "false"))
    ct, vt = look(cat_ax, base), look(val_ax, base)
    cats_on = on(cat_ax) and (cat_ax.find(qn("c:tickLblPos")) is None or cat_ax.find(qn("c:tickLblPos")).get("val") != "none")

    def label(s, i):
        """(style, format) of the label of point i, or None."""
        for box in (s._element.find(qn("c:dLbls")), plot._element.find(qn("c:dLbls"))):
            if box is None:
                continue
            fmt = box.find(qn("c:numFmt"))
            fmt = fmt.get("formatCode") if fmt is not None and fmt.get("sourceLinked") != "1" else s._element.findtext(".//" + qn("c:val") + "//" + qn("c:formatCode"))
            for one in box.findall(qn("c:dLbl")):
                if int(one.find(qn("c:idx")).get("val")) == i:
                    show = one.find(qn("c:showVal"))
                    return (look(one, look(box, base)), fmt) if show is not None and show.get("val") == "1" else None
            show = box.find(qn("c:showVal"))
            if show is not None and show.get("val") == "1":
                return look(box, base), fmt
        return None

    vals = [[v or 0 for v in s.values] for s in series]
    pal = [theme.colors.get(f"accent{i}", "#888888") for i in range(1, 7)]
    tint = lambda k, i=None: next((theme.of(d.find(qn("c:spPr"))) for d in series[k]._element.findall(qn("c:dPt")) if i is not None and int(d.find(qn("c:idx")).get("val")) == i and theme.of(d.find(qn("c:spPr")))), None) or theme.of(series[k]._element.find(qn("c:spPr"))) or pal[(k if i is None or kind not in ("DoughnutPlot", "PiePlot") else i) % 6]
    out, legend = [], root.find(".//" + qn("c:legend")) is not None
    if legend:
        x, names = 4, cats if kind in ("DoughnutPlot", "PiePlot") else [s.name for s in series]
        for k, n in enumerate(names):
            out += [f"<rect x='{x}' y='{h - 13}' width='10' height='10' fill='{tint(0, k) if len(names) != len(series) else tint(k)}'/>", word(x + 15, h - 4, n, base, "start")]
            x += 30 + len(n) * base[0] * .52
        h -= 26
    if kind in ("DoughnutPlot", "PiePlot"):
        hole = plot._element.find(qn("c:holeSize"))
        R, total, a = min(w, h) / 2 * .94, sum(vals[0]) or 1, -math.pi / 2
        r0 = R * (int(hole.get("val")) / 100 if hole is not None else 0)
        for i, v in enumerate(vals[0]):
            b = a + 2 * math.pi * min(v / total, .9999)
            P = lambda r, t: f"{w / 2 + r * math.cos(t):.2f} {h / 2 + r * math.sin(t):.2f}"
            big = int(b - a > math.pi)
            out.append(f"<path d='M{P(R, a)}A{R} {R} 0 {big} 1 {P(R, b)}L{P(r0, b)}A{r0} {r0} 0 {big} 0 {P(r0, a)}Z' fill='{tint(0, i)}' stroke='#fff'/>")
            lb, m = label(series[0], i), (a + b) / 2
            if lb:
                out.append(word(w / 2 + (R + r0) / 2 * math.cos(m), h / 2 + (R + r0) / 2 * math.sin(m) + lb[0][0] / 3, number(v, lb[1]), lb[0]))
            a = b
    else:
        top = max(max(0, *(sum(c) if stacked else max(c) for c in zip(*vals))), 1e-9) * 1.08
        low = min(0, min(min(v) for v in vals)) * 1.08
        for ax in (val_ax,):
            hi, lo = (ax.find(f"{qn('c:scaling')}/{qn(t)}") for t in ("c:max", "c:min")) if ax is not None else (None, None)
            top, low = float(hi.get("val")) if hi is not None else top, float(lo.get("val")) if lo is not None else low
        big = max([lb[0][0] for s in series for i in range(len(cats)) if (lb := label(s, i))], default=0)
        lab_w = min(w * .4, 12 + ct[0] * .55 * max(map(len, cats))) if cats_on else 0
        left = lab_w if flat else (vt[0] * 2.6 if on(val_ax) else 4)
        head, foot = (0 if flat else big + 8), (0 if flat else ct[0] * 1.9 if cats_on else 4)
        W, H = w - left - (big * 2.4 if flat else 4), h - foot - head
        scale = lambda v: (v - low) / (top - low)
        grid = val_ax.find(qn("c:majorGridlines")) if val_ax is not None else None
        if not flat and (grid is not None or on(val_ax)):
            unit = val_ax.find(qn("c:majorUnit"))
            step = float(unit.get("val")) if unit is not None else 10 ** math.floor(math.log10(top - low)) / (1 if (top - low) / 10 ** math.floor(math.log10(top - low)) > 4 else 2)
            v = low
            while v <= top + 1e-9:
                y = head + (1 - scale(v)) * H
                if grid is not None:
                    out.append(f"<path d='M{left} {y}H{left + W}' stroke='{theme.of(first(grid.find(qn('c:spPr')), 'a:ln')) or '#ccc'}' stroke-width='.75'/>")
                if on(val_ax):
                    out.append(word(left - 7, y + vt[0] / 3, number(v, val_ax.find(qn("c:numFmt")).get("formatCode") if val_ax.find(qn("c:numFmt")) is not None else None), vt, "end"))
                v += step
        slot = (H if flat else W) / len(cats)
        if kind == "BarPlot":
            lap = (plot.overlap or 0) / 100
            many = 1 if stacked else len(series)
            thick = slot / (many - (many - 1) * lap + (plot.gap_width if plot.gap_width is not None else 150) / 100)
            for i in range(len(cats)):
                acc = 0
                for k, s in enumerate(series):
                    v = vals[k][i]
                    a, b = sorted((scale(max(low, acc)), scale(acc + v)))
                    off = i * slot + (slot - thick * (many - (many - 1) * lap)) / 2 + (0 if stacked else k * thick * (1 - lap))
                    x, y, bw, bh = (left + a * W, off, (b - a) * W, thick) if flat else (left + off, head + (1 - b) * H, thick, (b - a) * H)
                    out.append(f"<rect x='{x:.2f}' y='{y:.2f}' width='{max(0, bw):.2f}' height='{max(0, bh):.2f}' fill='{tint(k, i)}'/>")
                    lb = label(s, i)
                    if lb:
                        t, up = number(v, lb[1]), lb[0][0]
                        out.append(word(x + bw / 2, y + bh / 2 + up * .35, t, lb[0]) if stacked else word(x + bw + 7, y + bh / 2 + up * .35, t, lb[0], "start") if flat else word(x + bw / 2, y + bh + up if v < 0 else y - 6, t, lb[0]))
                    acc += v if stacked else 0
        else:
            at = lambda i: left + (slot * (i + .5) if kind == "LinePlot" else W * i / max(1, len(cats) - 1))
            below = [0] * len(cats)
            for k, s in enumerate(series):
                own = s._element.find(qn("c:spPr"))
                ln = first(own, "a:ln")
                now = [b + v for b, v in zip(below, vals[k])] if stacked else vals[k]
                pts = [(at(i), head + (1 - scale(v)) * H) for i, v in enumerate(now)]
                if kind == "AreaPlot":
                    out.append(f"<polygon points='{' '.join(f'{x:.1f},{y:.1f}' for x, y in pts + [(at(i), head + (1 - scale(below[i] if stacked else max(low, 0))) * H) for i in reversed(range(len(cats)))])}' fill='{tint(k)}'/>")
                    below = now if stacked else below
                else:
                    out.append(f"<polyline fill='none' stroke='{theme.of(ln) or pal[k % 6]}' stroke-width='{int(ln.get('w', 28575)) / EMU if ln is not None else 2.25}' stroke-linejoin='round' stroke-linecap='round' points='{' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)}'/>")
                for d in s._element.findall(qn("c:dPt")):
                    m, i = d.find(qn("c:marker")), int(d.find(qn("c:idx")).get("val"))
                    if m is not None and m.find(qn("c:symbol")) is not None and m.find(qn("c:symbol")).get("val") != "none":
                        out.append(f"<circle cx='{pts[i][0]:.1f}' cy='{pts[i][1]:.1f}' r='{int(m.find(qn('c:size')).get('val', 7)) / 2 if m.find(qn('c:size')) is not None else 3.5}' fill='{theme.of(m.find(qn('c:spPr'))) or pal[k % 6]}'/>")
                for i, v in enumerate(vals[k]):
                    lb = label(s, i)
                    if lb:
                        out.append(word(pts[i][0], pts[i][1] - 11, number(v, lb[1]), lb[0]))
        rule = theme.of(first(cat_ax.find(qn("c:spPr")), "a:ln")) if cat_ax is not None else None
        if rule:
            y = head + (1 - scale(max(low, 0))) * H
            out.append(f"<path d='{f'M{left} 0V{H}' if flat else f'M{left} {y}H{left + W}'}' stroke='{rule}'/>")
        every = 1 if flat else max(1, math.ceil(max(map(len, cats)) * ct[0] * .58 / max(1, slot)))
        for i, c in enumerate(cats if cats_on else []):
            if flat:
                out.append(word(left - 10, i * slot + slot / 2 + ct[0] * .35, c, ct, "end"))
            elif i % every == 0:
                out.append(word(left + slot * (i + .5) if kind != "AreaPlot" else left + W * i / max(1, len(cats) - 1), head + H + ct[0] * 1.45, c, ct, "middle" if kind != "AreaPlot" or 0 < i < len(cats) - 1 else "start" if not i else "end"))
    return f"<svg width='{w}' height='{h + 26 * legend}' style='position:absolute;inset:0;overflow:visible'>{''.join(out)}</svg>"


def outline(sp, w, h):
    """SVG path data of a custom geometry, with whether the path closes."""
    for path in sp.iter(qn("a:path")):
        kx, ky, d = w / max(1, int(path.get("w", 0) or 0)), h / max(1, int(path.get("h", 0) or 0)), ""
        kx, ky = kx if int(path.get("w", 0) or 0) else 0, ky if int(path.get("h", 0) or 0) else 0
        for cmd in path:
            d += {"moveTo": "M", "cubicBezTo": "C", "quadBezTo": "Q", "close": "Z"}.get(cmd.tag.split("}")[1], "L") + " ".join(f"{int(p.get('x')) * kx:.2f} {int(p.get('y')) * ky:.2f}" for p in cmd.findall(qn("a:pt")))
        yield d


def draw(shape, theme, notes, page, dx=0.0, dy=0.0, sx=1.0, sy=1.0):
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        x = shape._element.grpSpPr.find(qn("a:xfrm"))
        o, e, co, ce = (x.find(qn(t)) for t in ("a:off", "a:ext", "a:chOff", "a:chExt"))
        kx, ky = int(e.get("cx")) / max(1, int(ce.get("cx"))), int(e.get("cy")) / max(1, int(ce.get("cy")))
        ox, oy = dx + sx * (int(o.get("x")) - int(co.get("x")) * kx), dy + sy * (int(o.get("y")) - int(co.get("y")) * ky)
        return "".join(draw(s, theme, notes, page, ox, oy, sx * kx, sy * ky) for s in shape.shapes)
    pos = [getattr(shape, p) for p in ("left", "top", "width", "height")]
    if any(v is None for v in pos):
        notes["problems"].append(f"{shape.name}: no position")
        return ""
    x, y, w, h = (dx + pos[0] * sx) / EMU, (dy + pos[1] * sy) / EMU, pos[2] * sx / EMU, pos[3] * sy / EMU
    sp = shape._element.find(qn("p:spPr"))
    f = first(sp, "a:xfrm")
    rot, mirror = getattr(shape, "rotation", 0) or 0, f is not None and f.get("flipH") == "1"
    css = f"position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;{f'transform:rotate({rot}deg);' if rot else ''}"
    if first(sp, "a:effectLst") is not None and len(first(sp, "a:effectLst")):
        theme.left_out.add("shadow, glow or soft edge")
    geom = first(sp, "a:prstGeom")
    kind = geom.get("prst") if geom is not None else "custom" if first(sp, "a:custGeom") is not None else "rect"
    adj = geom.find(".//" + qn("a:gd")) if geom is not None else None
    radius = min(w, h) * (int(adj.get("fmla").split()[1]) / 1e5 if adj is not None else .16667) if kind == "roundRect" else 0
    if shape._element.tag == qn("p:pic"):
        im, (cl, ct, cr, cb) = shape.image, (shape.crop_left, shape.crop_top, shape.crop_right, shape.crop_bottom)
        iw, ih = w / max(.01, 1 - cl - cr), h / max(.01, 1 - ct - cb)
        if not shape._element.find(".//" + qn("p:cNvPr")).get("descr"):
            notes["problems"].append(f"{shape.name}: picture without alternative text")
        stretch = abs((im.size[0] / im.size[1]) / (iw / ih) - 1)
        if stretch > .02:
            notes["problems"].append(f"{shape.name}: picture stretched {stretch * 100:.0f}%")
        sharp = im.size[0] * (1 - cl - cr) / max(1, w)
        if sharp < 1.1:
            notes["problems"].append(f"{shape.name}: picture has only {im.size[0] * (1 - cl - cr):.0f} px across {w:.0f} pt, it will look soft")
        dim = shape._element.find(".//" + qn("a:alphaModFix"))
        cut = f"clip-path:path('{' '.join(outline(sp, w, h))}');" if kind == "custom" else "border-radius:50%;" if kind == "ellipse" else f"border-radius:{radius}px;"
        data = base64.b64encode(im.blob).decode()
        turn = f"transform:rotate({rot}deg) scaleX(-1);" if mirror else ""
        return f"<div style=\"{css}{turn}overflow:hidden;{cut}opacity:{int(dim.get('amt', 100000)) / 1e5 if dim is not None else 1}\"><img src='data:{im.content_type};base64,{data}' style='position:absolute;left:{-cl * iw}px;top:{-ct * ih}px;width:{iw}px;height:{ih}px'></div>"
    if getattr(shape, "has_chart", False):
        return f"<div style='{css}'>{chart_svg(shape.chart, w, h, theme)}</div>"
    name_attr = html.escape(shape.name, quote=True)
    if getattr(shape, "has_table", False):
        rows = ""
        for r in shape.table.rows:
            rows += f"<tr style='height:{r.height / EMU}px'>"
            for c in r.cells:
                pr, spans, al = c._tc.tcPr, "", "left"
                for p in c.text_frame.paragraphs:
                    al = {2: "center", 3: "right"}.get(int(p.alignment) if p.alignment else 1, "left")
                    for q in p.runs:
                        rp, size = q._r.find(qn("a:rPr")), q.font.size.pt if q.font.size else 18
                        lat = first(rp, "a:latin")
                        face = theme.fonts.get(lat.get("typeface"), lat.get("typeface")) if lat is not None else theme.fonts["+mn-lt"]
                        notes["sizes"].append((size, q.text.strip()))
                        spans += f"<span style=\"font:{'italic ' if q.font.italic else ''}{700 if q.font.bold else 400} {size}px '{face}',sans-serif;color:{theme.of(rp) or theme.colors.get('tx1', '#000')}\">{html.escape(q.text)}</span>"
                edge = "".join(f"border-{side}:{int(e.get('w', 12700)) / EMU}px solid {theme.of(e)};" for side, e in (("top", first(pr, "a:lnT")), ("bottom", first(pr, "a:lnB"))) if e is not None and theme.of(e))
                pad = " ".join(f"{int(pr.get(k, d)) / EMU if pr is not None else d / EMU}px" for k, d in (("marT", 45720), ("marR", 91440), ("marB", 45720), ("marL", 91440)))
                rows += f"<td style='{edge}padding:{pad};text-align:{al};vertical-align:{ {'ctr': 'middle', 'b': 'bottom'}.get(pr.get('anchor') if pr is not None else '', 'top')};background:{theme.of(pr) or 'none'}'>{spans}</td>"
            rows += "</tr>"
        cols = "".join(f"<col style='width:{c.width / EMU}px'>" for c in shape.table.columns)
        return f"<table class='t' data-name='{name_attr}' style='{css}border-collapse:collapse;table-layout:fixed'>{cols}{rows}</table>"
    if getattr(shape, "shape_type", None) is None and sp is None:
        theme.left_out.add(f"object {shape.name} (SmartArt, media or OLE)")
        return ""
    ln, style = first(sp, "a:ln"), shape._element.find(qn("p:style"))
    fill, defs = theme.paint(sp, w, h)
    line, more = theme.paint(ln, w, h)
    lw = int(ln.get("w", 9525)) / EMU if ln is not None else 0
    if style is not None:  # shapes drawn by hand take fill and line from the theme when they set none
        ref = lambda tag: next((theme.color(e[0]) for e in [style.find(qn(tag))] if e is not None and len(e) and e.get("idx") != "0"), None)
        if first(sp, "a:solidFill", "a:noFill", "a:gradFill", "a:pattFill", "a:blipFill") is None and kind not in ("line", "straightConnector1"):
            fill = ref("a:fillRef")
        if first(ln, "a:solidFill", "a:noFill", "a:gradFill") is None:
            line, lw = ref("a:lnRef"), lw or .75
    pen, art = f"fill=\"{fill or 'none'}\" stroke=\"{line or 'none'}\" stroke-width='{lw}'", defs + more
    dash = first(ln, "a:custDash", "a:prstDash")
    if dash is not None and line:
        d = [int(v) / 1e5 for s in dash for v in (s.get("d"), s.get("sp"))] if dash.tag == qn("a:custDash") else DASH.get(dash.get("val"), ())
        pen += f" stroke-dasharray='{' '.join(f'{v * lw:.2f}' for v in d)}'" if d else ""
    if ln is not None and ln.get("cap") in ("rnd", "sq"):
        pen += f" stroke-linecap='{'round' if ln.get('cap') == 'rnd' else 'square'}'"
    if first(ln, "a:round") is not None:
        pen += " stroke-linejoin='round'"
    for end, attr in (("a:tailEnd", "marker-end"), ("a:headEnd", "marker-start")):
        e = first(ln, end)
        if e is not None and e.get("type", "none") != "none" and line:
            theme.uid += 1
            art += f"<defs><marker id='m{theme.uid}' viewBox='0 0 10 10' refX='7' refY='5' markerWidth='3.4' markerHeight='3.4' orient='auto-start-reverse'><path d='M0 0L10 5L0 10Z' fill='{line}'/></marker></defs>"
            pen += f" {attr}='url(#m{theme.uid})'"
    shown = bool(fill or line)
    if kind in ("line", "straightConnector1"):
        up = f is not None and (f.get("flipV") == "1") != (f.get("flipH") == "1")
        art += f"<line class='rule' data-name='{name_attr}' x1='0' y1='{h if up else 0}' x2='{w}' y2='{0 if up else h}' {pen}/>"
    elif kind == "ellipse":
        art += f"<ellipse cx='{w / 2}' cy='{h / 2}' rx='{w / 2}' ry='{h / 2}' {pen}/>"
    elif kind == "custom":
        for d in outline(sp, w, h):
            ends = re.fullmatch(r"M(\S+) (\S+)L(\S+) (\S+)", d)
            art += f"<line class='rule' data-name='{name_attr}' x1='{ends[1]}' y1='{ends[2]}' x2='{ends[3]}' y2='{ends[4]}' {pen}/>" if ends else f"<path d='{d}' {pen}/>"
    elif shown:
        if kind not in ("rect", "roundRect"):
            theme.left_out.add(f"preset shape {kind} drawn as a rectangle")
        art += f"<rect width='{w}' height='{h}' rx='{radius}' {pen}/>"
    # a straight rule has no width or no height, and a browser skips an SVG of size zero
    out = f"<svg style='{css}overflow:visible;min-width:1px;min-height:1px' width='{max(w, 1)}' height='{max(h, 1)}'>{art}</svg>" if shown else ""
    if shape.has_text_frame:
        tf = shape.text_frame
        if tf.text.strip():
            _, bodies = chain(shape)
            get = lambda k, d: next((b.get(k) for b in bodies if b.get(k) is not None), d)
            pad = " ".join(f"{int(get(k, d)) / EMU}px" for k, d in (("tIns", 45720), ("rIns", 91440), ("bIns", 45720), ("lIns", 91440)))
            anchor = {"ctr": "center", "b": "flex-end"}.get(get("anchor", "t"), "flex-start")
            out += f"<div class='t' data-name='{name_attr}' style='{css}display:flex;flex-direction:column;justify-content:{anchor};box-sizing:border-box;padding:{pad};{'white-space:nowrap;' if get('wrap', 'square') == 'none' else ''}'><div class='in'>{text_html(shape, theme, notes, page)}</div></div>"
        elif shape.is_placeholder:
            notes["problems"].append(f"{shape.name}: empty placeholder")
    return out


# PowerPoint counts line spacing from the font's own line height, and moves the first line up by what it takes away: measure, then place.
SETTLE = """() => {
  const q = document.createElement('span'), memo = {}; q.textContent = 'Hg'; q.style.cssText = 'position:absolute;visibility:hidden;line-height:normal;white-space:nowrap'; document.body.append(q);
  for (const p of document.querySelectorAll('p[data-pct]')) {
    const { pct, size, face, weight } = p.dataset, k = face + weight; if (!(k in memo)) { q.style.font = `${weight} 200px "${face}"`; q.style.lineHeight = 'normal'; memo[k] = q.getBoundingClientRect().height / 200; }
    const full = memo[k] * size, now = full * pct; p.style.lineHeight = now + 'px'; p.style.top = -Math.abs(full - now) / 2 + 'px';
  }
  q.remove();
}"""

PROBE = """() => {
  const S = document.body.getBoundingClientRect(), out = [], words = [];
  const trim = a => ({ left: a.left, right: a.right, top: a.top + (a.bottom - a.top) * .2, bottom: a.bottom - (a.bottom - a.top) * .2 });  // ink, not the font's box
  const boxes = [...document.querySelectorAll('.t')].map(e => {
    const i = e.querySelector('.in') || e, w = [...i.querySelectorAll('span')];
    const q = w.flatMap(x => [...x.getClientRects()].filter(a => a.width > 1).map(a => { const t = trim(a); words.push({ n: e.dataset.name, c: getComputedStyle(x).color, s: parseFloat(getComputedStyle(x).fontSize), r: [t.left, t.top, t.right, t.bottom] }); return t; }));
    const b = q.length ? { left: Math.min(...q.map(a => a.left)), top: Math.min(...q.map(a => a.top)), right: Math.max(...q.map(a => a.right)), bottom: Math.max(...q.map(a => a.bottom)) } : i.getBoundingClientRect();
    return { n: e.dataset.name, b, q, lines: i.getBoundingClientRect(), o: e.getBoundingClientRect(), turned: /rotate/.test(e.style.transform), free: getComputedStyle(e).whiteSpace === 'nowrap' };
  });
  for (const { n, b, o, lines, free, turned } of boxes) {
    const tall = Math.round(Math.max(lines.bottom - o.bottom, o.top - lines.top));
    if (tall > 6 && !turned) out.push(`${n}: text taller than its box by ${tall} pt`);
    if (b.right > o.right + 3 && !free && !turned) out.push(`${n}: text wider than its box`);
    if (b.right > S.right + 1 || b.left < -1 || b.bottom > S.bottom + 1 || b.top < -1) out.push(`${n}: text off the slide`);
  }
  boxes.forEach((p, i) => boxes.slice(i + 1).forEach(q => {
    let W = 0, H = 0; for (const a of p.q) for (const b of q.q) { const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (w > 4 && h > 3 && w * h > W * H) { W = w; H = h; } }
    if (W) out.push(`${p.n} and ${q.n}: texts overlap ${Math.round(W)}x${Math.round(H)} pt`);
  }));
  // a straight rule or connector struck through words, unless an opaque shape drawn later hides it there
  const covered = (l, x, y) => [...document.querySelectorAll('ellipse,rect,path')].some(e => { const r = e.getBoundingClientRect(), f = e.getAttribute('fill') || 'none'; return f !== 'none' && !/,0(\\.\\d+)?\\)$/.test(f) && (l.compareDocumentPosition(e) & 4) && x > r.left && x < r.right && y > r.top && y < r.bottom });
  for (const l of document.querySelectorAll('.rule')) {
    const m = l.getScreenCTM(), P = (x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f];
    const [x1, y1] = P(+l.getAttribute('x1'), +l.getAttribute('y1')), [x2, y2] = P(+l.getAttribute('x2'), +l.getAttribute('y2'));
    for (const { n, q } of boxes) {
      let hit = false; for (const b of q) { const pad = (b.bottom - b.top) * .08; for (let i = 0; i <= 200 && !hit; i++) { const x = x1 + (x2 - x1) * i / 200, y = y1 + (y2 - y1) * i / 200; hit = x > b.left + 1 && x < b.right - 1 && y > b.top + pad && y < b.bottom - pad && !covered(l, x, y); } }
      if (hit) out.push(`${l.dataset.name}: line runs through the text of ${n}`);
    }
  }
  return [out, words];
}"""


def faint(words, shot, scale):
    """Text whose colour is too close to what is really behind it (photograph, gradient or shape), measured on the pixels."""
    from PIL import Image
    im, found = Image.open(io.BytesIO(shot)).convert("RGB"), {}
    lum = lambda c: sum(k * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), c))
    for q in words:
        c = [float(v) for v in re.findall(r"[\d.]+", q["c"])]
        area = im.crop([round(v * scale) for v in (max(0, q["r"][0]), max(0, q["r"][1]), q["r"][2], q["r"][3])])
        if min(area.size) < 1 or (len(c) > 3 and c[3] < .4):
            continue
        small = area.resize((min(48, area.width), min(8, area.height)), Image.BOX)
        need, ink = (3 if q["s"] >= 18 else 4.5), lum(c[:3])
        px = [small.getpixel((x, y)) for x in range(small.width) for y in range(small.height)]
        ratios = sorted((max(ink, lum(p)) + .05) / (min(ink, lum(p)) + .05) for p in px)
        low = ratios[len(ratios) // 5]  # one fifth of the words sits on something at least this weak
        if low < need:
            found[q["n"]] = min((low, need), found.get(q["n"], (99, 0)))
    return [f"{n}: contrast {r:.1f}:1 with what is behind it (needs {need})" for n, (r, need) in found.items()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--width", type=int, default=1920)
    a = parser.parse_args()
    from PIL import Image
    from playwright.sync_api import sync_playwright
    prs = Presentation(str(a.deck))
    W, H, theme = prs.slide_width / EMU, prs.slide_height / EMU, Theme(prs)
    a.out.mkdir(parents=True, exist_ok=True)
    for old in a.out.glob("slide-*.png"):
        old.unlink()
    report, shots, forms = [], [], []
    with sync_playwright() as pw:
        browser = launch(pw)
        page = browser.new_page(viewport={"width": math.ceil(W), "height": math.ceil(H)}, device_scale_factor=a.width / W)
        for i, s in enumerate(prs.slides, 1):
            notes = {"sizes": [], "problems": []}
            bg = next((e for e in (x._element.find(".//" + qn("p:bgPr")) for x in (s, s.slide_layout, s.slide_layout.slide_master)) if e is not None), None)
            paint, defs = theme.paint(bg, W, H) if bg is not None else ("#fff", "")
            quiet = {"sizes": [], "problems": []}  # what the layout holds is judged once, on the slide that uses it
            under = [x for lay in (s.slide_layout.slide_master, s.slide_layout) for x in lay.shapes if not x.is_placeholder]
            page.set_content(f"<style>{theme.css}</style><body style='margin:0;position:relative;overflow:hidden;width:{W}px;height:{H}px;background:#fff'><svg style='position:absolute;inset:0' width='{W}' height='{H}'>{defs}<rect width='{W}' height='{H}' fill=\"{paint or '#fff'}\"/></svg>"
                             + "".join(draw(x, theme, quiet, i) for x in under) + "".join(draw(x, theme, notes, i) for x in s.shapes) + "</body>")
            page.evaluate("Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => 0)")
            page.evaluate(SETTLE)
            found, words = page.evaluate(PROBE)
            shots.append(a.out / f"slide-{i:02d}.png")
            page.screenshot(path=str(shots[-1]))
            page.add_style_tag(content=".t span{color:transparent!important;text-decoration:none!important}")
            problems = notes["problems"] + found + faint(words, page.screenshot(), a.width / W)
            small = sorted({z for z, t in notes["sizes"] if z < 12 and t})
            if small:
                problems.append(f"type below 12 pt: {small}")
            forms.append(tuple(sorted((str(x.shape_type), round((x.left or 0) / prs.slide_width, 1), round((x.top or 0) / prs.slide_height, 1)) for x in s.shapes)))
            report.append({"slide": i, "layout": s.slide_layout.name, "words": sum(len(t.split()) for _z, t in notes["sizes"]), "native_charts": sum(bool(getattr(x, "has_chart", False)) for x in s.shapes),
                           "notes": bool(s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()), "problems": problems})
        browser.close()
    ims = [Image.open(p).convert("RGB") for p in shots]
    tw, cols = 640, 3 if len(ims) > 4 else 2
    th = round(tw * H / W)
    sheet = Image.new("RGB", (cols * (tw + 12) + 12, -(-len(ims) // cols) * (th + 12) + 12), (32, 32, 34))
    for k, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (12 + k % cols * (tw + 12), 12 + k // cols * (th + 12)))
    sheet.save(a.out / "sheet.png")
    total = {"deck": a.deck.name, "slides": report, "distinct_compositions": f"{len(set(forms))} of {len(forms)}", "not_drawn": sorted(theme.left_out), "renderer": "approximation in a browser, not PowerPoint", "sheet": str(a.out / "sheet.png")}
    (a.out / "report.json").write_text(json.dumps(total, indent=1, ensure_ascii=False), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(total, indent=1, ensure_ascii=False))
    return 1 if any(r["problems"] for r in report) else 0


if __name__ == "__main__":
    sys.exit(main())
