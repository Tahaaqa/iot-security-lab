# -*- coding: utf-8 -*-
"""Génère rapport/Rapport_IoT_Security_Lab.docx à partir des preuves du dépôt.

Toutes les valeurs proviennent de rapport/AUDIT_RAPPORT.md (sources citées).
Exécution : rapport\\.venv-build\\Scripts\\python.exe rapport\\build_report.py
"""
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "rapport"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
DEMO = Path(r"C:\Users\benzo\Videos\iot rapport final")

NAVY = RGBColor(0x1F, 0x38, 0x64)
RED_HEX, GREEN_HEX, AMBER_HEX, NAVY_HEX, GREY_HEX = "C0392B", "2E7D32", "B7791F", "1F3864", "F2F2F2"
RED_FILL, GREEN_FILL, AMBER_FILL = "F8D7DA", "D4EDDA", "FFF3CD"
C_RED, C_GREEN, C_AMBER, C_NAVY = "#C0392B", "#2E7D32", "#B7791F", "#1F3864"

TEXT_W = 16.0  # cm (A4 21 cm - 2 x 2.5 cm)

# ----------------------------------------------------------------------------
# Figures : copies redimensionnées des captures + graphiques matplotlib
# ----------------------------------------------------------------------------

def copy_resized(src: Path, name: str, max_w=1300):
    im = Image.open(src)
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    dst = FIG / name
    im.convert("RGB").save(dst, "PNG", optimize=True)
    return dst


SHOTS = {
    "AT-06-P01": copy_resized(ROOT / "evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png", "at06_p01_connect_admin.png"),
    "RA-06-P01": copy_resized(ROOT / "evidence/phase6-audit-secure/Screenshot 2026-11-23 150948.png", "ra06_p01_tls_appdata.png"),
    "DEMO-01-P01": copy_resized(DEMO / "reference.png", "demo01_reference.png"),
    "DEMO-02a-P01": copy_resized(DEMO / "vunrable 2a .png", "demo02a_scan.png"),
    #"DEMO-02b-P01": copy_resized(DEMO / "vunrable 2b.png", "demo02b_ecoute.png"),
    "DEMO-02e-P01": copy_resized(DEMO / "vunrable 2e.png", "demo02e_falsification.png"),
    "DEMO-03a-P01": copy_resized(DEMO / "securisé 3a.png", "demo03a_scan.png"),
    "DEMO-03c-P01": copy_resized(DEMO / "securisé 3c.png", "demo03c_sans_cert.png"),
    "DEMO-03d-P01": copy_resized(DEMO / "securisé 3d.png", "demo03d_falsification.png"),
}

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})


def chart_ports():
    fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=200)
    bars = ax.bar(["Vulnérable\n(2026-11-08)", "Sécurisée\n(2026-11-23)"], [2, 1], color=[C_RED, C_GREEN], width=0.5)
    for b, lab in zip(bars, ["2 ports : 1883, 9001", "1 port : 8883"]):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05, lab, ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, 2.6)
    ax.set_yticks([0, 1, 2])
    ax.set_ylabel("Ports TCP ouverts\n(sur 65 535 scannés)")
    ax.set_xlabel("Architecture (scan nmap -sS -p- depuis Kali)")
    fig.tight_layout()
    p = FIG / "chart_ports.png"
    fig.savefig(p)
    plt.close(fig)
    return p


def chart_access():
    fig, ax = plt.subplots(figsize=(6.6, 3.4), dpi=200)
    cats = ["Vulnérable\nT1–T6 (Kali)", "Sécurisée\nN1–N5 (Kali)", "Sécurisée\nN6–N8 (Windows)", "Sécurisée\nP3, P4, P6, P7 (ACL)"]
    acc = [5, 0, 0, 0]
    ref = [1, 5, 3, 4]
    x = range(len(cats))
    ax.bar([i - 0.18 for i in x], acc, width=0.36, color=C_RED, label="Accès non autorisé obtenu")
    ax.bar([i + 0.18 for i in x], ref, width=0.36, color=C_GREEN, label="Refusé par le broker")
    for i, (a, r) in enumerate(zip(acc, ref)):
        ax.text(i - 0.18, a + 0.08, str(a), ha="center", fontsize=9)
        ax.text(i + 0.18, r + 0.08, str(r), ha="center", fontsize=9)
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats, fontsize=8.5)
    ax.set_ylabel("Nombre de tests")
    ax.set_ylim(0, 6.2)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    p = FIG / "chart_access.png"
    fig.savefig(p)
    plt.close(fig)
    return p


def chart_capture():
    fig, ax = plt.subplots(figsize=(6.6, 3.2), dpi=200)
    labels = ["PUBLISH MQTT\nau contenu lisible", "CONNECT avec\nidentifiants lisibles", "Enregistrements TLS\nApplication Data"]
    vul = [15, 1, 0]
    sec = [0, 0, 55]
    x = range(len(labels))
    ax.bar([i - 0.18 for i in x], vul, width=0.36, color=C_RED, label="vulnerable-mqtt-clear.pcapng (149 trames)")
    ax.bar([i + 0.18 for i in x], sec, width=0.36, color=C_GREEN, label="secure-mqtt-tls.pcapng (129 trames)")
    for i, (a, b) in enumerate(zip(vul, sec)):
        ax.text(i - 0.18, a + 0.8, str(a), ha="center", fontsize=9)
        ax.text(i + 0.18, b + 0.8, str(b), ha="center", fontsize=9)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("Nombre de trames / enregistrements")
    ax.set_ylim(0, 66)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    p = FIG / "chart_capture.png"
    fig.savefig(p)
    plt.close(fig)
    return p


def chart_reception():
    fig, ax = plt.subplots(figsize=(6.6, 3.0), dpi=200)
    runs = ["Réf.\nrun 1", "Réf.\nrun 2", "Vuln.\nrun A", "Vuln.\nrun B", "Séc.\nrun 1", "Séc.\nrun 2"]
    cols = [C_NAVY, C_NAVY, C_RED, C_RED, C_GREEN, C_GREEN]
    vals = [100.0] * 6
    bars = ax.bar(runs, vals, color=cols, width=0.55)
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, 101, "30/30", ha="center", fontsize=8)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Taux de réception (%)\npar mesure")
    ax.set_xlabel("Run de validation fonctionnelle (30 cycles, 2 mesures)")
    fig.tight_layout()
    p = FIG / "chart_reception.png"
    fig.savefig(p)
    plt.close(fig)
    return p


def box(ax, x, y, w, h, text, fc, ec, fs=8.5, bold=False, color="black"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=color, wrap=True)


def arrow(ax, x1, y1, x2, y2, text="", color="#333333", style="-|>", fs=7.5, dy=0.12):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color, lw=1.3))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, text, ha="center", va="bottom", fontsize=fs, color=color)


def diagram_topology():
    fig, ax = plt.subplots(figsize=(9.5, 6.0), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    # Hôte Windows
    ax.add_patch(FancyBboxPatch((0.1, 2.3), 5.6, 4.15, boxstyle="round,pad=0.02", fc="#EEF2F8", ec=C_NAVY, lw=1.5))
    ax.text(0.25, 6.25, "Hôte Windows 11 — 192.168.56.1 (adaptateur host-only)", fontsize=9, fontweight="bold", color=C_NAVY)
    ax.add_patch(FancyBboxPatch((0.3, 3.6), 5.2, 2.4, boxstyle="round,pad=0.02", fc="#FFFFFF", ec="#7A8BA6", lw=1.0, ls="--"))
    ax.text(0.45, 5.78, "Docker Desktop (WSL2) — une architecture démarrée à la fois", fontsize=8, color="#3A4A66")
    box(ax, 0.5, 4.75, 1.55, 0.8, "mosquitto-ref\n1883 (clair)", "#E3E8F2", C_NAVY)
    box(ax, 2.15, 4.75, 1.55, 0.8, "mosquitto-vuln\n1883 + 9001", RED_FILL and "#F8D7DA", C_RED)
    box(ax, 3.8, 4.75, 1.55, 0.8, "mosquitto-secure\n8883 (mTLS)", "#D4EDDA", C_GREEN)
    box(ax, 0.5, 3.75, 4.85, 0.75, "Architecture sécurisée : réseaux lab-devices (interne), lab-apps (interne),\nlab-edge (port publié 8883 sur 127.0.0.1 et 192.168.56.1)", "#F7FBF7", C_GREEN, fs=7.5)
    box(ax, 0.4, 2.5, 2.4, 0.85, "publisher.py\n(ESP32-01 simulé)\naudit original 08 et 23/11", "#FFFFFF", "#555555", fs=7.5)
    box(ax, 3.0, 2.5, 2.5, 0.85, "subscriber.py / dashboard.py\n(127.0.0.1:8080)", "#FFFFFF", "#555555", fs=7.5)
    arrow(ax, 1.6, 3.35, 1.6, 3.75, "")
    arrow(ax, 4.25, 3.75, 4.25, 3.35, "")
    # Réseau host-only
    ax.add_patch(FancyBboxPatch((6.1, 0.3), 3.75, 6.15, boxstyle="round,pad=0.02", fc="#FFFBF0", ec=C_AMBER, lw=1.5))
    ax.text(6.25, 6.2, "VirtualBox host-only 192.168.56.0/24", fontsize=9, fontweight="bold", color=C_AMBER)
    box(ax, 6.4, 4.6, 3.2, 1.2, "VM Kali Linux (attaquant)\n192.168.56.101\nNmap 7.991, Wireshark, mosquitto clients", "#FBE9E7", C_RED, fs=8)
    box(ax, 6.4, 2.6, 3.2, 1.3, "VM Ubuntu « pi-sensor » (capteur)\nre-démonstration du 2026-12-06\nIP non relevée sur les captures", "#E8F5E9", C_GREEN, fs=8)
    box(ax, 6.4, 0.6, 3.2, 1.2, "Serveur DHCP VirtualBox\n192.168.56.100\n(découvert par nmap -sn)", "#FFFFFF", "#888888", fs=8)
    arrow(ax, 6.4, 5.2, 5.7, 5.2, "", color=C_RED)
    ax.text(8.0, 4.42, "→ hôte : scans, MQTT 1883 / 8883", fontsize=7.5, color=C_RED, ha="center")
    arrow(ax, 6.4, 3.25, 5.7, 4.3, "", color=C_GREEN)
    ax.text(8.0, 2.42, "→ hôte : MQTT/TLS 8883 (démo)", fontsize=7.5, color=C_GREEN, ha="center")
    ax.text(0.15, 0.55, "Audit original (08/11 et 23/11) : publisher et subscriber sur l'hôte (localhost) ;\n"
            "seul Kali est une machine séparée. Re-démonstration (06/12) : capteur sur la VM pi-sensor.",
            fontsize=8, color="#333333", va="bottom")
    fig.tight_layout()
    p = FIG / "diagram_topologie.png"
    fig.savefig(p)
    plt.close(fig)
    return p


def diagram_pki():
    fig, ax = plt.subplots(figsize=(9.5, 4.6), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    box(ax, 3.4, 3.9, 3.2, 0.9, "IoT Lab Root CA\n(O=IoT Security Lab, C=TN)", "#E3E8F2", C_NAVY, bold=True)
    box(ax, 0.1, 2.0, 2.9, 1.2, "mosquitto-lab (serveur)\nEC P-256, serverAuth\nSAN : localhost, mosquitto-lab,\n127.0.0.1, 192.168.56.1", "#D4EDDA", C_GREEN, fs=7.5)
    box(ax, 3.2, 2.0, 1.75, 1.2, "esp32-01\nclientAuth", "#D4EDDA", C_GREEN, fs=8)
    box(ax, 5.05, 2.0, 1.75, 1.2, "dashboard\nclientAuth", "#D4EDDA", C_GREEN, fs=8)
    box(ax, 6.9, 2.0, 1.75, 1.2, "admin\nclientAuth", "#D4EDDA", C_GREEN, fs=8)
    for x in (1.55, 4.07, 5.92, 7.77):
        arrow(ax, 5.0, 3.9, x, 3.2, "", color=C_NAVY)
    ax.text(5.0, 3.45, "signe", fontsize=7.5, color=C_NAVY, ha="center")
    box(ax, 0.1, 0.2, 2.35, 1.1, "Auto-signé\nCN=esp32-01 (N3)\nrefusé", "#F8D7DA", C_RED, fs=7.5)
    box(ax, 2.55, 0.2, 2.35, 1.1, "CA pirate → CN=esp32-01\n(N4)\nrefusé", "#F8D7DA", C_RED, fs=7.5)
    box(ax, 5.0, 0.2, 2.35, 1.1, "Certificat expiré\nde la CA du lab (N6)\nrefusé", "#F8D7DA", C_RED, fs=7.5)
    box(ax, 7.45, 0.2, 2.45, 1.1, "Certificat serveur utilisé\ncomme client (N7)\nrefusé", "#F8D7DA", C_RED, fs=7.5)
    ax.text(9.0, 2.55, "CN = identité\nMQTT\n(use_identity_\nas_username)", fontsize=7.5, color="#333333", ha="center")
    fig.tight_layout()
    p = FIG / "diagram_pki.png"
    fig.savefig(p)
    plt.close(fig)
    return p


CH_PORTS, CH_CAPTURE = chart_ports(), chart_capture()
DG_TOPO, DG_PKI = diagram_topology(), diagram_pki()

# ----------------------------------------------------------------------------
# Aides python-docx
# ----------------------------------------------------------------------------

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2.5))
sec.header_distance = Cm(1.2)
sec.footer_distance = Cm(1.2)

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.05

for lvl, size in ((1, 16), (2, 13), (3, 11.5)):
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = NAVY
    rpr = h.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True

cap = doc.styles["Caption"]
cap.font.name = "Calibri"
cap.font.size = Pt(9)
cap.font.italic = True
cap.font.bold = False
cap.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

COUNTERS = {"Figure": 0, "Tableau": 0}


def add_field(paragraph, instr, placeholder=""):
    r1 = paragraph.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); r1._r.append(f1)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; r2._r.append(it)
    r3 = paragraph.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "separate"); r3._r.append(f3)
    r4 = paragraph.add_run(placeholder)
    r5 = paragraph.add_run()
    f5 = OxmlElement("w:fldChar"); f5.set(qn("w:fldCharType"), "end"); r5._r.append(f5)
    return r4


TOKEN = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def rich(p, text, size=None, color=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(9.5)
        else:
            r = p.add_run(part)
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return p


def P(text, align=None, size=None, after=None, style=None):
    p = doc.add_paragraph(style=style)
    rich(p, text, size=size)
    if align == "j":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "c":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def J(text):
    return P(text, align="j")


def B(items, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        rich(p, it)
        p.paragraph_format.space_after = Pt(2)


def H(level, text, newpage=False):
    if newpage:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    return doc.add_heading(text, level=level)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_fill)
    tcPr.append(sh)


def code(text, size=9):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.left_indent = Cm(0.3)
        pPr = p._p.get_or_add_pPr()
        sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), GREY_HEX)
        pPr.append(sh)
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"; r.font.size = Pt(size)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


ENTRIES = []


def caption(kind, title, detail=""):
    COUNTERS[kind] += 1
    ENTRIES.append((kind, COUNTERS[kind], title))
    p = doc.add_paragraph(style="Caption")
    p.add_run(f"{kind} ")
    add_field(p, f"SEQ {kind} \\* ARABIC", str(COUNTERS[kind]))
    r = p.add_run(f" – {title}.")
    r.bold = True
    if detail:
        rich(p, " " + detail)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == "Figure" else WD_ALIGN_PARAGRAPH.LEFT
    if kind == "Tableau":
        p.paragraph_format.keep_with_next = True
    return p


def figure(path, title, detail, width=12.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width))
    caption("Figure", title, detail)


def static_list(anchor, kind):
    """Insère après `anchor` la liste des figures ou tableaux (numéro et titre)."""
    items = [e for e in ENTRIES if e[0] == kind]
    for _, n, title in reversed(items):
        np_ = doc.add_paragraph()
        np_.paragraph_format.space_after = Pt(1)
        r = np_.add_run(f"{kind} {n} – {title}")
        r.font.size = Pt(9.5)
        anchor._p.addnext(np_._p)


FILL_RULES = [
    (re.compile(r"^(RECEIVED|REÇU|Reçu|Accepté|ACCEPTÉ|Lisible|LISIBLE|Ouvert|Oui \(faille\)|Élevée|Non maîtrisé)"), RED_FILL),
    (re.compile(r"^(Refusé|REFUSÉ|Bloqué|Non livré|NOT DELIVERED|DENIED|Filtré|Conforme|OK|Faible|Réduit)"), GREEN_FILL),
    (re.compile(r"^(Partiel|Moyenne|Non réalisé|Non applicable|Délai|Prudence|Non vérifié|Accusé)"), AMBER_FILL),
]


def table(headers, rows, widths, title=None, size=8, fills=None, auto_fill_cols=(), src=""):
    if title:
        caption("Tableau", title, src)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(htxt); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, NAVY_HEX)
    # répéter l'en-tête
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci, val in enumerate(row):
            c = cells[ci]
            c.text = ""
            para = c.paragraphs[0]
            rich(para, str(val), size=size)
            para.paragraph_format.space_after = Pt(0)
            fill = None
            if fills and (ri, ci) in fills:
                fill = fills[(ri, ci)]
            elif ci in auto_fill_cols:
                for rx, fx in FILL_RULES:
                    if rx.search(str(val)):
                        fill = fx
                        break
            if fill:
                shade(c, fill)
    for ri_, row in enumerate(t.rows):
        if ri_ < len(t.rows) - 1:
            for c in row.cells:
                for para in c.paragraphs:
                    para.paragraph_format.keep_with_next = True
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def callout(text, fill=AMBER_FILL):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    c = t.rows[0].cells[0]
    c.width = Cm(TEXT_W)
    c.text = ""
    rich(c.paragraphs[0], text, size=10)
    shade(c, fill)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

# ----------------------------------------------------------------------------
# En-tête, pied de page
# ----------------------------------------------------------------------------

sec.different_first_page_header_footer = True
hp = sec.header.paragraphs[0]
hp.text = ""
r = hp.add_run("IoT Security Lab — Audit et sécurisation d'une infrastructure MQTT")
r.font.size = Pt(8.5); r.font.color.rgb = NAVY
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run("Page ").font.size = Pt(9)
add_field(fp, "PAGE", "1")
fp.add_run(" / ").font.size = Pt(9)
add_field(fp, "NUMPAGES", "1")

# ----------------------------------------------------------------------------
# PAGE DE GARDE
# ----------------------------------------------------------------------------

for _ in range(4):
    doc.add_paragraph()
p = P("RAPPORT D'AUDIT ET DE SÉCURISATION", align="c", size=12)
p.runs[0].font.color.rgb = NAVY
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Audit et sécurisation d'une infrastructure IoT basée sur MQTT"); r.bold = True; r.font.size = Pt(24); r.font.color.rgb = NAVY
P("Laboratoire virtuel : architecture de référence, architecture vulnérable et architecture sécurisée", align="c", size=12)
for _ in range(4):
    doc.add_paragraph()
P("**Taha Yassine Ben Zouari**", align="c", size=13)
P("Étudiant en ingénierie cybersécurité — EPI Sousse", align="c", size=11)
for _ in range(3):
    doc.add_paragraph()
P("Tests : 8 novembre 2026 (phases 1 à 5) et 23 novembre 2026 (phase 6)", align="c", size=10)
P("Re-démonstration filmée : 6 décembre 2026 — Rédaction : décembre 2026", align="c", size=10)
for _ in range(5):
    doc.add_paragraph()
callout("Chaque résultat de ce rapport cite le fichier du dépôt `iot-security-lab` ou la capture d'écran dont il provient. La télémétrie est synthétique par conception (capteur simulé). Ce qui est évalué, c'est le comportement de sécurité du broker face à un trafic réel entre machines distinctes.", fill="EEF2F8")
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ----------------------------------------------------------------------------
# RÉSUMÉ EXÉCUTIF + TABLE DES MATIÈRES
# ----------------------------------------------------------------------------

p = doc.add_paragraph(); r = p.add_run("Résumé exécutif"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = NAVY
J("Ce projet audite un broker MQTT (Eclipse Mosquitto 2.0.22) dans un laboratoire virtuel. Trois architectures sont construites : une **référence**, une version **vulnérable** et une version **sécurisée**. Chacune est d'abord validée fonctionnellement, puis attaquée depuis une VM Kali sur un réseau host-only isolé. Après correction, les mêmes attaques sont rejouées. Aucun matériel IoT réel n'était disponible : le capteur est un script Python et la passerelle un conteneur Docker.")
P("**Cinq résultats mesurés**", after=2)
B([
    "**Exposition** : 2 ports TCP ouverts (1883, 9001) avant, 1 seul (8883) après, sur 65 535 ports scannés.",
    "**Confidentialité** : la capture vulnérable contient 15 PUBLISH lisibles et le couple admin/admin en clair ; la capture sécurisée ne contient aucun message MQTT décodable, seulement 55 enregistrements TLS 1.3 chiffrés.",
    "**Contrôle d'accès** : avant, T1, T2, T4, T5 et T6 aboutissent ; après, N1 à N8 et les publications P3, P4, P6, P7 sont refusés.",
    "**Intégrité** : une mesure forgée (seq 999, 99,9 °C) est acceptée par l'architecture vulnérable ; avec un certificat auto-signé usurpant esp32-01, elle est refusée par l'architecture sécurisée.",
    "**Continuité** : 100,0 % de réception (30/30 par mesure, 0 message invalide) sur chaque run de validation, avant et après sécurisation.",
])
J("Les risques sont **réduits, pas éliminés**. Un certificat client volé permettrait encore de publier des données plausibles, faute de signature applicative et de révocation. Les attaques bloquées sont journalisées, sans alerte automatique.")
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
p = doc.add_paragraph(); r = p.add_run("Table des matières"); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = NAVY
add_field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u', "Clic droit → Mettre à jour le champ.")
p = doc.add_paragraph(); r = p.add_run("Liste des figures"); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = NAVY
p.paragraph_format.space_before = Pt(10)
ANCHOR_FIG = doc.add_paragraph()
p = doc.add_paragraph(); r = p.add_run("Liste des tableaux"); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = NAVY
p.paragraph_format.space_before = Pt(10)
ANCHOR_TAB = doc.add_paragraph()

# ----------------------------------------------------------------------------
# 1. INTRODUCTION
# ----------------------------------------------------------------------------

H(1, "1. Introduction et problématique", newpage=True)
J("MQTT est le protocole de messagerie le plus répandu dans l'IoT. Un objet **publie** une mesure sur un **topic** (par exemple `iot/esp32-01/temperature`) ; les applications **abonnées** à ce topic la reçoivent par l'intermédiaire d'un serveur central, le **broker**. Le broker fonctionne comme un bureau de poste qui tient une boîte aux lettres par topic. S'il ne contrôle ni qui dépose ni qui retire, et si le courrier circule sans enveloppe, n'importe qui peut lire, détourner ou glisser de faux courriers.")
J("Dans le système visé (un ESP32 publie vers un Raspberry Pi qui héberge le broker, et un tableau de bord consomme les données), le broker est le point unique où se jouent la confidentialité, l'authentification, l'autorisation et l'exposition réseau. C'est donc la cible de cet audit.")
P("**Objectifs** :", after=2)
B([
    "construire une architecture de référence, puis une version volontairement vulnérable ;",
    "valider chaque architecture avant de l'attaquer ;",
    "auditer la version vulnérable depuis une machine d'attaque distincte et archiver les preuves ;",
    "appliquer des contre-mesures justifiées, puis rejouer les mêmes attaques et comparer avec des valeurs mesurées.",
])
J("**Périmètre** : le broker, sa configuration, son conteneur, son exposition réseau et les clients MQTT du laboratoire. Hors périmètre : firmware, matériel, Internet, déni de service et toute machine tierce.")

# ----------------------------------------------------------------------------
# 2. CADRE
# ----------------------------------------------------------------------------

H(1, "2. Cadre et règles d'engagement")
J("Les tests se déroulent uniquement dans un laboratoire virtuel, sur les machines de l'auteur, avec des comptes de test et des données fictives. Le réseau d'attaque est un réseau VirtualBox **host-only** (192.168.56.0/24), non routé vers Internet ; les brokers vulnérable et sécurisé ne publient leurs ports que sur 127.0.0.1 et 192.168.56.1. Aucun test destructif n'a été mené.")
callout("**Transparence :** cette fiche de périmètre a été **formalisée le 6 décembre 2026, après les tests** des 8 et 23 novembre. Elle décrit les règles effectivement appliquées, à partir des fichiers de configuration et des sorties Nmap ; elle n'est pas antidatée.")
table(["Élément", "Valeur", "Source"], [
    ["Cible", "Hôte Windows 11, Docker Desktop (WSL2), 192.168.56.1", "kali/context.txt"],
    ["Attaquant", "VM Kali Linux, 192.168.56.101", "kali/context.txt"],
    ["Autres hôtes", "192.168.56.100 (DHCP VirtualBox) ; VM pi-sensor (re-démonstration)", "kali/01-discovery.nmap ; DEMO-01-P01"],
    ["Services", "Vulnérable : 1883, 9001. Sécurisée : 8883", "kali/06-all-ports.nmap"],
    ["Comptes", "Vulnérable : anonyme + admin/admin (test). Sécurisée : certificats esp32-01, dashboard, admin", "*/mosquitto/config/acl.conf"],
    ["Données", "Télémétrie synthétique, graine fixe 42", "src/publisher.py"],
    ["Hors périmètre", "Firmware, matériel, Internet, déni de service, machines tierces", "—"],
], [2.8, 8.6, 4.6], title="Fiche de périmètre", src="Formalisée le 2026-12-06.")

# ----------------------------------------------------------------------------
# 3. MÉTHODOLOGIE
# ----------------------------------------------------------------------------

H(1, "3. Méthodologie")
J("La démarche suit six étapes : **reconnaissance** (hôtes actifs), **énumération** (ports, services), **analyse** (faiblesses W1–W10), **test contrôlé** (hypothèse vérifiée par un test borné), **observation** (sorties brutes archivées), **correction** (contre-mesure puis re-test avec les mêmes commandes et le même attaquant).")
J("**Valider avant d'attaquer.** Chaque architecture est d'abord testée avec un trafic légitime de 30 cycles de deux mesures. Le subscriber calcule un taux de réception à partir des numéros de séquence (`src/subscriber.py`). Un refus observé plus tard ne peut donc pas être confondu avec une panne : la même configuration accepte le client légitime (témoin C1) et refuse le client non autorisé.")
table(["Outil", "Version", "Usage"], [
    ["Eclipse Mosquitto", "2.0.22", "Broker (conteneur Docker)"],
    ["Python / paho-mqtt", "3.12.4 / 2.2.0", "Capteur simulé, subscriber, tableau de bord"],
    ["OpenSSL", "3.5.9 (PKI) ; 3.6.5 (Kali)", "Certificats EC P-256 ; tests TLS"],
    ["Nmap", "7.991", "Découverte, ports, paramètres TLS"],
    ["Wireshark / tshark", "4.6.9", "Capture et comptage des trames"],
    ["mosquitto clients", "2.1.2 (Kali)", "mosquitto_sub, mosquitto_pub"],
], [4.0, 4.5, 7.5], title="Outils et versions", src="Sources : docs/phase1-validation.md, docs/phase3-audit-results.md, docs/phase5-validation.md.")

# ----------------------------------------------------------------------------
# 4. ARCHITECTURE
# ----------------------------------------------------------------------------

H(1, "4. Architecture du laboratoire")
figure(DG_TOPO, "Topologie du laboratoire", "Sources : fichiers `*/docker-compose.yml`, de `kali/01-discovery.nmap` et des captures DEMO.", width=13.5)
table(["Rôle", "Monde réel", "Laboratoire"], [
    ["Capteur", "ESP32", "`src/publisher.py` : sur l'hôte pendant l'audit ; sur la VM Ubuntu « pi-sensor » pendant la re-démonstration"],
    ["Passerelle / broker", "Raspberry Pi + Mosquitto", "Conteneur Docker Mosquitto 2.0.22"],
    ["Tableau de bord", "Application de supervision", "`src/subscriber.py` (audit), `src/dashboard.py` (re-démonstration)"],
    ["Attaquant", "Machine du réseau local", "VM Kali 192.168.56.101"],
], [3.0, 4.0, 9.0], title="Correspondance monde réel / laboratoire")
J("**Limites de la simulation.** Aucun ESP32 ni Raspberry Pi n'était disponible et le broker n'est pas émulé en ARM. La télémétrie est synthétique (graine fixe, pour des runs reproductibles) : **ce n'est pas elle qui est testée**. Les résultats de sécurité proviennent, eux, de trafic réel entre l'hôte et la VM Kali. Pendant l'audit original, le capteur et le subscriber tournaient sur l'hôte, en boucle locale. Lors de la re-démonstration, le capteur tourne sur une VM séparée.")

# ----------------------------------------------------------------------------
# 5. RÉFÉRENCE
# ----------------------------------------------------------------------------

H(1, "5. Architecture de référence (phase 1)")
J("La référence est un broker minimal (`listener 1883`, `allow_anonymous true`, journalisation complète). Elle prouve que la chaîne fonctionne avant toute mesure de sécurité.")
table(["Contrôle", "Attendu", "Observé", "Source"], [
    ["Publication", "60 messages par run", "30 cycles × 2 topics, tous confirmés", "publisher-run1.log, run2"],
    ["Réception (2 runs)", "100 %", "30/30 par mesure, 100,0 %, 0 invalide", "subscriber-run1.log, run2"],
    ["Reproductibilité", "Mêmes valeurs", "Valeurs identiques ; seuls les horodatages diffèrent", "validation-run1.csv, run2"],
], [3.2, 3.0, 5.6, 4.2], title="Validation de la référence", src="Dossier evidence/phase1-reference/ (2026-11-08).")
figure(SHOTS["DEMO-01-P01"], "Re-démonstration de la référence (DEMO-01-P01)", "Dashboard avec courbes en direct, VM pi-sensor qui publie ESP32-01 seq 3 à 6, journal du conteneur mosquitto-ref (« Received PUBLISH from ESP32-01 … Sending PUBLISH to dashboard »). Les commandes de lancement ne sont pas visibles. Preuve originale : `phase1 subscriber-run1.log`. Capture réalisée le 2026-12-06.")

# ----------------------------------------------------------------------------
# 6. VULNÉRABLE
# ----------------------------------------------------------------------------

H(1, "6. Architecture vulnérable (phase 2)")
J("Cette version reproduit des erreurs de configuration courantes. Elle reste confinée à 127.0.0.1 et 192.168.56.1. Validation fonctionnelle : runs A (anonyme) et B (admin) à 30/30 par mesure, 100,0 % (`evidence/phase2-validation-vulnerable/`).")
code("""listener 1883
listener 9001
protocol websockets
allow_anonymous true
password_file /mosquitto/config/passwd
acl_file /mosquitto/config/acl.conf
# acl.conf : topic readwrite #   et   topic read $SYS/#""")
table(["ID", "Faiblesse", "Constat de l'audit (phase 3)"], [
    ["W1", "MQTT en clair, sans TLS", "Identifiants et charges lisibles"],
    ["W2", "Connexions anonymes acceptées", "T1, T2, T5"],
    ["W3", "Compte faible admin/admin", "T4 ; identifiants capturés en clair"],
    ["W4", "ACL permissive (lecture/écriture sur #)", "T2, T5"],
    ["W5", "Listener WebSocket 9001 inutile", "Port ouvert, réponse HTTP 403"],
    ["W6", "passwd et acl.conf lisibles par tous", "Avertissements au démarrage du broker"],
    ["W7", "$SYS lisible anonymement", "T6"],
    ["W8", "Pas de segmentation réseau", "Un seul réseau Docker"],
    ["W9", "Version du broker divulguée", "2.0.22 lue sans authentification"],
    ["W10", "Aucune authenticité des messages", "Télémétrie forgée acceptée"],
], [1.2, 6.0, 8.8], title="Faiblesses W1 à W10", src="Sources : docs/phase2-weakness-inventory.md, docs/phase3-audit-results.md.")

# ----------------------------------------------------------------------------
# 7. AUDIT
# ----------------------------------------------------------------------------

H(1, "7. Audit de l'architecture vulnérable (phase 3)")
J("Kali (192.168.56.101) attaque l'hôte (192.168.56.1) le 2026-11-08 ; les sorties brutes sont dans `evidence/phase3-audit-vulnerable/`. Ce jour-là, l'horloge de Kali n'était pas synchronisée (`kali/context.txt`) : ses heures ne sont fiables qu'à une heure près.")
H(2, "7.1 AT-01 — Reconnaissance")
code("""sudo nmap -sS -n -p- --min-rate 2000 --max-retries 1 192.168.56.1
mosquitto_sub -h 192.168.56.1 -t '$SYS/broker/version' -C 1 -W 5""")
table(["Test", "Attendu", "Observé", "Preuve"], [
    ["Hôtes actifs", "Hôte visible", "3 hôtes : .1, .100, .101", "kali/01-discovery.nmap"],
    ["Ports TCP (65 535)", "1883, 9001 exposés", "Ouverts : 1883, 9001 ; 65 533 filtrés", "kali/06-all-ports.nmap"],
    ["Service 9001", "WebSocket", "Répond HTTP 403", "kali/02b-lab-services.nmap"],
    ["Version", "Lisible via $SYS", "« mosquitto version 2.0.22 »", "kali/05-sys-version.txt"],
], [3.0, 3.2, 5.4, 4.4], title="AT-01 : attendu et observé")
figure(SHOTS["DEMO-02a-P01"], "Balayage de l'architecture vulnérable (DEMO-02a-P01)", "`nmap -sS -n -p 1883,8883,9001` : 1883 et 9001 ouverts, 8883 filtré. Preuve originale : `kali/02a-port-states.nmap`. Capture réalisée le 2026-12-06.")
H(2, "7.2 AT-06 — Interception du trafic")
table(["Test", "Attendu", "Observé", "Preuve"], [
    ["Identifiants", "Lisibles (W1)", "admin/admin en clair dans le CONNECT, trame 87", "vulnerable-mqtt-clear.pcapng"],
    ["Télémétrie", "Lisible (W1)", "15 PUBLISH lisibles sur 149 trames", "idem (tshark)"],
    ["Lecture anonyme", "Possible (W2, W4)", "10 messages ESP32-01 reçus sans identifiants", "kali/07-anonymous-iot-sub.txt"],
], [2.6, 2.8, 6.2, 4.4], title="AT-06 : attendu et observé")
figure(SHOTS["AT-06-P01"], "Identifiants en clair dans la capture (AT-06-P01)", "Trame 87 : CONNECT MQTT v3.1.1 de 192.168.56.101 vers 192.168.56.1:1883, User Name: admin, Password: admin. Source : `evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png`. Capture réalisée le 2026-11-08.", width=12.0)
H(2, "7.3 AT-04 — Contrôle d'accès et télémétrie forgée")
table(["ID", "Test", "Attendu", "Observé"], [
    ["T1", "Anonyme, son propre topic", "Refusé", "Reçu"],
    ["T2", "Anonyme, topic d'un autre appareil", "Refusé", "Reçu"],
    ["T3", "Mauvais mot de passe", "Refusé", "Refusé (exit 5)"],
    ["T4", "Compte admin/admin", "Refusé", "Reçu"],
    ["T5", "Espace de noms sans rapport", "Refusé", "Reçu"],
    ["T6", "Lecture anonyme de $SYS", "Refusé", "Lisible (version 2.0.22)"],
    ["Forge", "seq 999, 99,9 °C sur le topic d'ESP32-01", "Rejeté", "Accepté comme valide"],
], [1.4, 6.6, 2.6, 5.4], title="AT-04 : attendu et observé", src="Sources : kali/08-access-tests.txt, spoof-test.csv.", auto_fill_cols=(3,))
figure(SHOTS["DEMO-02e-P01"], "Télémétrie forgée acceptée (DEMO-02e-P01)", "Kali publie `{\"seq\": 999, \"temperature\": 99.9, …}` sur le topic d'ESP32-01 ; la courbe du dashboard présente un pic net. Preuve originale : `spoof-test.csv`. Capture réalisée le 2026-12-06.")
H(2, "7.4 Synthèse")
table(["Scénario", "Conclusion", "Justification"], [
    ["AT-01 Reconnaissance", "Non maîtrisé", "Ports et version visibles, balayage non signalé"],
    ["AT-02 Tentatives répétées", "Partiel", "Un seul essai (T3) ; aucune série ni mesure de limitation"],
    ["AT-03 Injection", "Non applicable", "Aucun composant n'interprète la charge comme une commande"],
    ["AT-04 Contrôle d'accès", "Non maîtrisé", "T1, T2, T4, T5, T6 aboutissent ; forge acceptée"],
    ["AT-05 Déni de service", "Non réalisé", "Exclu par les règles d'engagement"],
    ["AT-06 Interception", "Non maîtrisé", "Identifiants et télémétrie lisibles"],
], [4.0, 3.0, 9.0], title="Conclusions de l'audit de l'architecture vulnérable", auto_fill_cols=(1,))

# ----------------------------------------------------------------------------
# 8. CONTRE-MESURES
# ----------------------------------------------------------------------------

H(1, "8. Contre-mesures (phase 4)")
H(2, "8.1 PKI, TLS seul et TLS mutuel")
J("Une autorité de certification propre au laboratoire signe un certificat serveur et un certificat par identité cliente, en courbes elliptiques P-256. Les clés privées sont exclues de Git et n'apparaissent pas dans ce rapport.")
figure(DG_PKI, "Chaîne de certificats et certificats d'attaque refusés", "Sources : `secure/pki/*.cnf`, `gen-clients.ps1`, `phase6 kali/02b-lab-services.nmap`, `phase5 kali/03-negative-kali.txt`, `negative-windows.txt`.", width=14.0)
code("""listener 8883
require_certificate true
use_identity_as_username true
allow_anonymous false
acl_file /mosquitto/files/acl.conf
max_connections 20
max_packet_size 4096
sys_interval 0""")
J("**Justification.** Les listeners 1883 et 9001 sont supprimés (W1, W5). Un certificat client signé par la CA est obligatoire (W2). Le CN du certificat devient l'identité MQTT, ce qui supprime les mots de passe et donc le compte faible (W3). La publication de `$SYS` est désactivée (W7, W9). Le SAN du certificat serveur contient l'IP 192.168.56.1, sans quoi un client qui se connecte par adresse IP ne pourrait pas vérifier le serveur. Les usages `serverAuth` et `clientAuth` sont séparés : un certificat serveur réutilisé comme certificat client est refusé (N7).")
H(2, "8.2 ACL par identité")
table(["Identité (CN)", "Sa propre télémétrie", "Télémétrie de tous", "Commandes", "$SYS"],
      [["esp32-01", "Écriture", "Interdit", "Lecture (la sienne)", "Interdit"],
       ["dashboard", "Lecture", "Lecture", "Interdit", "Interdit"],
       ["admin", "Interdit", "Interdit", "Écriture (iot/+/command)", "Interdit"]],
      [2.8, 3.2, 3.2, 4.2, 2.6], title="Matrice ACL de l'architecture sécurisée", src="Vert = autorisé, rouge = interdit ; tout ce qui n'est pas listé est refusé. Source : secure/mosquitto/config/acl.conf.",
      fills={(0, 1): GREEN_FILL, (0, 2): RED_FILL, (0, 3): GREEN_FILL, (0, 4): RED_FILL,
             (1, 1): GREEN_FILL, (1, 2): GREEN_FILL, (1, 3): RED_FILL, (1, 4): RED_FILL,
             (2, 1): RED_FILL, (2, 2): RED_FILL, (2, 3): GREEN_FILL, (2, 4): RED_FILL})
J("**Effet mesuré.** Sans ACL, les sept publications de test P1 à P7 sont toutes acceptées. Avec l'ACL, P3 (esp32-01 → topic d'un autre appareil), P4 (dashboard → télémétrie), P6 (dashboard → commande) et P7 (esp32-01 → commande) sont refusées ; P1, P2 et P5 restent acceptées (`acl-baseline-no-acl.txt`, `acl-hardened.txt`).")
H(2, "8.3 Durcissement et segmentation")
table(["Mesure", "Paramètre", "Faiblesse"], [
    ["Utilisateur non root", "`user: \"1883:1883\"`", "W6"],
    ["Fichiers en lecture seule", "`read_only: true` ; volume dédié, mode 0600", "W6"],
    ["Privilèges réduits", "`cap_drop: ALL`, `no-new-privileges:true`", "Élévation"],
    ["Limites de ressources", "`pids_limit: 100`, `mem_limit: 128m` (non testées sous charge)", "Épuisement"],
    ["Version figée", "Image `eclipse-mosquitto:2.0.22` (tag)", "Dérive de version"],
    ["Trois réseaux Docker", "lab-devices et lab-apps internes ; lab-edge pour le port 8883", "W8"],
], [3.8, 9.0, 3.2], title="Durcissement du conteneur et segmentation", src="Sources : secure/docker-compose.yml, docs/phase4-countermeasures.md.")
J("Les tests d'isolation I1 à I6 et le témoin C1 sont tous conformes (`isolation-tests.txt`) : capteurs et applications joignent le broker ; ils n'atteignent ni Internet, ni le port publié de l'hôte, ni le réseau de l'autre groupe. Sur une infrastructure physique, ces réseaux deviendraient un VLAN IoT et un VLAN applications, sans trafic direct entre eux et avec seulement TCP/8883 autorisé vers le broker (`docs/phase4-network-isolation.md`). Un réseau Docker n'est toutefois pas un VLAN 802.1Q.")

# ----------------------------------------------------------------------------
# 9. VALIDATION ET RÉ-AUDIT
# ----------------------------------------------------------------------------

H(1, "9. Validation et ré-audit (phases 5 et 6)")
H(2, "9.1 Validation fonctionnelle")
J("Les clients légitimes fonctionnent : 2 runs de 30 cycles, 30/30 par mesure, 100,0 %, 0 invalide (`evidence/phase5-validation-secure/subscriber-run1.log`, `run2`). Depuis Kali, le certificat serveur est vérifié (« Verification: OK », TLSv1.3, TLS_AES_256_GCM_SHA384, `kali/01-server-cert-check.txt`). Seuls TLS 1.2 et 1.3 sont acceptés, mais 4 suites CBC restent en TLS 1.2 (`kali/02-tls-params.nmap`).")
H(2, "9.2 Tests négatifs")
table(["ID", "Tentative", "Depuis", "Attendu", "Observé"], [
    ["N1", "Sans certificat client", "Kali", "Refus", "Refusé (exit 7)"],
    ["N2", "CA du laboratoire inconnue", "Kali", "Refus", "Refusé (exit 14)"],
    ["N3", "Certificat auto-signé CN=esp32-01", "Kali", "Refus", "Refusé (exit 7)"],
    ["N4", "CA pirate, CN=esp32-01", "Kali", "Refus", "Refusé (exit 7)"],
    ["N5", "MQTT en clair sur le port TLS", "Kali", "Refus", "Refusé (exit 14)"],
    ["N6", "Certificat expiré de la CA du lab", "Windows", "Refus", "Refusé (« certificate has expired »)"],
    ["N7", "Certificat serveur utilisé comme client", "Windows", "Refus", "Refusé (« unsuitable certificate purpose »)"],
    ["N8", "Certificat dashboard + nom admin/admin", "Windows", "Publication refusée", "Refusé : nom ignoré, publication refusée"],
    ["C1", "Témoin : certificat légitime", "Windows", "Connexion", "Connecté"],
], [1.0, 5.4, 1.8, 2.6, 5.2], title="Tests négatifs N1 à N8 et témoin C1",
    src="Sources : phase5 kali/03-negative-kali.txt, negative-windows.txt, why-N6-N7.txt.", auto_fill_cols=(4,))
callout("**Abonnement interdit : acquitté, mais rien n'est livré.** Le broker répond « GRANTED » à toutes les demandes d'abonnement (S1–S7), y compris celles que l'ACL interdit. L'ACL s'applique à la **livraison** : les tests R2, R3, R4 et R6 donnent « NOT DELIVERED », et R7 ne reçoit aucun message $SYS (`acl-hardened.txt`, `acl-read-hardened.txt`). Ce rapport n'affirme donc pas que les abonnements interdits sont refusés ; il constate que **les messages interdits ne sont pas livrés**.")
H(2, "9.3 Ré-audit : mêmes attaques, même attaquant")
table(["Attaque", "Vulnérable (08/11)", "Sécurisée (23/11)", "Source phase 6"], [
    ["nmap -p- (65 535 ports)", "1883, 9001 ouverts", "8883 seul ouvert", "kali/06-all-ports.nmap"],
    ["Script mqtt-subscribe", "Télémétrie lue", "Échec (« tcp failed »)", "kali/04-mqtt-subscribe.nmap"],
    ["MQTT en clair sur 1883", "Accès anonyme", "Délai dépassé (exit 124)", "kali/05-version-disclosure.txt"],
    ["TLS sans certificat client", "—", "Connexion perdue (exit 7)", "kali/05-version-disclosure.txt"],
    ["Version du broker", "Lisible (2.0.22)", "Non obtenue", "kali/02b-lab-services.nmap"],
    ["Télémétrie forgée", "Acceptée", "Absente des données reçues", "forged-test.csv"],
    ["Capture réseau", "Contenu lisible", "TLS 1.3 chiffré", "secure-mqtt-tls.pcapng"],
], [3.6, 3.4, 4.4, 4.6], title="Ré-audit : comparaison phase 3 / phase 6", auto_fill_cols=())
J("**Réserve :** la commande exacte de la tentative de falsification du 23/11 n'a pas été conservée ; seul son résultat (aucune valeur 99,9 dans `forged-test.csv`) est archivé. La re-démonstration DEMO-03d montre la commande et le refus du broker.")
figure(SHOTS["RA-06-P01"], "Trafic chiffré dans la capture sécurisée (RA-06-P01)", "Trame 109 : enregistrement TLSv1.3 « Application Data » vers 192.168.56.1:8883, dont le contenu n'apparaît que chiffré. Source : `evidence/phase6-audit-secure/Screenshot 2026-11-23 150948.png`. Capture réalisée le 2026-11-23.", width=12.0)
H(2, "9.4 Re-démonstration filmée")
callout("Les captures DEMO proviennent de clips enregistrés le **6 décembre 2026, après l'audit original**. Elles **rejouent** les mêmes commandes, avec en plus un capteur sur une VM séparée, et ne remplacent pas les preuves originales des 8 et 23 novembre. Chaque légende renvoie à la preuve originale correspondante.")
figure(SHOTS["DEMO-03a-P01"], "Balayage de l'architecture sécurisée (DEMO-03a-P01)", "Seul 8883 est ouvert ; le dashboard affiche TLSv1.3, TLS_AES_256_GCM_SHA384 et l'identité « dashboard » lue dans son certificat. Preuve originale : `phase6 kali/02a-port-states.nmap`. Capture réalisée le 2026-12-06.")
figure(SHOTS["DEMO-03c-P01"], "Connexion TLS sans certificat client (DEMO-03c-P01)", "Kali : « The connection was lost », exit 7. Broker : « peer did not return a certificate ». Preuve originale : N1. Capture réalisée le 2026-12-06.")
figure(SHOTS["DEMO-03d-P01"], "Falsification avec un certificat auto-signé (DEMO-03d-P01)", "Kali : exit 7. Broker : « certificate verify failed ». La courbe du dashboard ne présente aucun pic. Preuves originales : N3, `forged-test.csv`. Capture réalisée le 2026-12-06.")

# ----------------------------------------------------------------------------
# 10. AVANT / APRÈS
# ----------------------------------------------------------------------------

H(1, "10. Comparaison avant / après")
J("Seules des valeurs mesurées figurent ici ; aucun indice composite n'est calculé.")
table(["Indicateur", "Vulnérable", "Sécurisée", "Source"], [
    ["Ports TCP ouverts (sur 65 535)", "2 (1883, 9001)", "1 (8883)", "06-all-ports.nmap (phases 3 et 6)"],
    ["PUBLISH au contenu lisible", "15", "0", "tshark sur les deux captures"],
    ["Identifiants lisibles", "1 (admin/admin)", "0", "tshark, AT-06-P01"],
    ["Accès non autorisés aboutis", "5 (T1, T2, T4, T5, T6)", "0 (N1–N8, P3, P4, P6, P7 refusés)", "08-access-tests.txt, 03-negative-kali.txt, negative-windows.txt, acl-hardened.txt"],
    ["Télémétrie forgée", "Acceptée", "Refusée (N3, N4)", "spoof-test.csv, 03-negative-kali.txt"],
    ["Réception légitime", "100,0 %", "100,0 %", "subscriber-run*.log"],
], [4.2, 3.4, 4.0, 4.4], title="Avant / après (valeurs mesurées)",
    fills={(0, 1): RED_FILL, (0, 2): GREEN_FILL, (1, 1): RED_FILL, (1, 2): GREEN_FILL, (2, 1): RED_FILL, (2, 2): GREEN_FILL,
           (3, 1): RED_FILL, (3, 2): GREEN_FILL, (4, 1): RED_FILL, (4, 2): GREEN_FILL})
figure(CH_PORTS, "Ports TCP ouverts sur la cible", "Mesure : `nmap -sS -n -p-` depuis Kali. Sources : `phase3 kali/06-all-ports.nmap` (2026-11-08), `phase6 kali/06-all-ports.nmap` (2026-11-23).", width=10.0)
figure(CH_CAPTURE, "Contenu des captures réseau", "Comptage `tshark -r`. Sources : `phase3 vulnerable-mqtt-clear.pcapng`, `phase6 secure-mqtt-tls.pcapng`.", width=12.0)

# ----------------------------------------------------------------------------
# 11. RISQUES
# ----------------------------------------------------------------------------

H(1, "11. Analyse des risques")
J("Vraisemblance (V) et impact (I) sont notés de 1 à 3 ; la gravité vaut V × I (1–2 faible, 3–4 moyenne, 6–9 élevée). **Ces notes sont l'appréciation de l'auteur** dans le contexte du laboratoire ; seule la colonne « Re-test » est mesurée.")
risk_rows = [
    ["VUL-01", "MQTT en clair", "3", "3", "Élevée", "TLS seul sur 8883", "0 trame MQTT décodée", "4 suites CBC en TLS 1.2"],
    ["VUL-02", "Accès anonyme", "3", "3", "Élevée", "mTLS obligatoire", "N1 refusé", "Vol de certificat client"],
    ["VUL-03", "Compte admin/admin", "3", "3", "Élevée", "Identité = CN", "N8 : nom ignoré", "Clé admin à protéger"],
    ["VUL-04", "ACL permissive", "3", "3", "Élevée", "ACL par identité", "P3, P4, P6, P7 refusés", "Pas de refus explicite d'abonnement"],
    ["VUL-05", "WebSocket 9001", "2", "2", "Moyenne", "Listener supprimé", "9001 filtré", "Aucun identifié"],
    ["VUL-06", "Permissions de fichiers", "1", "2", "Faible", "Non-root, lecture seule", "Non archivé (docs seulement)", "Conteneurs de test en root"],
    ["VUL-07", "$SYS lisible", "3", "1", "Moyenne", "sys_interval 0", "R7 : 0 message", "Aucun identifié"],
    ["VUL-08", "Pas de segmentation", "2", "2", "Moyenne", "3 réseaux Docker", "I1–I6 conformes", "Pas de VLAN 802.1Q"],
    ["VUL-09", "Version divulguée", "3", "1", "Moyenne", "$SYS désactivé, mTLS", "Version non obtenue", "Le certificat révèle CN et organisation"],
    ["VUL-10", "Télémétrie forgée", "3", "3", "Élevée", "mTLS + ACL d'écriture", "N3, N4 refusés", "Élevé si un certificat valide est volé"],
]
rf = {}
for i, rrow in enumerate(risk_rows):
    rf[(i, 4)] = RED_FILL if rrow[4] == "Élevée" else (AMBER_FILL if rrow[4] == "Moyenne" else GREEN_FILL)
    rf[(i, 7)] = RED_FILL if rrow[7].startswith("Élevé") else (GREEN_FILL if rrow[7].startswith("Aucun") else AMBER_FILL)
table(["ID", "Constat", "V", "I", "Gravité", "Correction", "Re-test (mesuré)", "Risque résiduel"],
      risk_rows, [1.4, 2.6, 0.6, 0.6, 1.5, 3.0, 3.1, 3.2], title="Constats VUL-01 à VUL-10",
      src="Sources : docs/phase3-audit-results.md, docs/phase4-countermeasures.md, evidence/phase5-*, evidence/phase6-*.", fills=rf)
J("Aucun risque n'est déclaré éliminé. VUL-10 reste le plus sérieux : l'authentification mutuelle empêche un attaquant **sans** certificat valide de publier, mais un appareil dont la clé serait volée pourrait toujours publier des mesures plausibles sur ses propres topics.")

# ----------------------------------------------------------------------------
# 13. DIFFICULTÉS
# ----------------------------------------------------------------------------

H(1, "12. Difficultés et leçons")
B([
    "**Scans bloqués** : procéder par étapes et borner les scans (`--max-retries 1`, `--host-timeout`).",
    "**Certificat serveur incomplet** : vérifier le SAN et l'usage étendu de tout certificat avant de l'utiliser.",
    "**Horloges** : les synchroniser avant l'audit et noter l'heure de référence, sinon la corrélation entre machines est fragile.",
    "**Visibilité réseau** : une capture ne montre que ce qui passe sur l'interface capturée (les clients en boucle locale y étaient invisibles) ; il faut l'écrire plutôt que généraliser.",
    "**ACL en lecture** : tester la livraison des messages, pas seulement la réponse à l'abonnement.",
])

# ----------------------------------------------------------------------------
# 14. LIMITES
# ----------------------------------------------------------------------------

H(1, "13. Limites et travaux futurs")
B([
    "Pas de matériel réel (ESP32, Raspberry Pi) ; télémétrie synthétique.",
    "Réseaux Docker au lieu de VLAN 802.1Q ; pas de pare-feu à états entre segments.",
    "Pas de révocation de certificats (CRL ou OCSP).",
    "Conteneurs de test exécutés en root (le broker, lui, tourne sous l'utilisateur 1883).",
    "Pas d'IDS : les tentatives sont **bloquées et journalisées, sans alerte automatique**.",
    "Publication refusée non testée pour un client MQTT 3.1.1 ; 4 suites TLS 1.2 en CBC encore acceptées.",
    "AT-02 partiel, AT-05 non réalisé ; limites de ressources non testées sous charge.",
])
J("**Travaux futurs** : matériel réel avec stockage sécurisé des clés ; révocation et rotation des certificats ; signature applicative des messages avec compteur anti-rejeu (contre VUL-10) ; TLS 1.3 uniquement ; envoi des journaux vers un SIEM avec alertes ; tests AT-02 et AT-05 dans une fenêtre dédiée.")

# ----------------------------------------------------------------------------
# 15. CONCLUSION
# ----------------------------------------------------------------------------

H(1, "14. Conclusion")
J("Une configuration Mosquitto permissive expose toute la chaîne IoT. Depuis une machine distincte, l'attaquant voyait 2 services, lisait la version, la télémétrie et le mot de passe en clair, et pouvait injecter une mesure forgée que l'application acceptait.")
J("L'architecture sécurisée réunit une PKI de laboratoire, un listener TLS unique, l'authentification mutuelle, des ACL par identité, un conteneur durci et des réseaux séparés. Rejouées depuis le même attaquant, les mêmes attaques sont refusées : 1 seul port ouvert, aucun MQTT lisible, N1–N8 et P3, P4, P6, P7 refusés. Le service légitime reste intact (100,0 % de réception).")
J("Les risques sont **réduits, pas éliminés**. Restent le vol de certificat, l'absence de signature applicative et de révocation, l'absence d'alerte et une segmentation simulée. Le rapport sépare les preuves originales des 8 et 23 novembre de la re-démonstration du 6 décembre, et signale ce qui n'a pas pu être vérifié.")

# ----------------------------------------------------------------------------
# ANNEXES
# ----------------------------------------------------------------------------

H(1, "Annexes", newpage=True)
H(2, "A. Index des preuves")
table(["ID", "Fichier (sous evidence/)"], [
    ["AT-01", "phase3-audit-vulnerable/kali/01-discovery, 02a, 02b, 06-all-ports (.nmap/.xml), 05-sys-version.txt"],
    ["AT-04", "phase3-audit-vulnerable/kali/08-access-tests.txt, spoof-test.csv"],
    ["AT-06", "phase3-audit-vulnerable/vulnerable-mqtt-clear.pcapng, wireshark-connect-credentials-clear.png (AT-06-P01)"],
    ["P1–P7, S1–S7, R1–R7, I1–I6", "phase4-secure-build/acl-*.txt, isolation-tests.txt"],
    ["N1–N8, C1", "phase5-validation-secure/kali/03-negative-kali.txt, negative-windows.txt, why-N6-N7.txt"],
    ["Ré-audit", "phase6-audit-secure/kali/*.nmap, 05-version-disclosure.txt, forged-test.csv, secure-mqtt-tls.pcapng, Screenshot 2026-11-23 150948.png (RA-06-P01)"],
    ["DEMO-01, 02a, 02e, 03a, 03c, 03d", "Dossier « iot rapport final » (captures de la re-démonstration du 2026-12-06) ; copies dans rapport/figures/"],
], [4.0, 12.0], title="Index des preuves")
H(2, "B. Glossaire")
table(["Terme", "Définition"], [
    ["ACL", "Liste des droits de lecture et d'écriture par identité et par topic."],
    ["Broker", "Serveur MQTT qui reçoit les publications et les distribue aux abonnés."],
    ["CA / CN / SAN", "Autorité de certification / nom du sujet d'un certificat / noms et IP pour lesquels un certificat serveur est valide."],
    ["mTLS", "TLS mutuel : le serveur et le client présentent chacun un certificat."],
    ["Topic", "Adresse hiérarchique d'un message ; + et # sont des jokers. $SYS : topics internes du broker."],
    ["Host-only", "Réseau VirtualBox reliant l'hôte et les VM, sans accès extérieur."],
], [3.0, 13.0], title="Glossaire")
H(2, "C. Bibliographie")
B([
    "OASIS. MQTT Version 3.1.1. OASIS Standard, 2014.",
    "OASIS. MQTT Version 5.0. OASIS Standard, 2019.",
    "Eclipse Foundation. Eclipse Mosquitto — documentation, mosquitto.conf(5). mosquitto.org.",
    "OWASP. Internet of Things Project — OWASP IoT Top 10, 2018.",
    "NIST. SP 800-115 — Technical Guide to Information Security Testing and Assessment, 2008.",
    "NIST. SP 800-52 Rev. 2 — Guidelines for the Selection, Configuration, and Use of TLS Implementations, 2019.",
    "IETF. RFC 8446 — The Transport Layer Security (TLS) Protocol Version 1.3, 2018.",
])

static_list(ANCHOR_FIG, "Figure")
static_list(ANCHOR_TAB, "Tableau")
out = OUT / "Rapport_IoT_Security_Lab.docx"
doc.save(out)
print("saved", out, "figures:", COUNTERS["Figure"], "tables:", COUNTERS["Tableau"])
