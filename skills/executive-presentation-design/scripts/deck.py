#!/usr/bin/env python3
"""Compose slides in HTML, deliver a native, editable .pptx.

  python deck.py new PASTA --like NOME [--max 7] [--lang pt-BR]      a finished deck to take apart (HTML + fonts); no --like lists them
  python deck.py build PASTA/deck.html [--out deck.pptx] [--no-look]      HTML -> .pptx -> one PNG per slide, read back from the .pptx
  python deck.py font ARQUIVO.ttf --name "Nome" [--wght 800 --wdth 80] --out fonts/x.ttf      one static cut of a variable font

<meta name="pedido" content="max=7; min=5; lang=pt-BR; notes=all">  what the request fixed. `build` refuses, and writes no .pptx, when the deck breaks it.
`new` lends structure, never looks: `build` also exits 1 while the deck still wears the starter's pictures, palette, faces, sentences or box positions.

One <section> is one slide of 960x540 (1 CSS px = 1 pt). Everything becomes a real PowerPoint object: text stays text, <svg> shapes become
editable freeforms, <img> keeps its crop (object-fit/object-position, clip-path polygon), <table> and data-chart become native table and chart.
  :root --dk1 --lt1 --dk2 --lt2 --accent1..6 --major --minor   theme colours and fonts; objects that use them follow the theme
  @font-face url(x.ttf)       embedded in the file (static TTF or WOFF whose licence allows it: OFL). A weight other than 400/700 is its own family
  <section data-layout="Nome" data-transition="morph|push|fade">   same name = same layout; the first h1/h2 is the title placeholder
  data-fixed                  lives on the layout, so behind everything on the slide      data-num     the slide number      data-ph="body|pic"  placeholder
  data-text                   block children become paragraphs of one text box       data-anchor="b|ctr"  text grows from there
  data-morph="x"              same object on the next slide, for Morph    data-build="1"   fades in on click 1
  <figure data-chart><script type="application/json">{"type":"bar|column|line|area|doughnut","cats":[],"series":[{"name":"","values":[],
      "color":"accent1","points":{"3":"accent2"},"labels":true|[3,5]}],"gap":60,"size":14,"max":25,"format":"0"}</script></figure>
  <aside>fala</aside>         speaker notes
Not carried over (it warns): radial gradients, background images, curved clip-paths. Shadows, blur and blend modes: put them in the picture.
Needs python-pptx, Pillow, Playwright with a browser, and fonttools when fonts are embedded.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import url2pathname

HERE = Path(__file__).resolve().parent
STARTERS = HERE.parent / "assets" / "decks"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
NS = f'xmlns:a="{A}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
ROLE = {"dk1": "tx1", "lt1": "bg1", "dk2": "tx2", "lt2": "bg2"}
RECT = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
OVAL = '<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
SAFE = {"Arial", "Arial Black", "Calibri", "Cambria", "Candara", "Consolas", "Constantia", "Corbel", "Courier New", "Franklin Gothic Medium", "Georgia", "Impact",
        "Palatino Linotype", "Segoe UI", "Tahoma", "Times New Roman", "Trebuchet MS", "Verdana"}


def E(v):  # points -> EMU
    return round(v * 12700)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def local(url: str) -> Path:
    return Path(url2pathname(unquote(urlparse(url).path)))


def rounded(r):
    return f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {round(r * 1e5)}"/></a:avLst></a:prstGeom>'


def eot(ttf: bytes) -> bytes:
    """The uncompressed EOT envelope (version 0x00020001, flags 0) of a .fntdata part."""
    from fontTools.ttLib import TTFont
    f = TTFont(io.BytesIO(ttf))
    if "glyf" not in f or "fvar" in f:
        raise ValueError("needs a static TrueType file; `deck.py font` makes one")
    if f.flavor:  # a .woff is the same TrueType, zipped
        f.flavor, b = None, io.BytesIO()
        f.save(b)
        ttf = b.getvalue()
    o = f["OS/2"]
    if o.fsType & 0x0002:
        raise ValueError("the font's own licence bits forbid embedding")
    pan = bytes(getattr(o.panose, k) for k in ("bFamilyType", "bSerifStyle", "bWeight", "bProportion", "bContrast", "bStrokeVariation", "bArmStyle", "bLetterForm", "bMidline", "bXHeight"))
    body = struct.pack("<II", 0x00020001, 0) + pan + struct.pack("<BBIHH", 1, o.fsSelection & 1, o.usWeightClass, o.fsType, 0x504C)
    body += struct.pack("<6I", o.ulUnicodeRange1, o.ulUnicodeRange2, o.ulUnicodeRange3, o.ulUnicodeRange4, getattr(o, "ulCodePageRange1", 1), getattr(o, "ulCodePageRange2", 0))
    body += struct.pack("<I", struct.unpack(">I", struct.pack(">I", f["head"].checkSumAdjustment))[0]) + bytes(16) + b"\0\0"
    for i in (1, 2, 5, 4):
        s = (f["name"].getDebugName(i) or "").encode("utf-16-le")
        body += struct.pack("<H", len(s)) + s + b"\0\0"
    body += struct.pack("<H", 0)  # no root string: any document may use it
    return struct.pack("<II", 8 + len(body) + len(ttf), len(ttf)) + body + ttf


class Writer:
    """Items read from the page -> DrawingML strings."""

    def __init__(self, data):
        self.d, self.lang, self.n = data, data["lang"], 1
        self.theme = {v.upper(): ROLE.get(k, k) for k, v in reversed(list(data["theme"].items()))}

    def color(self, c):
        a = f'<a:alpha val="{round(c["a"] * 1e5)}"/>' if c.get("a", 1) < .999 else ""
        role = self.theme.get(c["hex"])
        return f'<a:schemeClr val="{role}">{a}</a:schemeClr>' if role else f'<a:srgbClr val="{c["hex"]}">{a}</a:srgbClr>'

    def fill(self, f):
        if not f:
            return "<a:noFill/>"
        if "stops" in f:
            stops = "".join(f'<a:gs pos="{round(min(100, max(0, s["at"])) * 1000)}">{self.color(s)}</a:gs>' for s in f["stops"])
            return f'<a:gradFill rotWithShape="1"><a:gsLst>{stops}</a:gsLst><a:lin ang="{round(f["angle"] * 60000) % 21600000}" scaled="0"/></a:gradFill>'
        return f"<a:solidFill>{self.color(f)}</a:solidFill>"

    def line(self, i):
        c, w = i.get("line"), i.get("lw", 0)
        if not c or not w:
            return "<a:ln><a:noFill/></a:ln>"
        dash = ""
        if i.get("dash"):
            d = i["dash"] if len(i["dash"]) % 2 == 0 else i["dash"] * 2
            dash = "<a:custDash>" + "".join(f'<a:ds d="{max(0, round(d[k] / w * 1e5))}" sp="{round(d[k + 1] / w * 1e5)}"/>' for k in range(0, len(d), 2)) + "</a:custDash>"
        join = "<a:round/>" if i.get("join") == "round" else '<a:miter lim="800000"/>'
        ends = ('<a:headEnd type="triangle"/>' if i.get("head") else "") + ('<a:tailEnd type="triangle"/>' if i.get("tail") else "")
        return f'<a:ln w="{E(w)}" cap="{ {"round": "rnd", "square": "sq"}.get(i.get("cap"), "flat")}">{self.fill(c)}{dash}{join}{ends}</a:ln>'

    def face(self, name):
        return "+mj-lt" if name == self.d["major"] else "+mn-lt" if name == self.d["minor"] else name

    def rpr(self, r, tag="a:rPr", rel=None):
        at = "" if tag == "a:defRPr" else f' lang="{self.lang}"'
        at += f' sz="{round(r["size"] * 100)}" b="{int(r["b"])}" i="{int(r["i"])}"' + (' u="sng"' if r.get("u") else "")
        at += f' spc="{round(r["sp"] * 100)}"' + (f' baseline="{r["base"]}"' if r.get("base") else "")
        f = esc(self.face(r["font"]))
        link = f'<a:hlinkClick r:id="{rel(r["href"])}"/>' if rel and r.get("href", "").startswith("http") else ""
        return f'<{tag}{at}>{self.fill(r["c"])}<a:latin typeface="{f}"/>{link}</{tag}>'

    @staticmethod
    def ppr(p, tag="a:pPr", inner=""):
        mark, ind = ('<a:buFont typeface="Arial"/><a:buChar char="&#8226;"/>', f'marL="{E(18)}" indent="{-E(18)}"') if p.get("bullet") else ("<a:buNone/>", 'marL="0" indent="0"')
        return (f'<{tag} {ind} algn="{p["align"]}"><a:lnSpc><a:spcPct val="{round(p["pct"] * 1e5)}"/></a:lnSpc><a:spcBef><a:spcPts val="{round(p["before"] * 100)}"/></a:spcBef>'
                f'<a:spcAft><a:spcPts val="0"/></a:spcAft>{mark}{inner}</{tag}>')

    def body(self, w, inset=(0, 0, 0, 0), rel=None, inherit=None, tag="p:txBody"):
        """inherit = first paragraph of the layout's placeholder: whatever equals it is left out, so the layout stays in command."""
        ps, model = "", next((r for r in inherit["runs"] if "t" in r), None) if inherit else None
        for p in w["paras"]:
            rs = ""
            for r in p["runs"]:
                if "br" in r:
                    rs += "<a:br/>"
                    continue
                same = model and all(r[k] == model[k] for k in ("size", "b", "i", "sp", "c", "font"))
                pr = f'<a:rPr lang="{self.lang}"/>' if same and not r.get("href") else self.rpr(r, rel=rel)
                rs += f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum">{pr}<a:t>{esc(r["t"])}</a:t></a:fld>' if r.get("num") else f'<a:r>{pr}<a:t>{esc(r["t"])}</a:t></a:r>'
            keep = inherit and p["align"] == inherit["align"] and abs(p["pct"] - inherit["pct"]) < .01 and p["before"] == inherit["before"]
            ps += f"<a:p>{'' if keep else self.ppr(p)}{rs}</a:p>"
        le, ri, to, bo = (E(max(0, v)) for v in inset)
        return (f'<{tag}><a:bodyPr wrap="{"none" if w.get("nowrap") else "square"}" lIns="{le}" tIns="{to}" rIns="{ri}" bIns="{bo}" rtlCol="0" anchor="{w.get("anchor", "t")}"><a:noAutofit/></a:bodyPr>'
                f"<a:lstStyle/>{ps}</{tag}>")

    @staticmethod
    def xfrm(i, tag="a:xfrm"):
        rot = f' rot="{round(i["turn"] * 60000) % 21600000}"' if i.get("turn") else ""
        flip = ' flipH="1"' if i.get("flip") else ""
        return f'<{tag}{rot}{flip}><a:off x="{E(i["x"])}" y="{E(i["y"])}"/><a:ext cx="{max(0, E(i["w"]))}" cy="{max(0, E(i["h"]))}"/></{tag}>'

    @staticmethod
    def geom(path, x, y, w, h):
        out = ""
        for c in path:
            pts = "".join(f'<a:pt x="{E(c[k] - x)}" y="{E(c[k + 1] - y)}"/>' for k in range(1, len(c), 2))
            out += {"M": f"<a:moveTo>{pts}</a:moveTo>", "L": f"<a:lnTo>{pts}</a:lnTo>", "C": f"<a:cubicBezTo>{pts}</a:cubicBezTo>", "Z": "<a:close/>"}[c[0]]
        return f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{E(w)}" h="{E(h)}">{out}</a:path></a:pathLst></a:custGeom>'

    def nv(self, i, kind, ph=""):
        self.n += 1
        i["_id"] = self.n
        name = i.get("name") or {"title": "Título", "body": "Texto", "sldNum": "Número"}.get(i.get("ph"), f"{kind} {self.n}")
        alt = f' descr="{esc(i["alt"])}"' if i.get("alt") else ""
        return f'<p:cNvPr id="{self.n}" name="{esc(name)}"{alt}/>', f"<p:nvPr>{ph}</p:nvPr>"

    @staticmethod
    def slack(t):
        """PowerPoint and the browser disagree by a hair on widths: one-liners get air on their free side, so they never wrap."""
        t, al = dict(t), t["paras"][0]["align"]
        extra = max(6, t["w"] * .03) if t.get("single") else 1.5
        t["x"] -= 0 if al in ("l", "just") else extra if al == "r" else extra / 2
        t["w"] += extra
        return t

    def text(self, i, rel=None, ph="", inherit=None, same_place=False):
        j = self.slack(i)
        a, b = self.nv(j, "Texto", ph)
        i["_id"] = j["_id"]
        pr = "<p:spPr/>" if same_place else f'<p:spPr>{self.xfrm(j)}{RECT}{"" if ph else "<a:noFill/>"}</p:spPr>'
        lock = '<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>' if ph else '<p:cNvSpPr txBox="1"/>'
        return f"<p:sp><p:nvSpPr>{a}{lock}{b}</p:nvSpPr>{pr}{self.body(j, rel=rel, inherit=inherit)}</p:sp>"

    def box(self, i, rel=None):
        a, b = self.nv(i, "Forma")
        w = i.get("words")
        body = f'<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:endParaRPr lang="{self.lang}"/></a:p></p:txBody>'
        if w:
            left = w["x"] - i["x"]
            body = self.body(w, (left, max(0, i["w"] - left - w["w"] - (4 if w["single"] else 1.5)), w["y"] - i["y"], 0), rel)
        geo = OVAL if i.get("oval") else rounded(i["round"]) if i.get("round") else RECT
        return f"<p:sp><p:nvSpPr>{a}<p:cNvSpPr/>{b}</p:nvSpPr><p:spPr>{self.xfrm(i)}{geo}{self.fill(i.get('fill'))}{self.line(i)}</p:spPr>{body}</p:sp>"

    def path(self, i, rel=None):
        xs, ys = ([c[k] for c in i["path"] for k in range(q, len(c), 2)] for q in (1, 2))
        i.update(x=min(xs), y=min(ys), w=max(xs) - min(xs), h=max(ys) - min(ys), turn=0)
        a, b = self.nv(i, "Desenho")
        geo = f'<a:prstGeom prst="{i["prst"]}"><a:avLst/></a:prstGeom>' if i.get("prst") else self.geom(i["path"], i["x"], i["y"], i["w"], i["h"])
        return f"<p:sp><p:nvSpPr>{a}<p:cNvSpPr/>{b}</p:nvSpPr><p:spPr>{self.xfrm(i)}{geo}{self.fill(i.get('fill'))}{self.line(i)}</p:spPr></p:sp>"

    def pic(self, i, rid, ph=""):
        a, b = self.nv(i, "Foto", ph)
        le, to, ri, bo = (round(v * 1e5) for v in i["crop"])
        geo = self.geom(i["clip"], 0, 0, i["w"], i["h"]) if i.get("clip") else OVAL if i["round"] >= .5 else rounded(i["round"]) if i["round"] else RECT
        dim = f'<a:alphaModFix amt="{round(i["a"] * 1e5)}"/>' if i["a"] < .999 else ""
        return (f'<p:pic><p:nvPicPr>{a}<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>{b}</p:nvPicPr><p:blipFill><a:blip r:embed="{rid}">{dim}</a:blip>'
                f'<a:srcRect l="{le}" t="{to}" r="{ri}" b="{bo}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{self.xfrm(i)}{geo}</p:spPr></p:pic>')

    def group(self, i, rel=None):
        a, b = self.nv(i, "Desenho")
        kids = "".join(self.path(k) if k["kind"] == "path" else self.text(k) for k in i["kids"])
        x, y = min(k["x"] for k in i["kids"]), min(k["y"] for k in i["kids"])
        w, h = max(k["x"] + k["w"] for k in i["kids"]) - x, max(k["y"] + k["h"] for k in i["kids"]) - y
        f = f'<a:{{0}} x="{E(x)}" y="{E(y)}"/><a:{{1}} cx="{E(w)}" cy="{E(h)}"/>'
        return f'<p:grpSp><p:nvGrpSpPr>{a}<p:cNvGrpSpPr/>{b}</p:nvGrpSpPr><p:grpSpPr><a:xfrm>{f.format("off", "ext")}{f.format("chOff", "chExt")}</a:xfrm></p:grpSpPr>{kids}</p:grpSp>'

    def table(self, i, rel=None):
        a, b = self.nv(i, "Tabela")
        rows = ""
        for r in i["rows"]:
            cells = ""
            for c in r["cells"]:
                le, ri, to, bo = (E(v) for v in c["pad"])
                edge = "".join(f'<a:{k} w="{E(w) if col else 0}">{self.fill(col if w else None)}</a:{k}>' for k, (w, col) in (("lnL", (0, None)), ("lnR", (0, None)), ("lnT", c["top"]), ("lnB", c["bottom"])))
                body = self.body({"paras": [{"align": c["align"], "pct": 1, "before": 0, "runs": c["runs"]}]}, tag="a:txBody", rel=rel) if c["runs"] else f'<a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="{self.lang}"/></a:p></a:txBody>'
                cells += f'<a:tc>{body}<a:tcPr marL="{le}" marR="{ri}" marT="{to}" marB="{bo}" anchor="{c["va"]}">{edge}{self.fill(c["fill"])}</a:tcPr></a:tc>'
            rows += f'<a:tr h="{E(r["h"])}">{cells}</a:tr>'
        grid = "".join(f'<a:gridCol w="{E(w)}"/>' for w in i["cols"])
        return (f'<p:graphicFrame><p:nvGraphicFramePr>{a}<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr>{b}</p:nvGraphicFramePr>{self.xfrm(i, "p:xfrm")}'
                f'<a:graphic><a:graphicData uri="{A.replace("main", "table")}"><a:tbl><a:tblPr firstRow="1"/><a:tblGrid>{grid}</a:tblGrid>{rows}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')


def add_chart(slide, i, w):
    from lxml import etree
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE as X, XL_LABEL_POSITION as LP, XL_LEGEND_POSITION as LG, XL_MARKER_STYLE as MK, XL_TICK_LABEL_POSITION as TL, XL_TICK_MARK as TM
    from pptx.util import Emu, Pt
    s, stack = i["spec"], i["spec"].get("stacked")
    kind = {"bar": X.BAR_STACKED if stack else X.BAR_CLUSTERED, "column": X.COLUMN_STACKED if stack else X.COLUMN_CLUSTERED, "line": X.LINE, "area": X.AREA_STACKED if stack else X.AREA, "doughnut": X.DOUGHNUT}[s["type"]]
    fmt = s.get("format", "General")
    data = CategoryChartData(number_format=fmt)
    data.categories = s["cats"]
    for q in s["series"]:
        data.add_series(q.get("name", "Série"), q["values"])
    gf = slide.shapes.add_chart(kind, *(Emu(E(i[k])) for k in ("x", "y", "w", "h")), data)
    gf.name = i["name"] or "Gráfico"
    if i["alt"]:
        gf._element.nvGraphicFramePr.cNvPr.set("descr", i["alt"])
    i["_id"] = gf.shape_id
    w.n = max(w.n, gf.shape_id)
    ch = gf.chart

    def paint(f, c):
        f.solid()
        node, c = f._xPr.find(f"{{{A}}}solidFill"), str(c)
        for old in list(node):
            node.remove(old)
        role = c if c.startswith("accent") else ROLE.get(c) or w.theme.get(c.lstrip("#").upper())
        etree.SubElement(node, f"{{{A}}}{'schemeClr' if role else 'srgbClr'}").set("val", role or c.lstrip("#").upper())

    def say(font, size, c, bold=False, name=None):
        font.size, font.bold, font.name = Pt(size), bold, w.face(name or w.d["minor"])
        paint(font.fill, c)

    size, ink = s.get("size", 14), s.get("ink", "dk1")
    ch.has_title = False
    ch.font.size = Pt(size)
    ch.has_legend = bool(s.get("legend"))
    if ch.has_legend:
        ch.legend.position, ch.legend.include_in_layout = LG.BOTTOM, False
        say(ch.legend.font, size, ink)
    plot = ch.plots[0]
    if s["type"] in ("bar", "column"):
        plot.gap_width, plot.overlap = s.get("gap", 60), 100 if stack else s.get("overlap", 0)
    if s["type"] == "doughnut":
        hole = plot._element.find(f"{{{C}}}holeSize")
        if hole is not None:
            hole.set("val", str(s.get("hole", 60)))
    else:
        va, ca = ch.value_axis, ch.category_axis
        va.minimum_scale, va.visible, va.has_major_gridlines = s.get("min", 0), bool(s.get("axis")), bool(s.get("grid"))
        if s.get("max") is not None:
            va.maximum_scale = s["max"]
        if s.get("step"):
            va.major_unit = s["step"]
        if s.get("grid"):
            va.major_gridlines.format.line.width = Pt(.75)
            paint(va.major_gridlines.format.line.fill, s["grid"] if isinstance(s["grid"], str) else "lt2")
        for ax in (va, ca):
            ax.major_tick_mark = TM.NONE
            if ax is ca or va.visible:
                say(ax.tick_labels.font, size, ink, bool(s.get("bold")) and ax is ca)
                ax.format.line.fill.background()
        if s.get("base"):
            ca.format.line.width = Pt(1)
            paint(ca.format.line.fill, s["base"])
        ca.tick_label_position = TL.LOW if s.get("cat", True) else TL.NONE
        ca.reverse_order = s["type"] == "bar"
    for k, q in enumerate(s["series"]):
        ser, c, isline = plot.series[k], q.get("color", f"accent{k % 6 + 1}"), s["type"] == "line"
        if isline:
            ser.smooth, ser.format.line.width, ser.marker.style = bool(q.get("smooth")), Pt(q.get("width", 3)), MK.NONE
            paint(ser.format.line.fill, c)
        else:
            paint(ser.format.fill, c)
        hot = q.get("points") or {}
        for n, pc in hot.items():
            pt = ser.points[int(n)]
            if isline:
                pt.marker.style, pt.marker.size = MK.CIRCLE, q.get("dot", 12)
                paint(pt.marker.format.fill, pc)
                pt.marker.format.line.fill.background()
            else:
                paint(pt.format.fill, pc)
        lb = q.get("labels")
        where = LP.CENTER if stack else {"line": LP.ABOVE, "bar": LP.OUTSIDE_END, "column": LP.OUTSIDE_END}.get(s["type"])
        if lb is True:
            d = ser.data_labels
            d.show_value, d.number_format, d.number_format_is_linked = True, fmt, False
            say(d.font, q.get("label_size", size), q.get("label_color", ink), True, q.get("label_font"))
            if where is not None:
                d.position = where
        for n in lb if isinstance(lb, list) else []:
            d = ser.points[n].data_label
            say(d.font, q.get("label_size", size), q.get("label_color") or hot.get(str(n), ink), True, q.get("label_font"))
            if where is not None:
                d.position = where


def transition(kind):
    if kind == "morph":
        return ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
                f'<p:transition {NS} xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" spd="slow" p14:dur="1600"><p159:morph option="byObject"/></p:transition></mc:Choice>'
                f'<mc:Fallback><p:transition {NS} spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
    return {"push": f'<p:transition {NS} spd="slow"><p:push dir="l"/></p:transition>', "fade": f'<p:transition {NS} spd="med"><p:fade/></p:transition>'}[kind]


def timing(steps):
    """steps = one list per click of (shape id, is a p:sp); each click fades its list in."""
    n, start, out = iter(range(3, 9999)), '<p:stCondLst><p:cond delay="{}"/></p:stCondLst>', ""
    par = lambda delay, inner: f'<p:par><p:cTn id="{next(n)}" fill="hold">{start.format(delay)}<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>'
    for ids in steps:
        fx = ""
        for k, (i, sp) in enumerate(ids):
            to = f'<p:tgtEl><p:spTgt spid="{i}"/></p:tgtEl>'
            fx += (f'<p:par><p:cTn id="{next(n)}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold"{" grpId=" + chr(34) + "0" + chr(34) if sp else ""} nodeType="{"withEffect" if k else "clickEffect"}">{start.format(0)}<p:childTnLst>'
                   f'<p:set><p:cBhvr><p:cTn id="{next(n)}" dur="1" fill="hold">{start.format(0)}</p:cTn>{to}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
                   f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{next(n)}" dur="500"/>{to}</p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>')
        out += par("indefinite", par(0, fx))
    bld = "".join(f'<p:bldP spid="{i}" grpId="0"/>' for ids in steps for i, sp in ids if sp)
    ends = "".join(f'<p:{t}CondLst><p:cond evt="on{t.title()}" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:{t}CondLst>' for t in ("prev", "next"))
    return (f'<p:timing {NS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{out}</p:childTnLst></p:cTn>'
            f'{ends}</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>{f"<p:bldLst>{bld}</p:bldLst>" if bld else ""}</p:timing>')


def convert(data, out: Path):
    from lxml import etree
    from PIL import Image
    from pptx import Presentation
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.opc.package import Part
    from pptx.opc.packuri import PackURI
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import qn
    from pptx.util import Pt
    prs, w, lang, warn, media = Presentation(), Writer(data), data["lang"], list(data["warn"]), {}
    prs.slide_width, prs.slide_height = Pt(960), Pt(540)
    master, title = prs.slide_masters[0], data["title"] or "Tema"
    xml = lambda s: parse_xml(s.replace(">", f" {NS}>", 1))

    def image(src):
        p = local(src)
        if p not in media:
            im, blob = Image.open(p), p.read_bytes()
            clear = im.mode in ("RGBA", "LA", "P") and im.convert("RGBA").getextrema()[3][0] < 255
            big = max(im.size) > 2600
            if big:
                im.thumbnail((2600, 2600), Image.LANCZOS)
            if big or im.format == "WEBP" or (not clear and im.format != "JPEG"):  # an opaque PNG photograph weighs ten times more; WebP opens only in recent Office
                b = io.BytesIO()
                im.save(b, "PNG", optimize=True) if clear else im.convert("RGB").save(b, "JPEG", quality=90, subsampling=0)
                blob = b.getvalue()
            media[p] = blob
        return io.BytesIO(media[p])

    def put(tree, part, i, rel=None):
        if i["kind"] == "pic":
            tree.append(xml(w.pic(i, part.get_or_add_image_part(image(i["src"]))[1], '<p:ph type="pic" idx="20"/>' if i["ph"] == "pic" else "")))
        else:
            tree.append(xml(getattr(w, i["kind"])(i, rel)))

    def background(el, bg):
        old = el.cSld.find(qn("p:bg"))
        if old is not None:
            el.cSld.remove(old)
        if bg:
            el.cSld.insert(0, xml(f"<p:bg><p:bgPr>{w.fill(bg)}<a:effectLst/></p:bgPr></p:bg>"))

    def empty(tree):
        for x in list(tree)[2:]:
            tree.remove(x)

    # theme: the deck's own colours and faces
    part = next(r.target_part for r in master.part.rels.values() if r.reltype == RT.THEME)
    t, a = etree.fromstring(part.blob), f"{{{A}}}"
    t.set("name", title)
    for c in t.find(f".//{a}clrScheme"):
        k = c.tag.split("}")[1]
        v = data["theme"].get({"hlink": "accent1", "folHlink": "accent2"}.get(k, k))
        if v:
            c.clear()
            etree.SubElement(c, a + "srgbClr").set("val", v)
    for tag in ("major", "minor"):
        t.find(f".//{a}{tag}Font/{a}latin").set("typeface", data[tag])
    part._blob = etree.tostring(t, xml_declaration=True, encoding="UTF-8", standalone=True)

    # layouts: one per data-layout name, taken from the first slide that uses it
    PH = {"title": '<p:ph type="title"/>', "body": '<p:ph type="body" sz="quarter" idx="{n}"/>', "sldNum": '<p:ph type="sldNum" sz="quarter" idx="12"/>'}

    def ghost(i, ph):
        j = {**w.slack(i), "name": "", "alt": ""}
        a_, b = w.nv(j, "Texto", ph)
        run = next(q for q in i["paras"][0]["runs"] if "t" in q)
        words = f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum"><a:rPr lang="{lang}"/><a:t>‹nº›</a:t></a:fld>' if i["ph"] == "sldNum" else f'<a:r><a:rPr lang="{lang}"/><a:t>{"Título" if i["ph"] == "title" else "Texto"}</a:t></a:r>'
        return (f'<p:sp><p:nvSpPr>{a_}<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>{b}</p:nvSpPr><p:spPr>{w.xfrm(j)}{RECT}</p:spPr><p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="{i["anchor"]}"><a:noAutofit/></a:bodyPr>'
                f'<a:lstStyle>{w.ppr(i["paras"][0], "a:lvl1pPr", w.rpr(run, "a:defRPr"))}</a:lstStyle><a:p>{words}</a:p></p:txBody></p:sp>')

    named = lambda s: s["layout"] or "Livre"
    names, pool = list(dict.fromkeys(map(named, data["slides"]))), list(prs.slide_layouts)
    if len(names) > len(pool):
        sys.exit(f"{len(names)} layouts asked, {len(pool)} available: reuse data-layout names")
    for extra in pool[len(names):]:
        prs.slide_layouts.remove(extra)
    kept, head = {}, None
    for name, lay in zip(names, pool):
        s = next(q for q in data["slides"] if named(q) == name)
        el, tree = lay._element, lay.shapes._spTree
        empty(tree)
        el.attrib.pop("type", None)
        el.set("userDrawn", "1")
        el.cSld.set("name", name)
        background(el, s["bg"])
        kept[name], w.n, n = {"bg": s["bg"]}, 1, 13
        for i in map(copy.deepcopy, s["items"]):
            if i["kind"] == "text" and i["ph"] in PH:
                kept[name][f"body{n}" if i["ph"] == "body" else i["ph"]] = i
                tree.append(xml(ghost(i, PH[i["ph"]].format(n=n))))
                n += i["ph"] == "body"
                head = head or (i if i["ph"] == "title" else None)
            elif i.get("fixed"):
                put(tree, lay.part, i)
            elif i["kind"] == "pic" and i["ph"] == "pic":
                a_, b = w.nv({"name": "Foto"}, "Foto", '<p:ph type="pic" idx="20"/>')
                tree.append(xml(f'<p:sp><p:nvSpPr>{a_}<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>{b}</p:nvSpPr><p:spPr>{w.xfrm(i)}{RECT}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="{lang}"/><a:t>Foto</a:t></a:r></a:p></p:txBody></p:sp>'))
    # master: background and title in the deck's voice, no date or footer nobody asked for
    background(master._element, data["slides"][0]["bg"])
    for sp in list(master.shapes._spTree)[2:]:
        if sp.find(".//" + qn("p:ph")).get("type") in ("dt", "ftr"):
            master.shapes._spTree.remove(sp)
    if head:
        style = master._element.find(qn("p:txStyles")).find(qn("p:titleStyle"))
        for x in list(style):
            style.remove(x)
        style.append(xml(w.ppr(head["paras"][0], "a:lvl1pPr", w.rpr({**next(q for q in head["paras"][0]["runs"] if "t" in q), "size": 32}, "a:defRPr"))))

    for k, s in enumerate(data["slides"], 1):
        lay, keep = pool[names.index(named(s))], kept[named(s)]
        slide = prs.slides.add_slide(lay)
        tree, clicks, w.n, n = slide.shapes._spTree, {}, 1, 13
        empty(tree)
        rel = lambda url, p=slide.part: p.relate_to(url, RT.HYPERLINK, is_external=True)
        if s["bg"] != keep["bg"]:
            background(slide._element, s["bg"])
        for i in s["items"]:
            if i.get("fixed") and i["ph"] != "sldNum":
                continue
            for r in (r for p in i.get("paras", []) + (i.get("words") or {}).get("paras", []) for r in p["runs"]):
                if r.get("t") and r["size"] < 11.9:
                    warn.append(f"slide {k}: type of {r['size']:g} pt: {r['t'][:30]}")
            if i["kind"] == "chart":
                add_chart(slide, i, w)
            elif i["kind"] == "text" and i["ph"] in PH:
                ref = keep.get(f"body{n}" if i["ph"] == "body" else i["ph"])
                there = bool(ref) and all(abs(ref[q] - i[q]) < .6 for q in ("x", "y", "w")) and (i["anchor"] == "t" or abs(ref["h"] - i["h"]) < .6)
                tree.append(xml(w.text(i, rel, PH[i["ph"]].format(n=n), ref and ref["paras"][0], there)))
                n += i["ph"] == "body"
            else:
                put(tree, slide.part, i, rel)
            if i.get("build"):
                clicks.setdefault(i["build"], []).append((i["_id"], i["kind"] in ("text", "box", "path")))
        at = slide._element.find(qn("p:clrMapOvr"))
        if clicks:
            at.addnext(parse_xml(timing([clicks[c] for c in sorted(clicks)])))
        if s["move"]:
            at.addnext(parse_xml(transition(s["move"])))
        if s["notes"]:
            slide.notes_slide.notes_text_frame.text = s["notes"]
        else:
            warn.append(f"slide {k}: no speaker notes")

    # faces travel inside the file
    fam, count = {}, 0
    for f in data["faces"]:
        try:
            blob = eot(local(f["url"]).read_bytes())
        except Exception as error:  # noqa: BLE001 - the deck still opens with a fallback face
            warn.append(f"font {f['family']} not embedded: {error}")
            continue
        count += 1
        slot = ("boldItalic" if f["italic"] else "bold") if f["bold"] else "italic" if f["italic"] else "regular"
        fam.setdefault(f["family"], {})[slot] = prs.part.relate_to(Part(PackURI(f"/ppt/fonts/font{count}.fntdata"), "application/x-fontdata", prs.part.package, blob), RT.FONT)
    if fam:
        el = prs.part._element
        el.set("embedTrueTypeFonts", "1")
        el.set("saveSubsetFonts", "1")
        body = "".join(f'<p:embeddedFont><p:font typeface="{esc(k)}"/>' + "".join(f'<p:{q} r:id="{v[q]}"/>' for q in ("regular", "bold", "italic", "boldItalic") if q in v) + "</p:embeddedFont>" for k, v in fam.items())
        el.find(qn("p:notesSz")).addnext(xml(f"<p:embeddedFontLst>{body}</p:embeddedFontLst>"))
    used = {r["font"] for s in data["slides"] for i in s["items"] for q in [i, *i.get("kids", [])] for p in q.get("paras", []) + (q.get("words") or {}).get("paras", []) for r in p["runs"] if "t" in r}
    warn += [f"font {f} is neither embedded nor common in Office: it will change on another computer" for f in sorted(used - set(fam) - SAFE)]
    cp = prs.core_properties
    cp.title, cp.author, cp.language = data["title"], "", lang
    prs.save(str(out))
    return warn


COMMON = {"pt": "de que não para com uma os do da em um por mais as dos como mas ao das à são você é também só já",
          "es": "de que el la los las una por con para del se no más como pero sus al es lo su está y también ya",
          "en": "the of and to in is that for it with as was on are this be by from you we not at or have",
          "fr": "de la le et les des en un une du que est pour qui dans par sur pas plus au avec ce il sont nous"}


def spoken(slide: dict, notes=True) -> str:
    """Every word of a slide, as the reader and the audience get them."""
    def runs(o):
        if isinstance(o, dict):
            return [o["t"]] if isinstance(o.get("t"), str) else [x for v in o.values() for x in runs(v)]
        return [x for v in o for x in runs(v)] if isinstance(o, list) else []
    return " ".join([*runs(slide["items"]), slide["notes"] if notes else ""])


def language(words: str) -> str | None:
    """The language most of the small words belong to; None when there is too little text to tell."""
    w = re.findall(r"[^\W\d_]+", words.lower())
    hits = {k: sum(x in set(v.split()) for x in w) for k, v in COMMON.items()}
    best = max(hits, key=hits.get)
    return best if hits[best] >= 8 else None


def asked(html: str) -> dict:
    """The countable part of the request, as the deck declares it in <meta name="pedido">."""
    m = re.search(r'<meta name="pedido" content="([^"]*)"', html)
    return {k.strip(): v.strip() for k, _, v in (x.partition("=") for x in (m[1] if m else "").split(";")) if k.strip()}


def broken(want: dict, data: dict) -> list[str]:
    """What the deck breaks of its own request."""
    n, bad = len(data["slides"]), [f'unknown rule "{k}" in <meta name="pedido"> (max, min, lang, notes)' for k in want if k not in ("max", "min", "lang", "notes", "from")]
    if want.get("max") and n > int(want["max"]):
        bad.append(f"{n} slides, and the request allows at most {want['max']}: cut or merge {n - int(want['max'])}, do not squeeze")
    if want.get("min") and n < int(want["min"]):
        bad.append(f"{n} slides, and the request asks for at least {want['min']}")
    if want.get("lang"):
        found = language(" ".join(map(spoken, data["slides"])))
        if data["lang"].lower() != want["lang"].lower():
            bad.append(f'the request is in {want["lang"]} and <html lang="{data["lang"]}"> says otherwise')
        if found and want["lang"][:2].lower() in COMMON and found != want["lang"][:2].lower():
            bad.append(f"the request is in {want['lang']} and the text reads as {found}")
    mute = [str(k) for k, s in enumerate(data["slides"], 1) if not s["notes"]]
    if want.get("notes") == "all" and mute:
        bad.append(f"speaker notes missing on slide {', '.join(mute)}")
    if want.get("notes") == "none" and len(mute) < n:
        bad.append("the request wants no speaker notes")
    return bad


def borrowed(html: str, folder: Path, like: str) -> list[str]:
    """What still looks like the starter: two decks born from it must not look alike."""
    home = STARTERS / like
    if not (home / "deck.html").is_file():
        return []
    old, left = (home / "deck.html").read_text(encoding="utf-8"), []
    pull = lambda rx, t: {x.strip().lower() for x in re.findall(rx, t)}
    same = lambda rx: (pull(rx, html) & pull(rx, old), pull(rx, old))
    pics = {hashlib.sha256(p.read_bytes()).digest() for p in (home / "img").glob("*")}
    kept = [p.name for p in sorted(folder.rglob("img/*")) if p.is_file() and p.name in html and hashlib.sha256(p.read_bytes()).digest() in pics]
    if kept:
        left.append("pictures: " + ", ".join(kept))
    a, b = same(r"(--(?:lt1|dk1|lt2|dk2|accent\d):\s*#\w+)")
    if 2 * len(a) >= len(b):
        left.append(f"palette: {len(a)} of {len(b)} colours")
    a, b = same(r"--(?:major|minor):\s*\"([^\"]+)")
    if a:
        left.append("faces: " + ", ".join(sorted(a)))
    a, b = same(r">([^<>{}]{24,})<")
    if a:
        left.append(f"sentences: {len(a)}, like \"{sorted(a, key=len)[-1][:50]}\"")
    a, b = same(r"(left:-?[\d.]+px;top:-?[\d.]+px;width:[\d.]+px)")
    if len(a) > .4 * len(b):
        left.append(f"composition: {len(a)} of {len(b)} boxes exactly where the starter put them")
    return left


def build(a) -> int:
    from playwright.sync_api import sync_playwright
    sys.path.insert(0, str(HERE))
    from pptx_preview import launch
    src = a.deck.resolve()
    out = (a.out or src.with_suffix(".pptx")).resolve()
    with sync_playwright() as pw:
        b = launch(pw)
        page = b.new_page(viewport={"width": 960, "height": 540})
        page.goto(src.as_uri())
        page.add_style_tag(content="body{margin:0!important}section{position:relative;width:960px;height:540px;overflow:hidden;box-sizing:border-box}section>aside{display:none!important}")
        page.evaluate("Promise.all([...document.fonts].map(f => f.load().catch(() => 0))).then(() => document.fonts.ready).then(() => 0)")
        data = page.evaluate((HERE / "deck_read.js").read_text(encoding="utf-8").strip())
        b.close()
    if not data["slides"]:
        sys.exit("no <section> found")
    html = src.read_text(encoding="utf-8")
    want = asked(html)
    if bad := broken(want, data):
        sys.exit("REFUSED, no .pptx written. The deck breaks its own request:\n  " + "\n  ".join(bad))
    warn = convert(data, out)
    if not want.get("max"):
        warn.append('no slide limit declared: if the request fixes one, <meta name="pedido" content="max=N; ...">')
    print(f"{out}  {len(data['slides'])} slides, {out.stat().st_size / 1e6:.1f} MB")
    for x in dict.fromkeys(warn):
        print("  note:", x)
    left = [] if getattr(a, "fresh", False) or not want.get("from") else borrowed(html, src.parent, want["from"])
    for x in left:
        print(f"  still the starter's {x}")
    if a.no_look:
        return bool(left)
    see = subprocess.run([sys.executable, str(HERE / "pptx_preview.py"), str(out), "--out", str(out.with_name(out.stem + "-look"))], capture_output=True, text=True, encoding="utf-8")
    if not see.stdout:
        sys.exit(see.stderr[-800:])
    r = json.loads(see.stdout)
    for q in r["slides"]:
        for x in q["problems"]:
            print(f"  slide {q['slide']}: {x}")
    print("open every page:", Path(r["sheet"]).parent, "| not drawn:", ", ".join(r["not_drawn"]) or "nothing", "|", r["renderer"])
    return see.returncode or bool(left)


def font(a) -> int:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(a.file)
    if "fvar" in f:
        axes = {x.axisTag: x.defaultValue for x in f["fvar"].axes}
        axes.update({k: getattr(a, k) for k in ("wght", "wdth", "opsz") if getattr(a, k) is not None and k in axes})
        f = instancer.instantiateVariableFont(f, axes)
    for i in (16, 17, 21, 22, 25):
        f["name"].removeNames(nameID=i)
    for i, v in ((1, a.name), (2, "Regular"), (4, a.name), (6, a.name.replace(" ", "") + "-Regular")):
        f["name"].removeNames(nameID=i)
        f["name"].setName(v, i, 3, 1, 0x409)
    f["OS/2"].usWeightClass, f["OS/2"].fsSelection, f["head"].macStyle, f.flavor = 400, 0x40, 0, None
    cut = subset.Subsetter(subset.Options(layout_features=["*"], name_IDs=["*"], name_languages=["*"], notdef_outline=True, hinting=False))
    cut.populate(unicodes=[*range(0x20, 0x250), *range(0x2010, 0x2045), 0x20AC, 0x2116, 0x2122, *range(0x2190, 0x2194), 0x2212, 0x2215, 0x2248, 0x2260, 0x2264, 0x2265, 0x25CF, 0xFB01, 0xFB02])
    cut.subset(f)  # Latin only: a deck should not carry other alphabets it never shows
    a.out.parent.mkdir(parents=True, exist_ok=True)
    f.save(a.out)
    print(a.out, a.out.stat().st_size // 1024, "KB")
    return 0


def new(a) -> int:
    known = sorted(p.name for p in STARTERS.iterdir() if p.is_dir())
    if a.like not in known:
        sys.exit("--like " + " | ".join(known))
    if a.folder.exists() and any(a.folder.iterdir()):
        sys.exit(f"{a.folder} is not empty")
    shutil.copytree(STARTERS / a.like, a.folder, dirs_exist_ok=True)
    page = a.folder / "deck.html"
    html = page.read_text(encoding="utf-8")
    rules = "; ".join(x for x in (f"max={a.max}" if a.max else "", f"lang={a.lang}", "notes=all", f"from={a.like}") if x)
    page.write_text(re.sub(r'<meta name="pedido"[^>]*>', f'<meta name="pedido" content="{rules}">', html), encoding="utf-8", newline="\n")
    print(f"""{page}  pedido: {rules}
This is a structure to transform, not a look to copy. Take the mechanism (how each slide proves its line) and make your own pictures, palette,
faces, sentences and placement from the subject. `build` fails until nothing visible is left of the starter.""")
    n = html.count("<section")
    if a.max and n > a.max:
        print(f"The starter has {n} slides and the request allows {a.max}: cut {n - a.max} before the first build.")
        return 0
    if a.lang[:2].lower() != "pt":
        print(f"The starter is in Portuguese: rewrite it in {a.lang} and set <html lang> before the first build.")
        return 0
    return build(argparse.Namespace(deck=page, out=None, no_look=False, fresh=True))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="do", required=True)
    n = s.add_parser("new")
    n.add_argument("folder", type=Path)
    n.add_argument("--like", default="")
    n.add_argument("--max", type=int, help="the most slides the request allows")
    n.add_argument("--lang", default="pt-BR")
    b = s.add_parser("build")
    b.add_argument("deck", type=Path)
    b.add_argument("--out", type=Path)
    b.add_argument("--no-look", action="store_true")
    f = s.add_parser("font")
    f.add_argument("file", type=Path)
    f.add_argument("--name", required=True)
    f.add_argument("--out", type=Path, required=True)
    for x in ("wght", "wdth", "opsz"):
        f.add_argument(f"--{x}", type=float)
    a = p.parse_args()
    return {"new": new, "build": build, "font": font}[a.do](a)


if __name__ == "__main__":
    sys.exit(main())
