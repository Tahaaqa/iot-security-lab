from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pathlib import Path

OUT = Path(__file__).resolve().parent / "arch_diagram.pptx"
NAVY = RGBColor(0x0B, 0x1F, 0x3A)
TEAL = RGBColor(0x12, 0xB5, 0xB0)
TEAL_DARK = RGBColor(0x0E, 0x8C, 0x88)
GREEN = RGBColor(0x2F, 0xB6, 0x7C)
GREEN_DARK = RGBColor(0x1F, 0x7A, 0x54)
RED = RGBColor(0xE5, 0x48, 0x4D)
RED_DARK = RGBColor(0xB3, 0x26, 0x2B)
AMBER = RGBColor(0xF5, 0xA5, 0x24)
AMBER_DARK = RGBColor(0xA8, 0x6A, 0x00)
LIGHT_TEAL = RGBColor(0xE0, 0xF7, 0xF6)
LIGHT_GREEN = RGBColor(0xE6, 0xF7, 0xEF)
LIGHT_RED = RGBColor(0xFD, 0xE8, 0xE9)
LIGHT_AMBER = RGBColor(0xFE, 0xF3, 0xDC)
LIGHT_GRAY = RGBColor(0xF2, 0xF4, 0xF7)
GRAY = RGBColor(0x5B, 0x66, 0x75)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = WHITE


def shape(x, y, w, h, fill, line=None, text="", size=14, color=NAVY, bold=False,
          rounded=True, line_w=1.2, align=PP_ALIGN.CENTER):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            s.adjustments[0] = 0.08
        except Exception:
            pass
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = "Arial"
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return s


def label(x, y, w, h, text, size=12, color=NAVY, bold=False, align=PP_ALIGN.CENTER):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = "Arial"
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def arrow(x1, y1, x2, y2, color, width=2.0, dash=None, both=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dash is not None:
        c.line.dash_style = dash
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd",
                          {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    if both:
        head = ln.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}headEnd",
                              {"type": "triangle", "w": "med", "len": "med"})
        ln.append(head)
    return c


label(0.45, 0.18, 12.4, 0.55,
      "Architecture finale — broker MQTT sécurisé : TLS mutuel, ACL et segmentation",
      size=24, color=NAVY, bold=True)

shape(0.45, 0.95, 9.45, 5.95, LIGHT_GRAY, GRAY, "", rounded=True, line_w=1.0)
label(0.65, 1.02, 6.0, 0.3, "PC Windows 11 — Docker Desktop / WSL2", size=14, color=GRAY,
      bold=True, align=PP_ALIGN.LEFT)

shape(0.75, 1.45, 2.75, 3.45, LIGHT_TEAL, TEAL, "", rounded=True)
label(0.85, 1.52, 2.55, 0.28, "lab-devices (internal)", size=13, color=TEAL_DARK,
      bold=True, align=PP_ALIGN.LEFT)
shape(1.0, 1.95, 2.25, 0.85, WHITE, TEAL, "ESP32-01 simulé", size=14, color=NAVY,
      bold=True)
label(1.0, 2.9, 2.25, 0.55, "publie iot/esp32-01/temperature\net humidity", size=11, color=GRAY)
label(1.0, 3.55, 2.25, 0.45, "lit iot/esp32-01/command", size=11, color=GRAY)
label(0.85, 4.45, 2.55, 0.3, "Internet bloqué", size=12, color=RED_DARK, bold=True)

shape(4.15, 1.45, 3.35, 3.45, NAVY, None, "", rounded=True)
label(4.25, 1.55, 3.15, 0.35, "mosquitto-secure 2.0.22", size=15, color=WHITE,
      bold=True)
label(4.25, 1.98, 3.15, 0.3, "Listener 8883 — TLS mutuel", size=12, color=TEAL)
label(4.25, 2.35, 3.15, 0.3, "ACL par identité (CN)", size=12, color=TEAL)
label(4.25, 2.72, 3.15, 0.3, "non-root 1883 · read-only", size=12, color=TEAL)
label(4.25, 3.15, 3.15, 0.55, "allow_anonymous false\nrequire_certificate true", size=11,
      color=WHITE)
label(4.25, 4.15, 3.15, 0.3, "max_packet_size 4096 · $SYS off", size=11, color=GRAY)

shape(7.95, 1.45, 1.75, 3.45, LIGHT_TEAL, TEAL, "", rounded=True)
label(8.0, 1.52, 1.65, 0.28, "lab-apps (internal)", size=13, color=TEAL_DARK,
      bold=True, align=PP_ALIGN.LEFT)
shape(8.1, 1.95, 1.45, 0.85, WHITE, TEAL, "dashboard", size=13, color=NAVY, bold=True)
label(8.05, 2.95, 1.55, 0.45, "lecture seule\niot/+/temperature\nhumidity", size=10, color=GRAY)
label(8.0, 4.45, 1.65, 0.3, "Internet bloqué", size=12, color=RED_DARK, bold=True)

shape(4.15, 5.25, 3.35, 0.75, LIGHT_AMBER, AMBER,
      "lab-edge — 127.0.0.1:8883 et 192.168.56.1:8883", size=12, color=AMBER_DARK,
      bold=True)
label(4.15, 6.05, 3.35, 0.3, "port publié sur l'hôte", size=11, color=GRAY)

arrow(3.5, 2.35, 4.15, 2.35, GREEN, 2.2)
label(3.45, 2.05, 0.85, 0.25, "TCP/8883", size=10, color=GREEN_DARK, bold=True)
arrow(7.95, 2.35, 7.5, 2.35, GREEN, 2.2)
label(7.25, 2.05, 0.85, 0.25, "TCP/8883", size=10, color=GREEN_DARK, bold=True)
arrow(5.8, 4.9, 5.8, 5.25, AMBER, 2.0)

shape(10.35, 1.45, 2.5, 1.55, LIGHT_RED, RED, "", rounded=True)
label(10.45, 1.52, 2.3, 0.3, "VM Kali — audit", size=14, color=RED_DARK, bold=True)
label(10.45, 1.88, 2.3, 0.3, "192.168.56.101", size=13, color=NAVY, bold=True)
label(10.45, 2.25, 2.3, 0.55, "Nmap · Wireshark\nOpenSSL · mosquitto", size=11, color=GRAY)

def line(x1, y1, x2, y2, color, width=2.0, dash=None):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dash is not None:
        c.line.dash_style = dash

line(11.6, 3.0, 11.6, 5.0, RED, 2.0, MSO_LINE_DASH_STYLE.DASH)
line(11.6, 5.0, 7.5, 5.0, RED, 2.0, MSO_LINE_DASH_STYLE.DASH)
arrow(7.5, 5.0, 7.5, 5.25, RED, 2.0, MSO_LINE_DASH_STYLE.DASH)
label(8.25, 4.55, 2.1, 0.3, "TCP/8883 autorisé", size=11, color=RED_DARK, bold=True)
label(8.25, 4.8, 2.1, 0.3, "fenêtre de test", size=11, color=RED_DARK)

shape(10.35, 5.35, 2.5, 1.15, LIGHT_GREEN, GREEN, "", rounded=True)
label(10.45, 5.42, 2.3, 0.3, "CA racine IoT Lab", size=13, color=GREEN_DARK, bold=True)
label(10.45, 5.75, 2.3, 0.3, "EC P-256 — 1 an", size=11, color=GRAY)
label(10.45, 6.05, 2.3, 0.3, "signe serveur + clients", size=11, color=GRAY)

label(0.75, 5.95, 3.2, 0.3, "Zones : devices / apps / edge", size=10, color=GRAY,
      align=PP_ALIGN.LEFT)
line(0.8, 6.3, 1.3, 6.3, GREEN, 2.0)
label(1.35, 6.18, 2.4, 0.25, "TCP/8883 autorisé", size=9, color=GRAY, align=PP_ALIGN.LEFT)
line(0.8, 6.55, 1.3, 6.55, RED, 1.6, MSO_LINE_DASH_STYLE.DASH)
label(1.35, 6.43, 2.4, 0.25, "flux de test / refusé", size=9, color=GRAY, align=PP_ALIGN.LEFT)
shape(0.8, 6.78, 0.5, 0.16, LIGHT_AMBER, AMBER, "", rounded=False)
label(1.35, 6.7, 2.4, 0.25, "port publié", size=9, color=GRAY, align=PP_ALIGN.LEFT)

prs.save(OUT)
print(OUT)
