"""Six slides asking a plant director to fix compressed-air leaks. Everything but the opening picture is native and editable.

  python deck.py out.pptx          Illustrative figures for a fictional plant.
Arithmetic: R$ 735 mil/ano em energia dos compressores x 31% = R$ 228 mil/ano = R$ 19 mil/mes; R$ 46 mil / R$ 19 mil = 2,4 meses.
"""
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt

HERE = Path(__file__).parent
prs = Presentation()
prs.slide_width, prs.slide_height = Pt(960), Pt(540)
theme = next(r.target_part for r in prs.slide_masters[0].part.rels.values() if r.reltype.endswith("/theme"))
root = etree.fromstring(theme.blob)
COL = {"dk1": "16202A", "lt1": "FFFFFF", "dk2": "1B2F42", "lt2": "E9ECEB", "accent1": "1F78A8", "accent2": "D7341F", "accent3": "9FB1BB", "accent4": "E0A03A", "accent5": "5B7382", "accent6": "C9D3D6"}
for c in root.find(".//" + qn("a:clrScheme")):
    k = c.tag.split("}")[1]
    if k in COL:
        for x in list(c):
            c.remove(x)
        etree.SubElement(c, qn("a:srgbClr")).set("val", COL[k])
for t in ("a:majorFont", "a:minorFont"):
    root.find(".//" + qn(t) + "/" + qn("a:latin")).set("typeface", "Bahnschrift")
theme._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
layout = prs.slide_layouts[5]  # "title only": the title stays a real title for the outline view and screen readers


def rgb(k):
    return RGBColor.from_string(COL.get(k, k))


def put(tf, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, gap=0):
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (words, size, color, bold) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.line_spacing, p.space_before = align, spacing, Pt(gap if i else 0)
        r = p.add_run()
        r.text, r.font.size, r.font.bold, r.font.color.rgb = words, Pt(size), bold, rgb(color)


def slide(bg, title, x, y, w, h, size, color="dk1", notes=""):
    s = prs.slides.add_slide(layout)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(bg)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Pt(x), Pt(y), Pt(w), Pt(h)
    put(t.text_frame, [(line, size, color, True) for line in title.split("\n")], spacing=.9)
    s.notes_slide.notes_text_frame.text = notes
    return s


def text(s, x, y, w, h, *lines, **k):
    b = s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    put(b.text_frame, lines, **k)
    return b


def shape(s, kind, x, y, w, h, fill=None, line=None, lw=1.0):
    o = s.shapes.add_shape(kind, Pt(x), Pt(y), Pt(w), Pt(h))
    o.shadow.inherit = False
    if fill:
        o.fill.solid()
        o.fill.fore_color.rgb = rgb(fill)
    else:
        o.fill.background()
    if line:
        o.line.color.rgb, o.line.width = rgb(line), Pt(lw)
    else:
        o.line.fill.background()
    return o


def rule(s, x1, y1, x2, y2, color, w=1.0):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
    c.line.color.rgb, c.line.width = rgb(color), Pt(w)


def columns(s, box, cats, name, vals, colors, lo, hi, gap, size=15, fmt="General"):
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series(name, vals)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, *(Pt(v) for v in box), cd).chart
    ch.has_legend = ch.has_title = False
    ch.font.size, ch.font.color.rgb = Pt(size), rgb("dk1")
    ch.value_axis.visible = ch.value_axis.has_major_gridlines = False
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = lo, hi
    ch.category_axis.format.line.color.rgb = rgb("accent3")
    ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    pl = ch.plots[0]
    pl.gap_width, pl.has_data_labels = gap, True
    pl.data_labels.position, pl.data_labels.font.size = XL_LABEL_POSITION.OUTSIDE_END, Pt(size)
    pl.data_labels.number_format, pl.data_labels.number_format_is_linked = fmt, False
    pl.series[0].invert_if_negative = False
    for i, c in enumerate(colors):
        f = pl.series[0].points[i].format.fill
        f.solid()
        f.fore_color.rgb = rgb(c)


SRC = "Dados ilustrativos de uma planta fictícia."
# 1 ------------------------------------------------- the machine nobody listed
s = slide("dk1", "A máquina\nmais cara\nda fábrica\nnão faz nada.", 48, 60, 420, 260, 60, "FFFFFF", "Abrir em silêncio. Deixar a sala procurar qual máquina é. Só então: é o ar que vaza.")
pic = s.shapes.add_picture(str(HERE / "abertura.jpg"), 0, 0, prs.slide_width, prs.slide_height)
pic._element.find(".//" + qn("p:cNvPr")).set("descr", "Tubulação azul com ar escapando por uma junta; ao lado, um manômetro marca 7 bar.")
s.shapes._spTree.remove(pic._element)
s.shapes._spTree.insert(2, pic._element)

# 2 ------------------------------------------------- the pipe, to scale
s = slide("lt2", "De cada 100 litros de ar que pagamos para comprimir,\n31 somem no caminho", 48, 44, 860, 76, 32, notes="A barra é a proporção exata: 31% da largura. O número vem do teste de carga com a planta parada.")
shape(s, MSO_SHAPE.RECTANGLE, 0, 226, 960 * .69, 132, "accent1")
for i in range(31):  # 31 separate pieces, thinning out as they leave the pipe
    k = i / 30
    h = 132 * (1 - .82 * k)
    shape(s, MSO_SHAPE.RECTANGLE, 960 * .69 + 4 + i * 9.5, 226 + (132 - h) / 2 - 34 * k ** 2, 6.6 - 3.2 * k, h, "accent2")
text(s, 48, 262, 520, 60, ("69 chegam às máquinas", 32, "FFFFFF", True), anchor=MSO_ANCHOR.MIDDLE)
text(s, 666, 382, 260, 80, ("31 vazam", 32, "accent2", True), ("R$ 228 mil por ano", 20, "dk1", False), gap=2)
text(s, 48, 500, 700, 18, (SRC + " Teste de carga com a produção parada.", 12, "accent5", False))

# 3 ------------------------------------------------- Sunday
s = slide("FFFFFF", "No domingo ninguém trabalha.\nO compressor, sim.", 48, 44, 700, 80, 34, notes="Se nada consome ar, tudo o que o compressor faz no domingo é repor vazamento. É a prova mais barata que existe.")
columns(s, (40, 146, 620, 342), ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"], "Carga média do compressor (%)", (82, 85, 84, 86, 81, 47, 31), ["accent6"] * 6 + ["accent2"], 0, 95, 38, 16)
text(s, 706, 262, 214, 190, ("31%", 72, "accent2", True), ("de carga com a fábrica vazia: é só vazamento sendo reposto.", 19, "dk1", False), gap=0)
text(s, 48, 500, 700, 18, (SRC + " Carga média do compressor, em % da capacidade.", 12, "accent5", False))

# 4 ------------------------------------------------- where it is
s = slide("dk2", "Quatro pontos respondem por dois terços da perda", 48, 44, 860, 42, 32, "FFFFFF", "Os círculos têm área proporcional à perda. Os 19 restantes são engates e mangueiras.")
for x, y, w, h, n in ((48, 112, 250, 196, "Prensas"), (306, 112, 330, 116, "Esmaltação"), (306, 236, 330, 196, "Fornos"), (48, 316, 250, 116, "Compressores"), (644, 112, 268, 320, "Embalagem")):
    shape(s, MSO_SHAPE.RECTANGLE, x, y, w, h, None, "accent5", 1.5)
    text(s, x + 12, y + 9, 150, 20, (n, 15, "accent3", False))
for x1, y1, x2, y2 in ((205, 390, 205, 284), (205, 284, 470, 284), (470, 284, 470, 176), (470, 176, 778, 176), (778, 176, 778, 330), (400, 284, 400, 360), (400, 360, 552, 360)):
    rule(s, x1, y1, x2, y2, "accent1", 5)
shape(s, MSO_SHAPE.RECTANGLE, 176, 366, 58, 44, "accent1")  # the compressor the pipes start from
for x, y in ((90, 170), (262, 180), (92, 278), (340, 196), (392, 146), (600, 206), (616, 140), (350, 284), (340, 410), (470, 230), (610, 412), (614, 262), (676, 196), (690, 262), (680, 396), (872, 150), (884, 280), (850, 404), (92, 402)):
    shape(s, MSO_SHAPE.OVAL, x - 5, y - 5, 10, 10, "accent4")
for x, y, pct in ((173, 222, 27), (778, 320, 18), (500, 176, 12), (552, 360, 9)):
    r = 11.6 * pct ** .5
    c = shape(s, MSO_SHAPE.OVAL, x - r, y - r, 2 * r, 2 * r, "accent2")
    put(c.text_frame, [(f"{pct}%", round(14 + pct / 1.7), "FFFFFF", True)], PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    c.text_frame.word_wrap = False
text(s, 48, 452, 700, 26, ("Os outros 19 vazamentos somam 34%: mangueiras e engates.", 19, "FFFFFF", False))
text(s, 48, 500, 700, 18, (SRC + " Área do círculo proporcional à perda.", 12, "accent3", False))

# 5 ------------------------------------------------- money
bal = [-46 + 19 * i for i in range(9)]
s = slide("FFFFFF", "O conserto se paga no terceiro mês", 48, 44, 760, 42, 34, notes="46 dividido por 19 dá 2,4 meses. A conta usa a tarifa média do último ano, sem reajuste.")
columns(s, (40, 100, 880, 306), ["hoje"] + [f"mês {i}" for i in range(1, 9)], "Saldo acumulado (R$ mil)", bal, ["accent2" if v < 0 else "accent1" for v in bal], -60, 120, 45, 15, "+0;-0;0")
for x, big, small, col in ((48, "R$ 46 mil", "uma vez: peças, mão de obra e um domingo parado", "accent2"), (500, "R$ 19 mil", "por mês que deixam de vazar", "accent1")):
    text(s, x, 418, 420, 62, (big, 30, col, True), (small, 16, "dk1", False))
text(s, 48, 500, 700, 18, (SRC + " Saldo acumulado em R$ mil.", 12, "accent5", False))

# 6 ------------------------------------------------- the ask
s = slide("accent2", "Precisamos de um domingo.", 48, 142, 880, 84, 66, "FFFFFF", "Parar de falar aqui. A resposta que queremos é uma data.")
text(s, 48, 246, 800, 40, ("E de R$ 46 mil aprovados até sexta para comprar as peças.", 24, "FFFFFF", False))
for i, (day, what) in enumerate((("sexta", "verba aprovada"), ("quinta seguinte", "peças na planta"), ("domingo", "parada de 8 horas"), ("segunda", "medimos de novo"))):
    x = 48 + i * 222
    if i < 3:
        rule(s, x + 7, 408, x + 229, 408, "FFFFFF", 2)
    r = 13 if i == 2 else 7
    shape(s, MSO_SHAPE.OVAL, x + 7 - r, 408 - r, 2 * r, 2 * r, "FFFFFF")
    text(s, x, 430, 206, 56, (day, 20, "FFFFFF", True), (what, 17, "FFFFFF", False))
prs.save(sys.argv[1])
