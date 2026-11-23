from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from pathlib import Path
import os

NAVY = RGBColor(0x0B, 0x1F, 0x3A)
LIGHT = RGBColor(0xF5, 0xF7, 0xFA)
TEAL = RGBColor(0x12, 0xB5, 0xB0)
RED = RGBColor(0xE5, 0x48, 0x4D)
GREEN = RGBColor(0x2F, 0xB6, 0x7C)
AMBER = RGBColor(0xF5, 0xA5, 0x24)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x1A, 0x24, 0x33)
GRAY = RGBColor(0x5B, 0x66, 0x75)
LINE = RGBColor(0xD5, 0xDC, 0xE4)
TEAL_DARK = RGBColor(0x0E, 0x8C, 0x88)
RED_DARK = RGBColor(0xB3, 0x26, 0x2B)
GREEN_DARK = RGBColor(0x1F, 0x7A, 0x54)
AMBER_DARK = RGBColor(0xA8, 0x6A, 0x00)
LIGHT_RED = RGBColor(0xFD, 0xE8, 0xE9)
LIGHT_GREEN = RGBColor(0xE6, 0xF7, 0xEF)
LIGHT_AMBER = RGBColor(0xFE, 0xF3, 0xDC)
LIGHT_TEAL = RGBColor(0xE0, 0xF7, 0xF6)
LIGHT_GRAY = RGBColor(0xEC, 0xF0, 0xF4)

SW, SH, M = 13.333, 7.5, 0.55
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = Path(os.environ.get("DECK_OUT", str(ROOT / "IoT_Security_Lab.pptx")))


def set_bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def style_shape(shape, fill=None, line=None, line_w=1.0, dash=None):
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
        if dash is not None:
            shape.line.dash_style = dash
    shape.shadow.inherit = False


def add_text(slide, x, y, w, h, text, size=18, color=DARK, bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Segoe UI",
             spacing=1.0, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_lines(slide, x, y, w, h, items, size=20, color=DARK, spacing=1.0,
              gap=8, bold=False, bullet="•  "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = spacing
        r = p.add_run()
        r.text = (bullet + item) if bullet else item
        r.font.name = "Segoe UI"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def box(slide, x, y, w, h, fill, line=None, text="", size=18, color=DARK,
        bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        rounded=False, line_w=1.0, dash=None, font="Segoe UI"):
    shp_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shp_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
    style_shape(shp, fill, line, line_w, dash)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.0
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return shp


def multi_box(slide, x, y, w, h, fill, line=None, lines=None, rounded=False,
              line_w=1.0, dash=None):
    shp_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shp_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
    style_shape(shp, fill, line, line_w, dash)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for i, (txt, sz, col, bold) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.line_spacing = 1.0
        r = p.add_run()
        r.text = txt
        r.font.name = "Segoe UI"
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = col
    return shp


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=1.5, dash=None, both=False):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                      Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if dash is not None:
        conn.line.dash_style = dash
    ln = conn.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    if both:
        head = ln.makeelement(qn("a:headEnd"), {"type": "triangle", "w": "med", "len": "med"})
        ln.append(head)
    return conn


def title(slide, text, color=NAVY, size=None):
    if size is None:
        size = 30 if len(text) > 58 else 32
    add_text(slide, M, 0.28, 12.23, 1.0, text, size=size, color=color, bold=True,
             spacing=0.95)


def footer(slide, num):
    add_text(slide, M, 7.16, 6.0, 0.24, "IoT Security Lab · 2026", size=10, color=GRAY)
    add_text(slide, 11.7, 7.16, 1.05, 0.24, str(num), size=10, color=GRAY, align=PP_ALIGN.RIGHT)


def phase_strip(slide, current=None):
    add_text(slide, M, 6.74, 1.8, 0.26, "Progression :", size=11, color=GRAY,
             anchor=MSO_ANCHOR.MIDDLE)
    x0, y, w, h, gap = 2.45, 6.72, 0.92, 0.31, 0.11
    for i in range(8):
        x = x0 + i * (w + gap)
        if i >= 6:
            fill, col, ln = LIGHT_AMBER, AMBER_DARK, AMBER
            dash = MSO_LINE_DASH_STYLE.DASH
        elif i == current:
            fill, col, ln = TEAL, WHITE, TEAL
            dash = None
        else:
            fill, col, ln = LIGHT_TEAL, TEAL_DARK, TEAL
            dash = None
        box(slide, x, y, w, h, fill, ln, f"P{i}", size=11, color=col,
            bold=(i == current), rounded=True, line_w=1.0, dash=dash)


def notes(slide, text, source):
    ns = slide.notes_slide
    ns.notes_text_frame.text = text.strip() + "\n\nSource : " + source


def table(slide, x, y, w, h, rows, col_widths, header_fill=NAVY,
          header_size=18, body_size=18, row_fills=None, cell_colors=None,
          aligns=None):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                                   Inches(w), Inches(h))
    tbl = shape.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(h / len(rows))
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = val
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            for p in tf.paragraphs:
                if aligns:
                    p.alignment = aligns[c]
                for run in p.runs:
                    run.font.name = "Segoe UI"
                    run.font.size = Pt(header_size if r == 0 else body_size)
                    run.font.bold = (r == 0)
                    run.font.color.rgb = WHITE if r == 0 else DARK
            fill = header_fill if r == 0 else (row_fills[r] if row_fills else WHITE)
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            if cell_colors and (r, c) in cell_colors:
                for p in tf.paragraphs:
                    for run in p.runs:
                        run.font.color.rgb = cell_colors[(r, c)]
    return tbl


def chart(slide, x, y, w, h, categories, series, colors, ymax=None,
          chart_title=None, legend=True):
    cd = CategoryChartData()
    cd.categories = categories
    for name, vals in series:
        cd.add_series(name, vals)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y),
                                Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.font.name = "Segoe UI"
    ch.font.size = Pt(14)
    ch.has_title = bool(chart_title)
    if chart_title:
        ch.chart_title.text_frame.text = chart_title
        for p in ch.chart_title.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(14)
                r.font.bold = True
                r.font.color.rgb = DARK
                r.font.name = "Segoe UI"
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(14)
        ch.legend.font.name = "Segoe UI"
    plot = ch.plots[0]
    plot.gap_width = 80
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.font.size = Pt(14)
    dl.font.bold = True
    dl.font.name = "Segoe UI"
    dl.number_format = "0"
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    for i, ser in enumerate(ch.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = colors[i]
        ser.format.line.fill.background()
    ch.value_axis.minimum_scale = 0
    if ymax is not None:
        ch.value_axis.maximum_scale = ymax
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.tick_labels.font.size = Pt(14)
    ch.value_axis.tick_labels.font.name = "Segoe UI"
    ch.category_axis.tick_labels.font.size = Pt(14)
    ch.category_axis.tick_labels.font.name = "Segoe UI"
    return ch

def content_slide(prs, num):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, LIGHT)
    footer(slide, num)
    return slide


def slide_01(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    box(slide, 0, 0, 0.18, 7.5, TEAL)
    add_text(slide, 0.9, 1.25, 11.6, 0.8, "IoT Security Lab", size=52, color=WHITE, bold=True)
    add_text(slide, 0.9, 2.25, 11.4, 1.4,
             "Construire, attaquer, puis sécuriser un broker MQTT",
             size=28, color=TEAL, bold=True, spacing=1.0)
    add_text(slide, 0.9, 4.55, 11.0, 0.5, "Taha Yassine Ben Zouari", size=22, color=WHITE, bold=True)
    add_text(slide, 0.9, 5.05, 11.0, 0.45,
             "Étudiant en cybersécurité — EPI Sousse", size=20, color=WHITE)
    add_text(slide, 0.9, 5.75, 11.0, 0.4, "2026 · laboratoire virtuel · phases 0 à 5",
             size=18, color=GRAY)
    box(slide, 10.35, 1.35, 1.0, 1.0, None, TEAL, "TLS", size=22, color=TEAL,
        bold=True, rounded=True, line_w=2.0)
    box(slide, 11.45, 1.35, 1.0, 1.0, None, GREEN, "ACL", size=22, color=GREEN,
        bold=True, rounded=True, line_w=2.0)
    notes(slide,
          "Bonjour. Je vais raconter une démarche complète d'audit et de durcissement d'une infrastructure IoT MQTT. Le fil rouge est simple : on ne sécurise bien que ce que l'on a d'abord validé, puis attaqué. Chaque affirmation renvoie à un fichier du dépôt. Les phases zéro à cinq sont terminées ; les phases six et sept seront annoncées comme travail futur, sans résultat inventé.",
          "README.md, docs/phase1-validation.md, docs/phase5-validation.md")


def slide_02(prs):
    slide = content_slide(prs, 2)
    title(slide, "Le fil rouge : valider, attaquer, corriger, prouver")
    labels = ["Problème", "Méthode", "Laboratoire", "Attaque", "Contre-mesures", "Preuves"]
    fills = [NAVY, TEAL, TEAL, RED, GREEN, GREEN]
    x, step, w, h = 0.55, 2.0, 2.2, 1.05
    for i, lab in enumerate(labels):
        shp = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x + i * step), Inches(2.0),
                                     Inches(w), Inches(h))
        style_shape(shp, fills[i], None)
        tf = shp.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = lab
        r.font.name = "Segoe UI"
        r.font.size = Pt(18)
        r.font.bold = True
        r.font.color.rgb = WHITE
    stats = [("6 phases livrées", TEAL_DARK), ("26 commits", NAVY), ("15 minutes", GREEN_DARK)]
    for i, (txt, col) in enumerate(stats):
        box(slide, 0.55 + i * 4.12, 4.25, 3.85, 1.2, WHITE, LINE, txt, size=22, color=col,
            bold=True, rounded=True)
    add_text(slide, 0.55, 5.85, 12.2, 0.5,
             "Chaque affirmation renvoie à un fichier du dépôt.", size=20, color=GRAY,
             align=PP_ALIGN.CENTER)
    notes(slide,
          "En quinze minutes, je vais suivre six étapes : le problème, la méthode, le laboratoire, l'attaque, les contre-mesures et les preuves. Le dépôt contient six phases livrées et vingt-six commits. L'objectif n'est pas d'impressionner avec des outils, mais de montrer une démarche reproductible : on construit, on valide, on attaque, on corrige, puis on prouve. Chaque slide indique la source exacte de ce qui est affirmé. La démonstration reste volontairement courte et factuelle.",
          "README.md, docs/*.md, git log --oneline")


def slide_03(prs):
    slide = content_slide(prs, 3)
    title(slide, "Un objet connecté qui parle en clair est une conversation publique")
    add_lines(slide, 0.55, 1.65, 6.2, 4.4, [
        "Broker MQTT = bureau de poste à boîtes aux lettres par thème.",
        "Sans TLS, l'enveloppe est ouverte ; sans ACL, toutes les boîtes s'ouvrent.",
        "Lire, écrire ou falsifier la télémétrie devient trivial.",
    ], size=22, gap=14)
    box(slide, 7.3, 2.1, 4.9, 2.9, WHITE, NAVY, "", line_w=2.0)
    roof = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(7.1), Inches(1.45),
                                  Inches(5.3), Inches(0.8))
    style_shape(roof, NAVY, None)
    box(slide, 9.3, 3.85, 0.9, 1.15, NAVY, None, "")
    for i, lab in enumerate(["T°", "Humidité", "Commande"]):
        box(slide, 7.55 + i * 1.38, 2.45, 1.2, 0.6, LIGHT_TEAL, TEAL, lab, size=14,
            color=TEAL_DARK, bold=True, rounded=True)
    add_text(slide, 7.3, 2.1, 4.9, 0.3, "BUREAU DE POSTE", size=14, color=NAVY,
             bold=True, align=PP_ALIGN.CENTER)
    box(slide, 7.3, 5.25, 4.9, 0.7, LIGHT_RED, RED, "EN CLAIR — lisible par tous",
        size=18, color=RED_DARK, bold=True, rounded=True)
    add_text(slide, 0.55, 6.1, 6.2, 0.45, "Analogie : la carte postale.", size=18,
             color=GRAY, italic=True)
    notes(slide,
          "Commençons par l'analogie. Un broker MQTT est un bureau de poste : les objets déposent des messages dans des boîtes aux lettres organisées par thème, et les abonnés retirent ceux qui les intéressent. Sans TLS, l'enveloppe circule ouverte : n'importe qui sur le réseau peut lire le contenu. Sans ACL, la liste d'invités n'existe pas : toutes les boîtes sont accessibles. Un objet compromis peut alors lire la télémétrie, écrire à la place d'un autre ou falsifier une mesure. Le laboratoire va le montrer avec des outils standards.",
          "docs/phase3-audit-results.md, docs/phase2-weakness-inventory.md")


def slide_04(prs):
    slide = content_slide(prs, 4)
    title(slide, "Trois architectures, une même méthode : valider avant d'attaquer")
    cards = [
        ("Référence", "1883 · anonyme · 1 réseau", WHITE, TEAL, TEAL_DARK),
        ("Vulnérable", "1883 + 9001 · admin/admin · ACL #", LIGHT_RED, RED, RED_DARK),
        ("Sécurisée", "8883 · mTLS · ACL · 3 réseaux", LIGHT_GREEN, GREEN, GREEN_DARK),
    ]
    for i, (name, desc, fill, ln, col) in enumerate(cards):
        multi_box(slide, 0.55 + i * 4.07, 1.65, 3.94, 2.15, fill, ln, [
            (name, 24, col, True), (desc, 18, DARK, False)
        ], rounded=True, line_w=2.0)
    steps = ["Construire", "Valider", "Attaquer", "Corriger", "Prouver"]
    fills = [NAVY, TEAL, RED, AMBER, GREEN]
    for i, lab in enumerate(steps):
        shp = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(0.55 + i * 2.35),
                                     Inches(4.25), Inches(2.3), Inches(0.9))
        style_shape(shp, fills[i], None)
        tf = shp.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = lab
        r.font.name = "Segoe UI"
        r.font.size = Pt(18)
        r.font.bold = True
        r.font.color.rgb = WHITE
    add_text(slide, 0.55, 5.5, 12.2, 0.5,
             "Chaque étape laisse une preuve versionnée.", size=20, color=GRAY,
             align=PP_ALIGN.CENTER)
    notes(slide,
          "La méthode tient en trois architectures. La référence reproduit un fonctionnement minimal : un broker, un objet simulé, un abonné. La version vulnérable ajoute volontairement les erreurs classiques. La version sécurisée applique les contre-mesures. Pour chacune, on suit le même ordre : construire, valider fonctionnellement, attaquer, corriger, puis prouver. Valider avant d'attaquer évite un piège fréquent : confondre une panne avec une faiblesse de sécurité. Si le scénario légitime ne fonctionne pas, un refus ne prouve rien. Chaque étape laisse une trace versionnée.",
          "README.md, docs/phase1-validation.md, docs/phase5-validation.md")


def slide_05(prs):
    slide = content_slide(prs, 5)
    title(slide, "Le laboratoire tient dans un PC : Docker, une VM Kali, zéro matériel réel")
    box(slide, 0.55, 1.55, 8.4, 4.85, WHITE, NAVY, "", line_w=2.0)
    add_text(slide, 0.7, 1.62, 4.0, 0.35, "PC Windows 11", size=20, color=NAVY, bold=True)
    box(slide, 0.85, 2.0, 5.3, 3.9, LIGHT_TEAL, TEAL, "", line_w=1.5)
    add_text(slide, 0.95, 2.05, 4.5, 0.3, "Docker Desktop / WSL2", size=16, color=TEAL_DARK, bold=True)
    box(slide, 1.1, 2.45, 2.5, 1.05, NAVY, None, "Broker Mosquitto 2.0.22", size=18, color=WHITE, bold=True)
    box(slide, 1.05, 4.0, 1.75, 0.85, WHITE, TEAL, "ESP32 simulé", size=16, color=DARK, rounded=True)
    box(slide, 3.2, 4.0, 1.9, 0.85, WHITE, TEAL, "Abonné Python", size=16, color=DARK, rounded=True)
    arrow(slide, 1.9, 4.0, 2.1, 3.5, TEAL, 2.0)
    arrow(slide, 4.15, 4.0, 3.3, 3.5, TEAL, 2.0)
    box(slide, 6.55, 2.0, 2.1, 3.9, LIGHT_RED, RED, "", line_w=1.5)
    add_text(slide, 6.6, 2.05, 2.0, 0.7, "Kali Linux VM\n192.168.56.101", size=16,
             color=RED_DARK, bold=True, align=PP_ALIGN.CENTER)
    arrow(slide, 6.55, 3.05, 3.65, 3.05, RED, 2.0, MSO_LINE_DASH_STYLE.DASH)
    add_text(slide, 4.45, 2.75, 1.95, 0.28, "host-only", size=14, color=RED_DARK,
             bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 0.7, 5.95, 8.1, 0.3, "Réseau host-only 192.168.56.0/24", size=14,
             color=AMBER_DARK, bold=True)
    tools = ["Mosquitto 2.0.22", "Python 3.12 + paho 2.2.0", "Nmap 7.991",
             "Wireshark 4.6.9", "OpenSSL 3.5.9"]
    for i, tool in enumerate(tools):
        box(slide, 9.25, 1.6 + i * 0.82, 3.5, 0.68, WHITE, LINE, tool, size=16,
            color=DARK, rounded=True)
    add_text(slide, 0.55, 6.45, 12.2, 0.35,
             "Aucun ESP32 ni Raspberry Pi physique : tout est simulé ou conteneurisé.",
             size=18, color=AMBER_DARK, bold=True)
    notes(slide,
          "Le laboratoire est volontairement modeste. Tout tient sur un PC Windows 11 avec Docker Desktop et WSL2. Le broker Mosquitto 2.0.22 tourne dans un conteneur. L'ESP32 est simulé par un script Python qui publie des valeurs reproductibles grâce à une graine fixe. Le Raspberry Pi est représenté par un conteneur, pas par du matériel ARM. Une machine virtuelle Kali, dans VirtualBox, sert de poste d'attaque sur un réseau host-only. Nmap, Wireshark, les clients Mosquitto et OpenSSL complètent la boîte à outils.",
          "docs/phase1-validation.md, docs/phase3-audit-results.md, docs/phase5-validation.md")


def slide_06(prs):
    slide = content_slide(prs, 6)
    title(slide, "26 commits, six phases : une histoire traçable")
    arrow(slide, 0.8, 3.45, 9.05, 3.45, NAVY, 2.5)
    arrow(slide, 9.05, 3.45, 12.2, 3.45, AMBER, 2.5, MSO_LINE_DASH_STYLE.DASH)
    phases = [("Phase 0", "1 commit", False), ("Phase 1", "5 commits", False),
              ("Phase 2", "4 commits", False), ("Phase 3", "4 commits", False),
              ("Phase 4", "9 commits", False), ("Phase 5", "3 commits", False),
              ("Phase 6", "à venir", True), ("Phase 7", "à venir", True)]
    x0, step = 1.0, 1.55
    for i, (name, sub, upcoming) in enumerate(phases):
        x = x0 + i * step
        fill = LIGHT_AMBER if upcoming else TEAL
        col = AMBER_DARK if upcoming else WHITE
        ln = AMBER if upcoming else TEAL
        box(slide, x - 0.27, 3.18, 0.55, 0.55, fill, ln,
            str(i), size=14, color=col, bold=True, rounded=True,
            dash=MSO_LINE_DASH_STYLE.DASH if upcoming else None)
        add_text(slide, x - 0.7, 2.5, 1.4, 0.35, name, size=18,
                 color=AMBER_DARK if upcoming else NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, x - 0.7, 3.85, 1.4, 0.3, sub, size=16,
                 color=AMBER_DARK if upcoming else GRAY, align=PP_ALIGN.CENTER)
    add_text(slide, 0.55, 5.6, 12.2, 0.5,
             "Tout est daté du 2026-11-08 ; les preuves sont versionnées.",
             size=20, color=GRAY, align=PP_ALIGN.CENTER)
    notes(slide,
          "Ce dépôt raconte l'histoire en vingt-six commits, tous datés du huit novembre deux mille vingt-six. La phase zéro pose la structure. La phase un construit et valide la référence en cinq commits. La phase deux ajoute la configuration vulnérable en quatre commits. La phase trois produit les preuves d'audit en quatre commits. La phase quatre, la plus dense, applique les contre-mesures en neuf commits : PKI, TLS, TLS mutuel, ACL, durcissement, segmentation. La phase cinq valide le résultat en trois commits. Les phases six et sept n'ont aucun commit : elles restent à faire.",
          "git log --oneline")


def slide_07(prs):
    slide = content_slide(prs, 7)
    title(slide, "La référence prouve que le scénario fonctionne : 30/30, 100 %")
    box(slide, 0.8, 2.55, 1.9, 1.0, LIGHT_TEAL, TEAL, "ESP32 simulé", size=18, color=DARK, rounded=True)
    box(slide, 3.3, 2.35, 2.2, 1.4, NAVY, None, "Broker\n1883", size=22, color=WHITE, bold=True)
    box(slide, 6.0, 2.55, 1.9, 1.0, LIGHT_TEAL, TEAL, "Abonné", size=18, color=DARK, rounded=True)
    arrow(slide, 2.7, 3.0, 3.3, 3.0, TEAL, 2.0)
    arrow(slide, 5.5, 3.0, 6.0, 3.0, TEAL, 2.0)
    add_text(slide, 2.55, 2.2, 1.0, 0.3, "publish", size=14, color=TEAL_DARK, bold=True)
    add_text(slide, 5.45, 2.2, 1.0, 0.3, "subscribe", size=14, color=TEAL_DARK, bold=True)
    add_text(slide, 0.55, 4.2, 7.4, 0.35, "iot/esp32-01/temperature · iot/esp32-01/humidity",
             size=14, color=GRAY, align=PP_ALIGN.CENTER)
    stats = [("30/30", "messages par métrique", TEAL_DARK),
             ("100 %", "taux de réception", GREEN_DARK),
             ("0", "message invalide", NAVY)]
    for i, (big, lab, col) in enumerate(stats):
        add_text(slide, 8.55, 1.55 + i * 1.55, 4.3, 0.8, big, size=44, color=col, bold=True)
        add_text(slide, 8.55, 2.25 + i * 1.55, 4.3, 0.35, lab, size=18, color=GRAY)
    add_text(slide, 0.55, 5.95, 12.2, 0.4, "2 runs identiques, même graine, mêmes valeurs.",
             size=20, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 1)
    notes(slide,
          "La phase un répond à une question simple : le scénario fonctionne-t-il avant qu'on parle de sécurité ? Un objet simulé publie deux topics, température et humidité, pendant trente cycles. Un abonné écoute les filtres correspondants et calcule le taux de réception. Résultat : trente messages sur trente par métrique, cent pour cent, zéro message invalide. Deux exécutions avec la même graine donnent exactement les mêmes valeurs. C'est la ligne de base. Sans elle, impossible de dire si un échec ultérieur vient de la sécurité ou d'un bug.",
          "docs/phase1-validation.md, evidence/phase1-reference/subscriber-run1.log, subscriber-run2.log")

def slide_08(prs):
    slide = content_slide(prs, 8)
    title(slide, "La version vulnérable ajoute le WebSocket, l'anonymat et admin/admin")
    box(slide, 0.55, 1.6, 5.9, 4.25, WHITE, TEAL, "", line_w=2.0, rounded=True)
    box(slide, 0.55, 1.6, 5.9, 0.7, TEAL, None, "Référence", size=22, color=WHITE, bold=True, rounded=True)
    add_lines(slide, 0.8, 2.55, 5.4, 3.0, ["1883 seulement", "Anonyme", "1 réseau", "ACL non testée"],
              size=20, gap=12)
    box(slide, 6.85, 1.6, 5.9, 4.25, WHITE, RED, "", line_w=2.0, rounded=True)
    box(slide, 6.85, 1.6, 5.9, 0.7, RED, None, "Vulnérable", size=22, color=WHITE, bold=True, rounded=True)
    add_lines(slide, 7.1, 2.55, 5.4, 3.0,
              ["1883 + WebSocket 9001", "Anonyme + admin/admin", "ACL readwrite #", "1 seul réseau"],
              size=20, gap=12)
    add_text(slide, 0.55, 6.05, 12.2, 0.4, "Même code client, configuration changée.",
             size=20, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 2)
    notes(slide,
          "La phase deux construit volontairement une architecture faible. Par rapport à la référence, le broker expose un second service, WebSocket sur le port neuf mille un, inutile ici. L'accès anonyme reste activé et un compte de test admin/admin est ajouté. L'ACL autorise tout le monde à lire et écrire sur le motif dièse, c'est-à-dire tous les topics. Le tout reste sur un seul réseau Docker. Le code client ne change pas : seule la configuration change. La vulnérabilité n'est pas dans l'objet, elle est dans les choix d'exploitation.",
          "vulnerable/docker-compose.yml, vulnerable/mosquitto/config/mosquitto.conf, vulnerable/mosquitto/config/acl.conf")


def slide_09(prs):
    slide = content_slide(prs, 9)
    title(slide, "Dix faiblesses nommées W1 à W10, pas une intuition")
    rows = [
        ["ID", "Faiblesse observée"],
        ["W1", "MQTT en clair, aucun TLS"],
        ["W2–W3", "Anonyme + compte admin/admin"],
        ["W4, W7", "ACL # + $SYS lisible"],
        ["W5, W9", "WebSocket 9001 + version divulguée"],
        ["W6", "Fichiers de config world-readable"],
        ["W8", "Aucune segmentation réseau"],
        ["W10", "Télémétrie forgeable, aucune intégrité"],
    ]
    fills = [None, WHITE, LIGHT_RED, WHITE, LIGHT_RED, WHITE, LIGHT_RED, WHITE]
    table(slide, 0.55, 1.55, 12.23, 4.7, rows, [1.8, 10.43], header_fill=RED,
          row_fills=fills, cell_colors={(r, 0): RED_DARK for r in range(1, 8)})
    phase_strip(slide, 2)
    notes(slide,
          "L'inventaire formalise les faiblesses avant l'attaque. W1, l'absence de TLS. W2 et W3, l'anonymat et le compte admin/admin. W4 et W7, l'ACL trop permissive et les topics système lisibles. W5 et W9, le WebSocket inutile et la version du broker divulguée. W6, les fichiers de configuration lisibles par tous. W8, l'absence de segmentation. W10, l'absence d'authenticité des messages. Nommer chaque faiblesse évite les affirmations vagues et permet de vérifier, une par une, que chaque contre-mesure répond à un problème identifié.",
          "docs/phase2-weakness-inventory.md, docs/phase3-audit-results.md")


def slide_10(prs):
    slide = content_slide(prs, 10)
    title(slide, "En quelques commandes, l'attaquant voit deux ports, un mot de passe et une télémétrie")
    cards = [("2 / 65 535", "ports TCP ouverts", 0.55), ("admin/admin", "en clair, frame 87", 4.62),
             ("seq=999", "télémétrie forgée acceptée", 8.69)]
    for big, lab, x in cards:
        box(slide, x, 1.7, 3.94, 3.3, LIGHT_RED, RED, "", line_w=2.0, rounded=True)
        add_text(slide, x + 0.2, 2.95, 3.54, 0.75, big, size=36 if big == "admin/admin" else 40,
                 color=RED_DARK, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, x + 0.2, 3.85, 3.54, 0.8, lab, size=20, color=DARK,
                 align=PP_ALIGN.CENTER)
    for cx in [2.52, 6.59, 10.66]:
        for d in [0.85, 0.55, 0.25]:
            o = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(2.15 - d / 2),
                                       Inches(d), Inches(d))
            style_shape(o, None, RED, 1.5)
    box(slide, 0.55, 5.35, 12.23, 0.75, LIGHT_AMBER, AMBER,
        "Aucune compétence avancée : Nmap, Wireshark, mosquitto_pub.",
        size=20, color=AMBER_DARK, bold=True, rounded=True)
    phase_strip(slide, 3)
    notes(slide,
          "Voici la diapositive que je veux que le jury retienne. En quelques commandes, sans compétence avancée, un attaquant obtient trois choses. Un scan Nmap montre deux ports ouverts sur soixante-cinq mille cinq cent trente-cinq : MQTT et WebSocket. Une capture Wireshark montre le couple admin/admin en clair dans le paquet de connexion. Et un simple client Mosquitto peut publier une télémétrie forgée, ici une séquence neuf cent quatre-vingt-dix-neuf à quatre-vingt-dix-neuf virgule neuf degrés, acceptée comme valide. Aucune exploitation sophistiquée, aucun malware : juste les outils normaux d'un auditeur.",
          "evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap, mqtt-summary.txt, spoof-test.csv")


def slide_11(prs):
    slide = content_slide(prs, 11)
    title(slide, "Wireshark affiche admin/admin en clair, sans effort")
    pic = slide.shapes.add_picture(str(ASSETS / "wireshark-credentials.png"), Inches(0.55),
                                   Inches(1.6), width=Inches(7.4), height=Inches(3.79))
    box(slide, 0.55, 1.6, 7.4, 3.79, None, RED, "", line_w=2.0)
    box(slide, 8.2, 2.15, 4.4, 1.1, RED, None, "admin / admin", size=26, color=WHITE,
        bold=True, rounded=True)
    arrow(slide, 8.2, 2.7, 7.85, 3.05, RED, 2.5)
    add_lines(slide, 8.2, 3.55, 4.5, 2.2, ["Paquet Connect, frame 87", "Mot de passe en clair",
              "TLS = enveloppe scellée"], size=18, gap=10)
    add_text(slide, 0.55, 5.6, 7.4, 0.35, "Capture host-only, 2026-11-08.", size=18, color=GRAY)
    phase_strip(slide, 3)
    notes(slide,
          "Cette capture Wireshark a été prise sur l'interface host-only, côté Kali. Elle montre le paquet de connexion MQTT, la frame quatre-vingt-sept. On y lit le nom d'utilisateur et le mot de passe en clair : admin et admin. L'analogie est simple : sans TLS, le message circule comme une carte postale. Tout le monde peut la lire. TLS, c'est l'enveloppe scellée : le contenu reste lisible par le destinataire, mais pas par un observateur. Ici, l'attaquant n'a même pas besoin de casser quoi que ce soit : les identifiants sont offerts.",
          "evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png, mqtt-summary.txt")


def slide_12(prs):
    slide = content_slide(prs, 12)
    title(slide, "Une télémétrie forgée est acceptée comme vraie")
    slide.shapes.add_picture(str(ASSETS / "wireshark-tcp-stream.png"), Inches(0.55),
                             Inches(1.6), width=Inches(6.6), height=Inches(4.23))
    box(slide, 0.55, 1.6, 6.6, 4.23, None, RED, "", line_w=2.0)
    box(slide, 7.5, 1.8, 5.2, 1.5, LIGHT_RED, RED, "", line_w=2.0, rounded=True)
    add_text(slide, 7.7, 1.9, 4.8, 0.6, "seq=999 · 99,9 °C", size=28, color=RED_DARK, bold=True)
    add_text(slide, 7.7, 2.55, 4.8, 0.4, "accepté comme valide", size=18, color=DARK)
    arrow(slide, 7.5, 2.55, 7.15, 3.1, RED, 2.5)
    add_lines(slide, 7.5, 3.6, 5.2, 2.2, ["0 message invalide", "Aucune signature applicative",
              "Écriture sur le topic d'un autre"], size=18, gap=10)
    phase_strip(slide, 3)
    notes(slide,
          "La capture suivante montre le flux TCP reconstitué. On y voit les topics et les charges utiles JSON en clair. Mais le plus intéressant est le test de forge : un client publie sur le topic d'ESP32-01 une séquence quatre-vingt-dix-neuf, avec une valeur de quatre-vingt-dix-neuf virgule neuf. L'abonné l'accepte, zéro message invalide. Autrement dit, le broker ne vérifie pas qui écrit, et le message ne porte aucune signature applicative. Un attaquant peut donc injecter de fausses mesures, par exemple pour masquer une surchauffe ou déclencher une action.",
          "evidence/phase3-audit-vulnerable/wireshark-follow-tcp-stream-clear.png, spoof-test.csv")


def slide_13(prs):
    slide = content_slide(prs, 13)
    title(slide, "La matrice d'accès confirme : tout le monde peut tout lire et écrire")
    rows = [
        ["Test", "Résultat"],
        ["T1 — anonyme, son topic", "REÇU"],
        ["T2 — anonyme, autre objet", "REÇU"],
        ["T3 — mauvais mot de passe", "REFUSÉ"],
        ["T4 — admin/admin", "REÇU"],
        ["T5 — namespace étranger", "REÇU"],
        ["T6 — $SYS anonyme", "LISIBLE"],
    ]
    colors = {(r, 1): (GREEN_DARK if rows[r][1] == "REFUSÉ" else RED_DARK) for r in range(1, 7)}
    fills = [None, WHITE, LIGHT_RED, WHITE, LIGHT_RED, WHITE, LIGHT_RED]
    table(slide, 0.55, 1.55, 12.23, 4.6, rows, [7.2, 5.03], header_fill=RED,
          row_fills=fills, cell_colors=colors)
    add_text(slide, 0.55, 6.3, 12.2, 0.35, "Un seul refus : le mauvais mot de passe.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 3)
    notes(slide,
          "La matrice d'accès résume les tests menés depuis Kali. T1 : un client anonyme publie sur son propre topic, reçu. T2 : il publie sur le topic d'un autre objet, reçu aussi. T3 : avec un mauvais mot de passe, refusé, c'est le seul refus. T4 : admin/admin fonctionne. T5 : un namespace totalement étranger est accepté. T6 : les topics système sont lisibles et révèlent la version du broker. Autrement dit, l'architecture ne contrôle ni qui se connecte, ni ce que chacun peut lire ou écrire.",
          "evidence/phase3-audit-vulnerable/kali/08-access-tests.txt")


def slide_14(prs):
    slide = content_slide(prs, 14)
    title(slide, "TLS scelle le canal, le TLS mutuel vérifie le badge des deux côtés")
    box(slide, 0.55, 1.55, 1.8, 0.5, LIGHT_TEAL, TEAL, "Client", size=18, color=TEAL_DARK, bold=True, rounded=True)
    box(slide, 3.9, 1.55, 1.8, 0.5, NAVY, None, "Broker", size=18, color=WHITE, bold=True, rounded=True)
    box(slide, 1.44, 2.1, 0.03, 3.55, LINE, None, "")
    box(slide, 4.79, 2.1, 0.03, 3.55, LINE, None, "")
    steps = [(2.45, "right", "ClientHello"), (2.9, "left", "ServerHello + certificat"),
             (3.35, "left", "Chaîne + nom vérifiés"), (3.8, "right", "Certificat client (mTLS)"),
             (4.25, "left", "Badge vérifié"), (4.95, "both", "Canal TLS 1.3")]
    for y, direction, lab in steps:
        if direction == "right":
            arrow(slide, 1.5, y, 4.75, y, TEAL, 2.0)
        elif direction == "left":
            arrow(slide, 4.75, y, 1.5, y, TEAL, 2.0)
        else:
            arrow(slide, 1.5, y, 4.75, y, GREEN, 2.5, both=True)
        add_text(slide, 1.55, y - 0.27, 3.15, 0.24, lab, size=14, color=DARK,
                 align=PP_ALIGN.CENTER)
    box(slide, 9.0, 1.75, 3.0, 0.8, NAVY, None, "CA racine IoT Lab", size=18, color=WHITE, bold=True, rounded=True)
    multi_box(slide, 8.0, 3.2, 2.0, 0.95, LIGHT_GREEN, GREEN,
              [("Serveur", 16, GREEN_DARK, True), ("mosquitto-lab", 14, DARK, False)], rounded=True)
    multi_box(slide, 10.2, 3.2, 2.1, 0.95, LIGHT_GREEN, GREEN,
              [("3 clients", 16, GREEN_DARK, True), ("esp32-01 · dashboard · admin", 12, DARK, False)], rounded=True)
    arrow(slide, 10.5, 2.55, 9.0, 3.2, GREEN, 1.5)
    arrow(slide, 10.5, 2.55, 11.25, 3.2, GREEN, 1.5)
    add_text(slide, 8.0, 2.65, 2.0, 0.3, "SAN + serverAuth", size=14, color=GREEN_DARK, bold=True)
    add_text(slide, 10.2, 2.65, 2.1, 0.3, "clientAuth", size=14, color=GREEN_DARK, bold=True)
    add_text(slide, 8.0, 4.45, 4.3, 0.35, "EC P-256 · validité 1 an", size=14, color=GRAY)
    phase_strip(slide, 4)
    notes(slide,
          "Passons aux contre-mesures. TLS scelle le canal : le client vérifie le certificat du serveur, la chaîne et le nom. C'est l'enveloppe scellée. Le TLS mutuel ajoute l'étape inverse : le broker exige un certificat client et vérifie le badge. L'identité n'est plus un mot de passe, c'est le nom porté par le certificat. La PKI joue le rôle de la préfecture : une autorité racine délivre les cartes d'identité. Ici, la CA signe le certificat serveur mosquitto-lab et les certificats clients esp32-01, dashboard et admin.",
          "docs/phase4-countermeasures.md, secure/mosquitto/config/mosquitto.conf, secure/pki/gen-ca-server.ps1, secure/pki/gen-clients.ps1")

def slide_15(prs):
    slide = content_slide(prs, 15)
    title(slide, "Les ACL transforment un hall ouvert en étages réservés")
    rows = [
        ["Identité", "T° 01", "Humidité 01", "T° tous", "Humidité tous", "Commandes", "$SYS"],
        ["esp32-01", "écrit", "écrit", "—", "—", "lit", "—"],
        ["dashboard", "—", "—", "lit", "lit", "—", "—"],
        ["admin", "—", "—", "—", "—", "écrit", "—"],
    ]
    colors = {}
    for r in range(1, 4):
        for c in range(1, 7):
            colors[(r, c)] = GREEN_DARK if rows[r][c] in ("écrit", "lit") else GRAY
    table(slide, 0.55, 1.65, 12.23, 3.3, rows,
          [2.0, 1.75, 1.95, 1.55, 1.75, 1.7, 1.53], header_fill=NAVY,
          header_size=16, row_fills=[None, WHITE, WHITE, WHITE], cell_colors=colors)
    box(slide, 0.55, 5.2, 0.28, 0.28, GREEN, None, "")
    add_text(slide, 0.95, 5.14, 2.5, 0.35, "autorisé", size=18, color=GREEN_DARK, bold=True)
    box(slide, 3.3, 5.2, 0.28, 0.28, LIGHT_GRAY, LINE, "")
    add_text(slide, 3.7, 5.14, 3.5, 0.35, "aucun droit", size=18, color=GRAY, bold=True)
    add_text(slide, 0.55, 5.7, 12.2, 0.4, "Tout ce qui n'est pas listé est refusé.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 4)
    notes(slide,
          "La deuxième contre-mesure est l'ACL, la liste d'invités par étage. Chaque identité a des droits précis. ESP32-01 peut écrire ses deux topics de télémétrie et lire son topic de commande. Dashboard peut lire toutes les températures et humidités, mais rien écrire. Admin peut seulement écrire des commandes. Tout ce qui n'est pas listé est refusé. Sur sept publications, quatre sont refusées, dont l'écriture sur le topic d'un autre objet et l'usurpation du rôle d'admin. On passe d'un hall ouvert à des étages réservés.",
          "secure/mosquitto/config/acl.conf, evidence/phase4-secure-build/acl-hardened.txt")


def slide_16(prs):
    slide = content_slide(prs, 16)
    title(slide, "Trois réseaux séparés empêchent un objet compromis de tout atteindre")
    box(slide, 0.7, 2.1, 2.7, 2.6, LIGHT_TEAL, TEAL, "", line_w=1.5, rounded=True)
    add_text(slide, 0.8, 2.15, 2.5, 0.3, "lab-devices", size=18, color=TEAL_DARK, bold=True)
    add_text(slide, 0.8, 2.45, 2.5, 0.25, "interne", size=14, color=GRAY)
    box(slide, 1.35, 3.15, 1.4, 0.75, WHITE, TEAL, "ESP32-01", size=16, color=DARK, rounded=True)
    box(slide, 4.8, 1.65, 2.7, 3.6, NAVY, None, "", rounded=True)
    add_text(slide, 4.9, 2.35, 2.5, 0.6, "Broker 8883", size=24, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(slide, 4.9, 2.95, 2.5, 0.4, "TLS mutuel", size=18, color=TEAL,
             align=PP_ALIGN.CENTER)
    box(slide, 8.9, 2.1, 2.7, 2.6, LIGHT_TEAL, TEAL, "", line_w=1.5, rounded=True)
    add_text(slide, 9.0, 2.15, 2.5, 0.3, "lab-apps", size=18, color=TEAL_DARK, bold=True)
    add_text(slide, 9.0, 2.45, 2.5, 0.25, "interne", size=14, color=GRAY)
    box(slide, 9.55, 3.15, 1.4, 0.75, WHITE, TEAL, "dashboard", size=16, color=DARK, rounded=True)
    box(slide, 4.8, 5.45, 2.7, 0.75, LIGHT_AMBER, AMBER, "lab-edge · port 8883 publié",
        size=16, color=AMBER_DARK, bold=True, rounded=True)
    arrow(slide, 3.4, 3.4, 4.8, 3.4, GREEN, 2.0)
    arrow(slide, 8.9, 3.4, 7.5, 3.4, GREEN, 2.0)
    arrow(slide, 6.15, 5.25, 6.15, 5.45, AMBER, 2.0)
    add_text(slide, 3.55, 3.05, 1.2, 0.28, "TCP/8883", size=14, color=GREEN_DARK, bold=True)
    add_text(slide, 7.65, 3.05, 1.2, 0.28, "TCP/8883", size=14, color=GREEN_DARK, bold=True)
    add_text(slide, 0.8, 4.95, 2.5, 0.3, "Internet bloqué", size=14, color=RED_DARK, bold=True)
    add_text(slide, 9.0, 4.95, 2.5, 0.3, "Internet bloqué", size=14, color=RED_DARK, bold=True)
    add_text(slide, 0.55, 6.3, 12.2, 0.3, "Docker bridge ≠ VLAN 802.1Q : la transposition est décrite, pas testée.",
             size=18, color=AMBER_DARK, bold=True, align=PP_ALIGN.CENTER)
    phase_strip(slide, 4)
    notes(slide,
          "La troisième contre-mesure est la segmentation. Le laboratoire utilise trois réseaux Docker. Lab-devices isole les objets, lab-apps isole les applications, et lab-edge porte le port publié. Le broker est le seul à appartenir aux trois. Les tests d'isolation le confirment : un conteneur devices atteint le broker, mais pas Internet, pas le port publié de l'hôte, et pas le conteneur applicatif. C'est l'analogie des bâtiments séparés. Attention : un réseau Docker n'est pas un VLAN 802.1Q. La transposition physique est décrite, mais elle n'est pas testée ici.",
          "secure/docker-compose.yml, docs/phase4-network-isolation.md, evidence/phase4-secure-build/isolation-tests.txt")


def slide_17(prs):
    slide = content_slide(prs, 17)
    title(slide, "Le conteneur durci retire tout ce qui n'est pas nécessaire")
    shp = slide.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(1.0), Inches(1.65), Inches(3.8), Inches(4.5))
    style_shape(shp, LIGHT_GREEN, GREEN, 2.0)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, (txt, sz, col, bold) in enumerate([("Broker", 30, GREEN_DARK, True), ("durci", 20, DARK, False)]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = txt
        r.font.name = "Segoe UI"
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = col
    chips = ["Image épinglée : 2.0.22", "Utilisateur non-root : 1883", "Système de fichiers read-only",
             "cap_drop: ALL", "no-new-privileges", "Limites : 100 PID, 128 Mo"]
    for i, chip in enumerate(chips):
        box(slide, 5.3, 1.75 + i * 0.76, 7.4, 0.62, LIGHT_GREEN, GREEN, chip, size=18,
            color=GREEN_DARK, bold=True, rounded=True)
    add_text(slide, 0.55, 6.35, 12.2, 0.3, "Fichiers de config en 0600, propriétaire 1883.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 4)
    notes(slide,
          "Le durcissement du conteneur complète le dispositif. L'image est épinglée en version 2.0.22 pour éviter les surprises. Le broker tourne avec l'utilisateur 1883, pas root. Le système de fichiers est en lecture seule, les capacités sont toutes retirées, et no-new-privileges empêche une élévation. Des limites de cent processus et cent vingt-huit mégaoctets bornent l'impact d'un déni de service. Les fichiers de configuration sont copiés dans un volume avec des permissions 0600 et le bon propriétaire.",
          "secure/docker-compose.yml, secure/provision.ps1, docs/phase4-countermeasures.md")


def slide_18(prs):
    slide = content_slide(prs, 18)
    title(slide, "La version sécurisée réussit le test légitime : 60/60, 100 %")
    chart(slide, 0.55, 1.55, 8.0, 4.7, ["Température", "Humidité"],
          [("Référence", [30, 30]), ("Sécurisé", [30, 30])], [TEAL, GREEN], ymax=36)
    stats = [("60 OK", "0 non confirmé"), ("30/30", "par métrique"), ("2 runs", "identiques")]
    for i, (big, lab) in enumerate(stats):
        multi_box(slide, 8.9, 1.7 + i * 1.45, 3.9, 1.25, WHITE, LINE,
                  [(big, 30, GREEN_DARK, True), (lab, 18, GRAY, False)], rounded=True)
    add_text(slide, 0.55, 6.3, 12.2, 0.3, "Séries identiques à la référence : 61 lignes CSV par run.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 5)
    notes(slide,
          "La phase cinq vérifie d'abord que la sécurité ne casse pas l'usage légitime. Les clients munis de leurs certificats se connectent, le CN du certificat devient l'identité, et les publications sont confirmées. Deux exécutions de trente cycles, deux topics, soit soixante messages par exécution : soixante OK, zéro non confirmé. L'abonné reçoit trente sur trente par métrique, cent pour cent, zéro invalide. Les séries sont identiques à la référence. On n'a pas seulement bloqué des attaques, on a conservé le fonctionnement.",
          "docs/phase5-validation.md, evidence/phase5-validation-secure/subscriber-run1.log, run1.csv")


def slide_19(prs):
    slide = content_slide(prs, 19)
    title(slide, "Huit tentatives non autorisées, huit refus")
    chart(slide, 0.55, 1.55, 7.2, 4.7, ["Contrôle C1", "N1–N8"],
          [("Accepté", [1, 0]), ("Refusé / nié", [0, 8])], [TEAL, GREEN], ymax=9)
    items = ["N1 sans certificat", "N2 anonyme", "N3 auto-signé", "N4 CA pirate",
             "N5 clair sur 8883", "N6 expiré", "N7 mauvais usage", "N8 usurpation"]
    for i, item in enumerate(items):
        y = 1.7 + i * 0.5
        box(slide, 8.1, y + 0.04, 0.28, 0.28, GREEN, None, "", rounded=True)
        add_text(slide, 8.13, y + 0.03, 0.22, 0.22, "OK", size=10, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, bold=True)
        add_text(slide, 8.55, y - 0.02, 4.2, 0.35, item, size=18, color=DARK)
    add_text(slide, 0.55, 6.3, 12.2, 0.3, "Tous refusés ou droits niés.", size=18,
             color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 5)
    notes(slide,
          "Les tests négatifs vérifient l'inverse : ce qui doit être refusé l'est-il vraiment ? Le contrôle C1, avec un certificat légitime, est accepté. Les huit tentatives non autorisées sont refusées ou voient leurs droits niés. N1, aucun certificat. N2, anonyme. N3, un certificat auto-signé qui prétend être esp32-01. N4, un certificat signé par une fausse autorité. N5, du MQTT en clair sur le port TLS. N6, un certificat expiré. N7, le certificat serveur réutilisé comme certificat client. N8, des identifiants admin usurpés.",
          "evidence/phase5-validation-secure/negative-windows.txt, kali/03-negative-kali.txt")


def slide_20(prs):
    slide = content_slide(prs, 20)
    title(slide, "Nuance : un abonnement interdit est acquitté, mais rien n'est livré")
    box(slide, 0.55, 1.55, 1.8, 0.5, LIGHT_TEAL, TEAL, "dashboard", size=18, color=TEAL_DARK, bold=True, rounded=True)
    box(slide, 3.9, 1.55, 1.8, 0.5, NAVY, None, "broker", size=18, color=WHITE, bold=True, rounded=True)
    box(slide, 1.44, 2.1, 0.03, 3.5, LINE, None, "")
    box(slide, 4.79, 2.1, 0.03, 3.5, LINE, None, "")
    arrow(slide, 1.5, 2.55, 4.75, 2.55, TEAL, 2.0)
    add_text(slide, 1.55, 2.28, 3.15, 0.24, "SUBSCRIBE #", size=14, color=DARK, align=PP_ALIGN.CENTER)
    arrow(slide, 4.75, 3.15, 1.5, 3.15, AMBER, 2.0)
    add_text(slide, 1.55, 2.88, 3.15, 0.24, "SUBACK : accordé", size=14, color=AMBER_DARK, bold=True,
             align=PP_ALIGN.CENTER)
    box(slide, 4.15, 3.55, 2.7, 0.45, LIGHT_GREEN, GREEN, "ACL filtre à la livraison", size=13,
        color=GREEN_DARK, bold=True, rounded=True)
    arrow(slide, 4.75, 4.25, 1.5, 4.25, RED, 2.0, MSO_LINE_DASH_STYLE.DASH)
    add_text(slide, 1.55, 3.98, 3.15, 0.24, "aucun message livré", size=14, color=RED_DARK, bold=True,
             align=PP_ALIGN.CENTER)
    multi_box(slide, 7.8, 1.7, 5.0, 3.8, LIGHT_AMBER, AMBER, [
        ("R1–R7 : 7/7 conformes", 24, AMBER_DARK, True),
        ("0 message $SYS livré", 20, DARK, False),
        ("La restriction s'applique à la livraison", 18, DARK, False),
        ("Pas un refus explicite", 18, AMBER_DARK, True),
    ], rounded=True)
    add_text(slide, 0.55, 5.8, 12.2, 0.3, "Comportement à documenter, pas à masquer.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, 5)
    notes(slide,
          "Une nuance importante, et c'est la vraie leçon de terrain. Quand dashboard s'abonne à un filtre interdit, le broker répond quand même par un accusé de réception, un SUBACK accordé. On pourrait croire à un trou. En réalité, l'ACL s'applique à la livraison : aucun message interdit n'arrive. Les tests R1 à R7 le confirment, et zéro message système n'est livré. Ce n'est pas un refus explicite, c'est un filtrage silencieux. Il faut donc le documenter, et ne pas conclure trop vite en lisant seulement l'accusé.",
          "docs/phase5-validation.md, evidence/phase4-secure-build/acl-read-hardened.txt")


def slide_21(prs):
    slide = content_slide(prs, 21)
    title(slide, "Avant/après : de 2 ports ouverts à 1, et huit refus côté sécurisé")
    chart(slide, 0.55, 1.7, 6.3, 4.2, ["Ports ouverts"],
          [("Avant", [2]), ("Après", [1])], [RED, GREEN], ymax=3,
          chart_title="Ports ouverts sur le périmètre testé (1883, 8883, 9001)")
    rows = [("Anonyme", "TLS mutuel"), ("ACL #", "ACL par identité"), ("1 réseau", "3 réseaux")]
    for i, (left, right) in enumerate(rows):
        y = 1.8 + i * 1.25
        add_text(slide, 7.2, y, 2.1, 0.4, left, size=20, color=RED_DARK, bold=True)
        arrow(slide, 9.25, y + 0.18, 9.9, y + 0.18, GREEN, 2.5)
        add_text(slide, 10.0, y, 2.7, 0.4, right, size=20, color=GREEN_DARK, bold=True)
    add_text(slide, 0.55, 6.15, 12.2, 0.35,
             "Scan complet après durcissement : phase 6, pas encore fait.",
             size=18, color=AMBER_DARK, bold=True, align=PP_ALIGN.CENTER)
    notes(slide,
          "Le comparatif avant/après tient en deux chiffres. Sur le périmètre testé, c'est-à-dire les ports 1883, 8883 et 9001, on passe de deux ports ouverts à un seul : 8883 en TLS. Les ports 1883 et 9001 ne répondent plus depuis Kali. Côté accès, on passe à huit tentatives non autorisées refusées ou niées. Attention : le scan complet de tous les ports après durcissement n'a pas encore été refait. C'est précisément l'objet de la phase six. Je ne présente donc pas le chiffre un comme un scan complet, mais comme le résultat observé sur le périmètre testé.",
          "evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap, evidence/phase5-validation-secure/kali/02-tls-params.nmap, negative-windows.txt")

def slide_22(prs):
    slide = content_slide(prs, 22)
    title(slide, "Quatre difficultés réelles ont rendu les preuves plus solides")
    items = [("Scans Nmap interrompus", "Scans étagés, --max-retries 1"),
             ("Horloge Kali décalée", "Horodatages à vérifier"),
             ("Permissions 0644", "Corrigées en 0600, uid 1883"),
             ("SUBACK accordé", "Livraison filtrée par l'ACL")]
    for i, (head, body) in enumerate(items):
        x = 0.55 + (i % 2) * 6.2
        y = 1.6 + (i // 2) * 2.25
        box(slide, x, y, 6.03, 2.05, WHITE, AMBER, "", line_w=2.0, rounded=True)
        box(slide, x + 0.25, y + 0.3, 0.6, 0.6, LIGHT_AMBER, AMBER, "", rounded=True)
        add_text(slide, x + 0.25, y + 0.3, 0.6, 0.6, "!", size=22, color=AMBER_DARK,
                 bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 1.0, y + 0.2, 4.8, 0.4, head, size=20, color=AMBER_DARK, bold=True)
        add_text(slide, x + 1.0, y + 0.75, 4.8, 0.8, body, size=18, color=DARK)
    add_text(slide, 0.55, 6.15, 12.2, 0.3, "Chaque incident est documenté dans le dépôt.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    notes(slide,
          "Quatre difficultés ont marqué le travail. D'abord, deux scans Nmap ont été interrompus, dont un scan de services sur trois ports qui a tourné quinze minutes sans sortie. Nous les avons gardés dans le dépôt et remplacés par des scans étagés, bornés, avec un maximum de tentatives. Ensuite, l'horloge de Kali était décalée d'environ une heure avant la synchronisation NTP. Puis les fichiers de configuration étaient lisibles par tous, avec les avertissements du broker ; ils sont passés en 0600. Enfin, la nuance du SUBACK accordé mais sans livraison. Chaque incident est documenté.",
          "docs/phase3-audit-results.md, docs/phase5-validation.md, evidence/phase3-audit-vulnerable/kali/INTERRUPTED-02-lab-ports.nmap, evidence/phase2-validation-vulnerable/broker.log")


def slide_23(prs):
    slide = content_slide(prs, 23)
    title(slide, "Les limites sont explicites : simulation, pas infrastructure industrielle")
    items = [("Pas de vrai ESP32 ni Raspberry Pi", "Script Python et conteneur"),
             ("Docker ≠ VLAN 802.1Q", "Pas de switch ni de pare-feu"),
             ("Pas de révocation", "Ni CRL ni OCSP"),
             ("Conteneurs de test en root", "À corriger en production")]
    for i, (head, body) in enumerate(items):
        x = 0.55 + (i % 2) * 6.2
        y = 1.6 + (i // 2) * 2.25
        box(slide, x, y, 6.03, 2.05, WHITE, AMBER, "", line_w=2.0, rounded=True)
        add_text(slide, x + 0.3, y + 0.25, 5.4, 0.7, head, size=20, color=AMBER_DARK, bold=True)
        add_text(slide, x + 0.3, y + 1.0, 5.4, 0.6, body, size=18, color=DARK)
    add_text(slide, 0.55, 6.15, 12.2, 0.3, "Ces limites cadrent ce qu'on peut conclure.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    notes(slide,
          "Je veux être explicite sur les limites. L'ESP32 n'est pas un vrai microcontrôleur : c'est un script Python. Le Raspberry Pi est un conteneur, pas du matériel ARM. Les réseaux Docker ne sont pas des VLAN 802.1Q : il n'y a ni switch, ni routage inter-VLAN, ni pare-feu stateful entre segments. La maquette ne met en œuvre aucune révocation de certificat, ni CRL ni OCSP ; un certificat volé reste valide jusqu'à expiration. Enfin, les conteneurs de test tournent en root, ce qui ne serait pas acceptable en production.",
          "docs/phase1-validation.md, docs/phase4-network-isolation.md, docs/phase4-countermeasures.md")


def slide_24(prs):
    slide = content_slide(prs, 24)
    title(slide, "Les phases 6 et 7 restent à faire : audit final et comparaison")
    cards = [("Phase 6 — Audit final", "Scan complet, bannière, TLS, tentatives Kali"),
             ("Phase 7 — Comparaison & rapport", "Tableau avant/après, synthèse, recommandations")]
    for i, (head, body) in enumerate(cards):
        x = 0.55 + i * 6.3
        box(slide, x, 1.7, 5.93, 3.2, LIGHT_AMBER, AMBER, "", line_w=2.0, rounded=True)
        add_text(slide, x + 0.3, 1.9, 5.3, 0.5, head, size=22, color=AMBER_DARK, bold=True)
        add_text(slide, x + 0.3, 2.55, 5.3, 0.9, body, size=18, color=DARK)
        box(slide, x + 0.3, 3.95, 3.2, 0.55, AMBER, None, "À VENIR — aucun résultat",
            size=16, color=WHITE, bold=True, rounded=True)
    add_text(slide, 0.55, 5.25, 12.2, 0.4, "Aucun résultat n'est annoncé avant d'être mesuré.",
             size=18, color=GRAY, align=PP_ALIGN.CENTER)
    phase_strip(slide, None)
    notes(slide,
          "Les phases six et sept ne sont pas faites. La phase six sera l'audit final de l'architecture sécurisée : scan complet des ports, analyse de la bannière et du handshake TLS, nouvelles tentatives depuis Kali, vérification de la non-divulgation de version. La phase sept sera la comparaison systématique et le rapport : tableau avant/après, synthèse des écarts, recommandations. Je ne donne aucun résultat pour ces phases, parce qu'aucun n'est mesuré à ce jour. Le dossier phase six ne contient qu'un fichier de garde, et le dossier results est vide.",
          "evidence/phase6-audit-secure/.gitkeep, results/, git log --oneline")


def slide_25(prs):
    slide = content_slide(prs, 25)
    title(slide, "Récapitulatif : une méthode reproductible, des preuves, des limites")
    items = [("Problème", "MQTT en clair", RED_DARK), ("Méthode", "Valider avant d'attaquer", TEAL_DARK),
             ("Vulnérable", "W1–W10", RED_DARK), ("Audit", "2 ports, admin/admin, forge", RED_DARK),
             ("Contre-mesures", "TLS, mTLS, ACL, réseaux", GREEN_DARK), ("Preuves", "100 % et 8 refus", GREEN_DARK)]
    for i, (head, body, col) in enumerate(items):
        x = 0.55 + (i % 3) * 4.1
        y = 1.6 + (i // 3) * 1.9
        multi_box(slide, x, y, 3.93, 1.65, WHITE, LINE,
                  [(head, 20, col, True), (body, 18, DARK, False)], rounded=True)
    box(slide, 0.55, 5.55, 12.23, 0.9, NAVY, None,
        "Construire, valider, attaquer, corriger, prouver.", size=24, color=WHITE, bold=True,
        rounded=True)
    notes(slide,
          "Pour récapituler. Le problème : un broker MQTT en clair expose la télémétrie et les identifiants. La méthode : trois architectures, validées avant d'être attaquées. La version vulnérable concentre dix faiblesses nommées. L'audit montre deux ports ouverts, admin/admin en clair et une télémétrie forgeable. Les contre-mesures combinent TLS mutuel, ACL par identité, segmentation et durcissement. Les preuves : cent pour cent de réception côté légitime, huit refus côté non autorisé, et une nuance d'abonnement documentée. La phrase à retenir : construire, valider, attaquer, corriger, prouver.",
          "docs/phase1-validation.md, docs/phase3-audit-results.md, docs/phase4-countermeasures.md, docs/phase5-validation.md")


def slide_26(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    box(slide, 0, 0, 0.18, 7.5, TEAL)
    add_text(slide, 1.0, 2.3, 11.2, 1.0, "Merci.", size=60, color=WHITE, bold=True)
    add_text(slide, 1.0, 3.45, 11.2, 0.7, "Place aux questions.", size=32, color=TEAL, bold=True)
    add_text(slide, 1.0, 4.65, 11.2, 0.4, "IoT Security Lab · 2026", size=18, color=GRAY)


def slide_a1(prs):
    slide = content_slide(prs, 27)
    title(slide, "Annexe — Arborescence du dépôt")
    tree = ("iot-security-lab/\n"
            "├─ reference/   broker 1883 (phase 1)\n"
            "├─ vulnerable/  broker 1883 + 9001 (phase 2)\n"
            "├─ secure/      TLS 8883, PKI, ACL (phase 4)\n"
            "├─ src/         publisher.py, subscriber.py\n"
            "├─ audit/       scripts de test\n"
            "├─ evidence/    logs, CSV, Nmap, captures\n"
            "├─ docs/        synthèses et diagrammes\n"
            "├─ results/     vide (phase 7)\n"
            "└─ presentation/ ce support et son audit")
    box(slide, 0.7, 1.55, 11.9, 4.7, WHITE, LINE, "", line_w=1.5)
    add_text(slide, 0.9, 1.75, 11.5, 4.3, tree, size=16, color=DARK, font="Consolas", spacing=1.15)
    notes(slide,
          "Cette annexe donne la carte du dépôt. Reference contient le broker de la phase un. Vulnerable contient la configuration faible de la phase deux. Secure contient la PKI, le broker TLS, les ACL et le durcissement de la phase quatre. Src contient l'ESP32 simulé et l'abonné. Audit contient les scripts de test. Evidence contient les journaux, CSV, sorties Nmap et captures. Docs contient les synthèses et les diagrammes. Results est vide : il attend la phase sept. Presentation contient ce support et son audit.",
          "README.md, git ls-files")


def slide_a2(prs):
    slide = content_slide(prs, 28)
    title(slide, "Annexe — Commandes clés, toutes hors ligne")
    code = ("nmap -sS -n -p- --min-rate 2000 --max-retries 1 192.168.56.1\n"
            "tshark -r vulnerable-mqtt-clear.pcapng -Y mqtt\n"
            "mosquitto_sub -h 192.168.56.1 -p 1883 -t 'iot/#' -v\n"
            "mosquitto_pub -h localhost -p 8883 --cafile ca.crt --cert <cert> --key <clé>\n"
            "openssl verify -CAfile ca.crt server.crt\n"
            "docker compose -f secure/docker-compose.yml up -d\n"
            "./audit/negative_kali.sh 192.168.56.1\n"
            "./audit/acl_read_tests.py")
    box(slide, 0.7, 1.55, 11.9, 4.7, WHITE, LINE, "", line_w=1.5)
    add_text(slide, 0.9, 1.75, 11.5, 4.3, code, size=14, color=DARK, font="Consolas", spacing=1.35)
    notes(slide,
          "Cette annexe rappelle les commandes qui ont produit les preuves. Le scan Nmap complet est borné par un débit minimum et un maximum de tentatives, précisément pour éviter les scans interminables. Tshark relit une capture sans toucher au laboratoire. Les clients Mosquitto servent aux tests positifs et négatifs. OpenSSL vérifie la chaîne de certificats. Docker Compose démarre l'architecture sécurisée. Les scripts d'audit automatisent la matrice ACL, les tests négatifs et l'isolation. Toutes ces commandes ont été exécutées dans le laboratoire isolé, jamais contre un système tiers.",
          "audit/mqtt_tests.sh, audit/negative_kali.sh, audit/acl_tests.py, audit/acl_read_tests.py, audit/isolation_tests.ps1")


def slide_a3(prs):
    slide = content_slide(prs, 29)
    title(slide, "Annexe — Glossaire MQTT et sécurité")
    rows = [
        ["Terme", "Définition simple"],
        ["MQTT", "Messagerie légère publish/subscribe pour l'IoT."],
        ["Broker", "Bureau de poste : reçoit et redistribue les messages."],
        ["Publish/subscribe", "On dépose sur un topic, on s'abonne à un filtre."],
        ["TLS", "Chiffre le canal : enveloppe scellée."],
        ["TLS mutuel", "Vérifie le badge du client et du serveur."],
        ["ACL", "Liste de droits par identité."],
        ["PKI / CA", "Autorité qui délivre et signe les certificats."],
        ["Segmentation", "Sépare les réseaux en zones étanches."],
    ]
    table(slide, 0.55, 1.55, 12.23, 4.9, rows, [2.6, 9.63], header_fill=NAVY,
          row_fills=[None] + [WHITE, LIGHT_TEAL] * 4)
    notes(slide,
          "Petit glossaire pour le jury. MQTT est un protocole de messagerie léger, très utilisé en IoT. Le broker est le bureau de poste qui reçoit et redistribue. Publish/subscribe est le modèle : on dépose sur un topic, on s'abonne à un filtre. TLS chiffre le canal. Le TLS mutuel vérifie les deux extrémités par certificat. Une ACL est une liste de droits par identité. Une PKI avec une autorité de certification délivre et signe les certificats. La segmentation sépare les réseaux en zones.",
          "docs/phase1-validation.md, docs/phase3-audit-results.md, docs/phase4-countermeasures.md")


def main():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    for fn in [slide_01, slide_02, slide_03, slide_04, slide_05, slide_06, slide_07,
               slide_08, slide_09, slide_10, slide_11, slide_12, slide_13, slide_14,
               slide_15, slide_16, slide_17, slide_18, slide_19, slide_20, slide_21,
               slide_22, slide_23, slide_24, slide_25, slide_26,
               slide_a1, slide_a2, slide_a3]:
        fn(prs)
    prs.save(OUT)
    print(f"OK {OUT} slides={len(prs.slides._sldIdLst)}")


if __name__ == "__main__":
    main()




