from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
import hashlib

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / "presentation" / "qa"
CHARTS = QA / "report_charts"
CHARTS.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "Rapport_Synthese_IoT_Security_Lab.docx"
FONT = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/seguisb.ttf"
NAVY = (12, 39, 72)
BLUE = (31, 111, 173)
TEAL = (0, 150, 136)
RED = (192, 57, 43)
LIGHT = (235, 242, 249)
GREY = (95, 106, 119)


def imgfont(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def draw_bar_chart(path, title, categories, series, ymax, suffix="%"):
    w, h = 1200, 640
    im = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(im)
    f_title = imgfont(30, True)
    f_label = imgfont(18)
    f_val = imgfont(16, True)
    f_legend = imgfont(17)
    d.text((40, 24), title, font=f_title, fill=NAVY)
    left, right, top, bottom = 90, 50, 100, 110
    pw, ph = w - left - right, h - top - bottom
    d.line((left, top + ph, left + pw, top + ph), fill=(120, 130, 140), width=2)
    d.line((left, top, left, top + ph), fill=(120, 130, 140), width=2)
    for i in range(6):
        y = top + ph - int(ph * i / 5)
        val = int(ymax * i / 5)
        d.line((left, y, left + pw, y), fill=(225, 230, 235), width=1)
        d.text((left - 65, y - 10), f"{val}{suffix}", font=f_label, fill=GREY)
    ncat = len(categories)
    nser = len(series)
    group = pw / ncat
    bw = group * 0.7 / nser
    for ci, cat in enumerate(categories):
        gx = left + ci * group + group * 0.15
        for si, (name, values, color) in enumerate(series):
            v = values[ci]
            bh = int(ph * v / ymax) if ymax else 0
            x0 = int(gx + si * bw)
            x1 = int(x0 + bw - 8)
            y0 = top + ph - bh
            d.rectangle((x0, y0, x1, top + ph), fill=color)
            d.text((x0, max(8, y0 - 24)), f"{v}{suffix}", font=f_val, fill=color)
        words = cat.split()
        lines = []
        cur = ""
        for word in words:
            test = f"{cur} {word}".strip()
            if d.textlength(test, font=f_label) > group - 8 and cur:
                lines.append(cur)
                cur = word
            else:
                cur = test
        if cur:
            lines.append(cur)
        ty = top + ph + 12
        for line in lines:
            lw = d.textlength(line, font=f_label)
            d.text((gx + group * 0.35 - lw / 2 - 4, ty), line, font=f_label, fill=(45, 55, 65))
            ty += 22
    lx = left + 10
    ly = h - 42
    for name, values, color in series:
        d.rectangle((lx, ly, lx + 22, ly + 18), fill=color)
        d.text((lx + 30, ly - 3), name, font=f_legend, fill=(45, 55, 65))
        lx += int(d.textlength(name, font=f_legend)) + 75
    im.save(path)


def draw_radar(path, title, labels, vulnerable, secure):
    size = 900
    im = Image.new("RGB", (size, size), "white")
    d = ImageDraw.Draw(im)
    f_title = imgfont(28, True)
    f_label = imgfont(16)
    d.text((40, 24), title, font=f_title, fill=NAVY)
    cx, cy, radius = size // 2, size // 2 + 35, 270
    n = len(labels)
    import math

    def point(i, value):
        angle = -math.pi / 2 + 2 * math.pi * i / n
        r = radius * value / 5
        return (cx + r * math.cos(angle), cy + r * math.sin(angle))

    for level in range(1, 6):
        pts = [point(i, level) for i in range(n)]
        d.line(pts + [pts[0]], fill=(215, 224, 233), width=2)
    for i in range(n):
        d.line((cx, cy, point(i, 5)[0], point(i, 5)[1]), fill=(225, 230, 235), width=1)
    d.polygon([point(i, v) for i, v in enumerate(vulnerable)], fill=(245, 213, 207), outline=RED)
    d.line([point(i, v) for i, v in enumerate(vulnerable)] + [point(0, vulnerable[0])], fill=RED, width=4)
    d.polygon([point(i, v) for i, v in enumerate(secure)], fill=(205, 235, 230), outline=TEAL)
    d.line([point(i, v) for i, v in enumerate(secure)] + [point(0, secure[0])], fill=TEAL, width=4)
    for i, label in enumerate(labels):
        x, y = point(i, 5.75)
        tw = d.textlength(label, font=f_label)
        d.text((x - tw / 2, y - 10), label, font=f_label, fill=(45, 55, 65))
    d.rectangle((70, size - 70, 100, size - 50), fill=(245, 213, 207), outline=RED)
    d.text((112, size - 76), "Architecture vulnérable", font=f_label, fill=(45, 55, 65))
    d.rectangle((400, size - 70, 430, size - 50), fill=(205, 235, 230), outline=TEAL)
    d.text((442, size - 76), "Architecture sécurisée", font=f_label, fill=(45, 55, 65))
    im.save(path)


def draw_evidence_chart(path):
    w, h = 1100, 560
    im = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(im)
    f_title = imgfont(28, True)
    f_label = imgfont(17)
    f_val = imgfont(16, True)
    d.text((40, 24), "Volume de preuves archivées par phase", font=f_title, fill=NAVY)
    labels = ["Phase 1", "Phase 2", "Phase 3", "Phase 4", "Phase 5", "Phase 6"]
    values = [6, 8, 13, 10, 10, 18]
    left, top, bottom = 90, 100, 90
    ph = h - top - bottom
    pw = w - left - 60
    d.line((left, top + ph, left + pw, top + ph), fill=(120, 130, 140), width=2)
    d.line((left, top, left, top + ph), fill=(120, 130, 140), width=2)
    for i in range(5):
        y = top + ph - int(ph * i / 4)
        val = 20 * i // 4
        d.line((left, y, left + pw, y), fill=(225, 230, 235), width=1)
        d.text((left - 45, y - 9), str(val), font=f_label, fill=GREY)
    group = pw / len(labels)
    for i, (lab, val) in enumerate(zip(labels, values)):
        bh = int(ph * val / 20)
        x0 = int(left + i * group + group * 0.28)
        x1 = int(left + i * group + group * 0.72)
        y0 = top + ph - bh
        d.rectangle((x0, y0, x1, top + ph), fill=BLUE)
        d.text((x0 + 6, y0 - 25), str(val), font=f_val, fill=BLUE)
        tw = d.textlength(lab, font=f_label)
        d.text((left + i * group + group / 2 - tw / 2, top + ph + 14), lab, font=f_label, fill=(45, 55, 65))
    im.save(path)


chart_results = CHARTS / "chart_results.png"
chart_radar = CHARTS / "chart_radar.png"
chart_evidence = CHARTS / "chart_evidence.png"
draw_bar_chart(
    chart_results,
    "Phase 5 – Indicateurs de validation",
    ["Réussite\nfonctionnelle", "Messages\ninvalides", "Refus ACL\npublication", "Conformité\nlecture ACL", "Refus tests\nnégatifs"],
    [("Résultat", [100, 0, 100, 100, 100], BLUE)],
    100,
)
draw_radar(
    chart_radar,
    "Maturation de la sécurité – vulnérable vs sécurisée",
    ["Chiffrement", "Authentification", "Contrôle d'accès", "Segmentation", "Non-divulgation", "Intégrité des messages"],
    [0, 1, 0, 0, 0, 0],
    [5, 5, 5, 4, 4, 4],
)
draw_evidence_chart(chart_evidence)


doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.75)
sec.bottom_margin = Inches(0.75)
sec.left_margin = Inches(0.8)
sec.right_margin = Inches(0.8)
sec.header_distance = Inches(0.35)
sec.footer_distance = Inches(0.35)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.font.color.rgb = RGBColor(35, 45, 55)
normal.paragraph_format.space_after = Pt(6)
for name, size, color in [("Title", 28, NAVY), ("Heading 1", 17, NAVY), ("Heading 2", 13, BLUE), ("Heading 3", 11, TEAL)]:
    st = styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(*color)

def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)

def set_cell_text(cell, text, bold=False, color=(35, 45, 55), size=9, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    r = p.add_run(str(text))
    r.font.name = "Calibri"
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = RGBColor(*color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)

def add_table(headers, rows, widths=None, size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        set_cell_text(t.rows[0].cells[i], h, True, (255, 255, 255), size)
        set_cell_shading(t.rows[0].cells[i], "0C2748")
    repeat_header(t.rows[0])
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            set_cell_text(cells[i], val, False, (35, 45, 55), size)
            if ri % 2 == 1:
                set_cell_shading(cells[i], "EBF2F9")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t

def add_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(*GREY)

def add_figure(path, caption, width=6.1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))
    add_caption(caption)

def add_bullets(items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)

def add_code(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor(30, 40, 50)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F2F4F7")
    pPr.append(shd)

def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = paragraph.add_run("Page ")
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor(*GREY)
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)

header = sec.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.LEFT
hr = header.add_run("IoT Security Lab  |  Rapport de synthèse – Phases 1 à 6")
hr.font.size = Pt(8)
hr.font.color.rgb = RGBColor(*GREY)
add_page_number(sec.footer.paragraphs[0])

doc.core_properties.title = "Rapport de synthèse – IoT Security Lab"
doc.core_properties.subject = "Sécurisation d'une chaîne MQTT – phases 1 à 6"
doc.core_properties.author = "IoT Security Lab"
doc.core_properties.keywords = "MQTT, TLS, ACL, Nmap,audit, IoT"

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(60)
r = p.add_run("RAPPORT DE SYNTHÈSE")
r.font.size = Pt(30)
r.font.bold = True
r.font.color.rgb = RGBColor(*NAVY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("IoT Security Lab")
r.font.size = Pt(24)
r.font.bold = True
r.font.color.rgb = RGBColor(*BLUE)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Sécurisation d’une chaîne de télémétrie MQTT\nArchitecture de référence → architecture vulnérable → architecture sécurisée")
r.font.size = Pt(13)
r.font.color.rgb = RGBColor(*GREY)
doc.add_paragraph()
add_table(
    ["Champ", "Valeur"],
    [
        ["Projet", "IoT Security Lab – laboratoire pédagogique de sécurité IoT"],
        ["Périmètre", "Synthèse complète des phases 1 à 6"],
        ["Version", "1.0 – rapport final"],
        ["Date", "23 novembre 2026"],
        ["Statut", "Projet fonctionnel et audit final réalisé"],
        ["Classification", "Usage pédagogique / diffusion interne"],
        ["Confidentialité", "Aucun secret, mot de passe ou clé privée n’est reproduit"],
    ],
    [1.6, 4.9],
)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Ce document est généré à partir des preuves versionnées du dépôt et des résultats d’audit fournis.")
r.italic = True
r.font.size = Pt(9)
r.font.color.rgb = RGBColor(*GREY)
doc.add_page_break()

doc.add_heading("Sommaire", level=1)
for line in [
    "1. Contexte, périmètre et méthodologie",
    "2. Synthèse exécutive",
    "3. Phase 1 – Validation de l’architecture de référence",
    "4. Phase 2 – Inventaire des faiblesses de l’architecture vulnérable",
    "5. Phase 3 – Audit de l’architecture vulnérable",
    "6. Phase 4 – Contremesures et architecture sécurisée",
    "7. Phase 5 – Validation fonctionnelle et tests négatifs",
    "8. Phase 6 – Audit final de l’architecture sécurisée",
    "9. Comparaison avant / après",
    "10. Risques résiduels et limites",
    "11. Recommandations priorisées",
    "12. Conclusion",
    "Annexes – Index des preuves, empreintes et graphiques",
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.add_run(line)
doc.add_page_break()

doc.add_heading("1. Contexte, périmètre et méthodologie", level=1)
doc.add_paragraph(
    "Le laboratoire IoT Security Lab a pour objectif de démontrer, dans un environnement isolé et reproductible, "
    "qu’une chaîne MQTT initialement vulnérable peut être transformée en une architecture sécurisée sans perdre "
    "sa fonctionnalité. Le rapport couvre l’intégralité du projet : mesure de référence, modélisation des faiblesses, "
    "audit d’attaque, mise en œuvre des contremesures, validation fonctionnelle et audit final."
)
doc.add_paragraph(
    "La méthode suit une logique de comparaison contrôlée. La phase 1 établit la ligne de base fonctionnelle. "
    "Les phases 2 et 3 caractérisent l’architecture vulnérable. La phase 4 applique les contremesures. "
    "La phase 5 vérifie que le système sécurisé fonctionne toujours et refuse les accès non autorisés. "
    "La phase 6 réalise un audit final depuis la machine Kali."
)
add_table(
    ["Élément", "Détail"],
    [
        ["Hôte cible", "192.168.56.1 – Docker Desktop / WSL2"],
        ["Machine d’audit", "Kali 192.168.56.101 – Nmap 7.991, Wireshark 4.6.9, mosquitto-clients 2.1.2"],
        ["Broker", "Eclipse Mosquitto 2.0.22 (image épinglée en phase 4)"],
        ["Clients", "Python 3.12.4, paho-mqtt 2.2.0 ; identités esp32-01 et dashboard"],
        ["PKI", "OpenSSL 3.5.9 / 3.6.5, EC P-256, CA de laboratoire"],
        ["Topics", "iot/+/temperature, iot/+/humidity, iot/+/command, $SYS/#"],
        ["Réseaux", "lab-devices (internal), lab-apps (internal), lab-edge (port publié)"],
        ["Période", "8 novembre 2026 (phases 1–5) ; 23 novembre 2026 (phase 6)"],
    ],
    [1.6, 4.9],
)
doc.add_heading("1.1 Limites de simulation", level=2)
add_bullets([
    "L’ESP32 est simulé par un script Python ; aucun firmware ni binaire n’a été analysé.",
    "Le Raspberry Pi est représenté par un conteneur Docker ; aucune émulation ARM n’est réalisée.",
    "Les réseaux Docker sont des ponts logiciels et non des VLAN 802.1Q avec switch et firewall physique.",
    "Les clients Windows et Kali atteignent le broker via le port publié, et non via les réseaux internes.",
    "Les conteneurs de test s’exécutent en root ; le broker sécurisé est durci mais l’hôte Docker ne l’est pas.",
    "Aucune révocation de certificat (CRL/OCSP) n’est implémentée dans le laboratoire.",
])

doc.add_heading("2. Synthèse exécutive", level=1)
doc.add_paragraph(
    "Le projet est fonctionnel de bout en bout. L’architecture sécurisée délivre les mêmes résultats que l’architecture "
    "de référence : deux exécutions de 30 cycles, 60 messages par exécution, 100 % de réception, aucune valeur invalide. "
    "Les identités légitimes se connectent avec un certificat client valable, le broker vérifie la chaîne et le nom DNS, "
    "et les droits d’écriture sont appliqués par identité."
)
doc.add_paragraph(
    "La sécurité a été renforcée sans cassage fonctionnel. Le nombre de ports exposés passe de deux à un ; le MQTT en clair, "
    "les connexions anonymes, le compte faible et le topic joker sont supprimés. L’audit final confirme que le port 8883 "
    "est le seul service accessible, que le certificat est correctement lié au laboratoire, que la version du broker n’est "
    "plus divulguée et que les tentatives de publication forgées sont refusées."
)
add_table(
    ["Indicateur", "Architecture vulnérable", "Architecture sécurisée", "Résultat"],
    [
        ["Ports TCP ouverts", "2 (1883, 9001)", "1 (8883)", "Réduction de 50 %"],
        ["Transport", "MQTT en clair", "TLS 1.2/1.3, mTLS", "Chiffrement et authentification"],
        ["Connexions anonymes", "Acceptées", "Refusées", "W2 corrigée"],
        ["Contrôle d’accès", "Joker # (lecture/écriture)", "ACL par CN", "W4 corrigée"],
        ["Version du broker", "Divulguée (2.0.22)", "Plus lisible anonymement", "W9 corrigée"],
        ["Télémétrie forgée", "Acceptée (seq=999)", "Refusée", "W10 corrigée"],
        ["Validation fonctionnelle", "100 % (référence)", "100 % (sécurisée)", "Aucune régression"],
        ["Tests négatifsPhase 5", "Non applicables", "8 refus conformes", "Comportement attendu"],
    ],
    [1.5, 1.8, 1.9, 1.4],
)
add_figure(chart_results, "Graphique 1 – Indicateurs de validation de la phase 5.")
add_figure(
    ROOT / "presentation" / "qa" / "arch_diagram.png",
    "Figure 1 – Architecture sécurisée : segmentation, broker durci et flux MQTT/TLS.",
)

doc.add_heading("3. Phase 1 – Validation de l’architecture de référence", level=1)
doc.add_paragraph(
    "La phase 1 établit la référence fonctionnelle avant toute modification de sécurité. Elle utilise un broker Mosquitto "
    "local, un producteur simulé et un abonné. Deux exécutions identiques de 30 cycles sont réalisées avec la même graine "
    "aléatoire, afin de vérifier la répétabilité."
)
add_table(
    ["Contrôle", "Critère", "Résultat observé", "Preuve"],
    [
        ["Démarrage broker", "Service sans erreur", "Mosquitto 2.0.22, listener TCP/1883 IPv4 et IPv6", "broker.log"],
        ["Connexion producteur", "Connexion établie", "ESP32-01 connecté à localhost:1883", "publisher-run1/2.log"],
        ["Publication", "60 messages par exécution", "30 cycles × 2 topics, tous confirmés", "publisher-run1.log"],
        ["Réception", "30/30 par métrique", "100,0 %, 0 message invalide", "subscriber-run1.log, validation-run1.csv"],
        ["Répétabilité", "Deux exécutions identiques", "Aucune différence entre run1 et run2", "validation-run1/2.csv"],
        ["Traçabilité", "Échanges visibles", "Connexions, abonnements et publications dans le log", "broker.log"],
    ],
    [1.3, 1.4, 2.3, 1.6],
)
doc.add_paragraph(
    "Conclusion de phase : la chaîne de référence fonctionne parfaitement et sert de baseline. Toute différence observée "
    "ultérieurement pourra donc être attribuée aux contremesures, et non à un défaut fonctionnel initial."
)

doc.add_heading("4. Phase 2 – Inventaire des faiblesses de l’architecture vulnérable", level=1)
doc.add_paragraph(
    "La phase 2 recense les faiblesses attendues de la configuration vulnérable. Les sévérités sont provisionnelles ; "
    "elles seront confirmées ou révisées lors de l’audit de la phase 3."
)
add_table(
    ["ID", "Faiblesse", "Couche", "État Phase 2", "Sévérité"],
    [
        ["W1", "MQTT en clair sur TCP/1883", "Broker", "Configuré, exposition à confirmer", "Élevée"],
        ["W2", "Connexions anonymes acceptées", "Broker", "Observé", "Élevée"],
        ["W3", "Compte administrateur à mot de passe faible (masqué)", "Broker", "Observé", "Élevée"],
        ["W4", "ACL permissive : lecture/écriture sur #", "Broker", "Observé", "Élevée"],
        ["W5", "Listener WebSocket inutile sur 9001", "Exposition", "Port ouvert observé", "Moyenne"],
        ["W6", "Fichiers passwd/acl.conf lisibles par tous", "Système conteneur", "Avertissements au démarrage", "Faible"],
        ["W7", "Topics $SYS lisibles anonymement", "Broker", "Attendu, non encore testé", "Faible"],
        ["W8", "Aucune segmentation logique", "Architecture", "Réseau Docker unique", "Moyenne"],
    ],
    [0.5, 2.6, 1.2, 1.6, 0.8],
)
doc.add_paragraph(
    "Hors périmètre : le firmware ESP32 n’existe pas dans le laboratoire (simulation Python). Aucune vulnérabilité de "
    "firmware n’est donc revendiquée."
)

doc.add_heading("5. Phase 3 – Audit de l’architecture vulnérable", level=1)
doc.add_paragraph(
    "L’audit est réalisé depuis Kali contre l’hôte 192.168.56.1. Il combine découverte réseau, scans de ports, "
    "interrogation anonyme du broker, capture Wireshark et tests d’accès."
)
add_table(
    ["Test", "Outil", "Résultat observé", "Preuve"],
    [
        ["Découverte hôtes", "Nmap -sn", "3 hôtes : .1, .100 (DHCP VirtualBox), .101 (Kali)", "kali/01-discovery.*"],
        ["Ports exposés", "Nmap -p-", "2 ouverts (1883, 9001), 65 533 filtrés, 65,8 s", "kali/06-all-ports.*"],
        ["Port 8883", "Nmap", "Filtré : aucun listener TLS", "kali/02a-port-states.*"],
        ["Service 1883", "Nmap -sV", "Identifié comme mqtt, sans version de banner", "kali/02b-lab-services.*"],
        ["Service 9001", "Nmap -sV", "Non identifié, répond HTTP 403", "kali/02b-lab-services.*"],
        ["Version broker", "mosquitto_sub", "2.0.22 lue sans authentification", "kali/05-sys-version.txt"],
        ["Topics $SYS", "mosquitto_sub", "Statistiques et clients anonymement lisibles", "kali/05-sys-topics.txt"],
        ["Données IoT", "mosquitto_sub", "Télémétrie ESP32-01 lue sans credentials", "kali/07-anonymous-iot-sub.txt"],
        ["Identifiants en clair", "Wireshark", "Compte faible visible dans le paquet CONNECT (trame 87)", "vulnerable-mqtt-clear.pcapng"],
        ["Données en clair", "Wireshark", "Topics et charges JSON lisibles", "mqtt-summary.txt, captures"],
        ["Matrice d’accès", "mqtt_tests.sh", "T1, T2, T4, T5 acceptés ; T3 refusé ; T6 lisible", "kali/08-access-tests.txt"],
        ["Télémétrie forgée", "mosquitto_pub", "seq=999, valeur 99.9 acceptés comme valides", "spoof-test.csv"],
    ],
    [1.3, 1.1, 2.5, 1.7],
)
add_figure(
    ROOT / "presentation" / "assets" / "wireshark-credentials.png",
    "Figure 2 – Capture Wireshark : authentification faible transmise en clair (valeur masquée).",
)
add_figure(
    ROOT / "evidence" / "phase3-audit-vulnerable" / "wireshark-follow-tcp-stream-clear.png",
    "Figure 3 – Suivi de flux TCP : publications MQTT et charges JSON lisibles.",
)
doc.add_heading("5.1 Inventaire confirmé après audit", level=2)
add_table(
    ["ID", "Faiblesse", "Statut après audit"],
    [
        ["W1", "MQTT en clair", "Confirmé : identifiants et charges lisibles dans la capture"],
        ["W2", "Anonymat accepté", "Confirmé : T1, T2, T5"],
        ["W3", "Compte faible", "Confirmé : T4 et identifiants sniffés en clair"],
        ["W4", "Pas de restriction par identité", "Confirmé : T2, T5"],
        ["W5", "Listener 9001 inutile", "Confirmé : ouvert et répond HTTP"],
        ["W6", "Permissions de fichiers", "Confirmé en phase 2"],
        ["W7", "$SYS anonyme", "Confirmé : T6 et fichier 05-sys-topics.txt"],
        ["W8", "Absence de segmentation", "Non encore évaluée à ce stade"],
        ["W9", "Version divulguée", "Confirmé : 2.0.22"],
        ["W10", "Intégrité des messages absente", "Confirmé : forged seq=999 accepté"],
    ],
    [0.5, 2.5, 3.4],
)
doc.add_paragraph(
    "Limites de l’audit : les clients légitimes tournant sur l’hôte, leur trafic reste en loopback ; la capture host-only "
    "ne montre que le trafic Kali. Un premier scan complet avec -sV -sC a été interrompu après 15 minutes sans résultat "
    "et remplacé par des scans étagés. L’horloge Kali était décalée d’environ une heure avant synchronisation NTP."
)

doc.add_heading("6. Phase 4 – Contremesures et architecture sécurisée", level=1)
doc.add_paragraph(
    "La phase 4 transforme l’architecture vulnérable en architecture sécurisée. Les dix faiblesses W1 à W10 sont traitées "
    "par une combinaison de TLS mutuel, d’ACL par identité, de segmentation réseau et de durcissement du conteneur."
)
add_table(
    ["ID", "Contremesure", "Résultat observé"],
    [
        ["W1", "Listener 8883 uniquement, CA de lab, certificat EC P-256 avec SAN", "TLS 1.3 négocié, chaîne et nom vérifiés"],
        ["W2", "allow_anonymous false, require_certificate true", "Client sans certificat refusé"],
        ["W3", "Suppression des comptes mot de passe ; identité = CN du certificat", "Certificat auto-signé usurpant un CN refusé"],
        ["W4", "acl.conf par identité : esp32-01, dashboard, admin", "4 publications interdites refusées, lectures conformes"],
        ["W5", "Retrait de 1883 et 9001 ; publication only sur 8883", "1883 et 9001 timeout depuis Kali"],
        ["W6", "Volume 1883:1883, mode 0600, lecture seule, capabilities droppées", "Vérifié par id, touch et docker inspect"],
        ["W7", "sys_interval 0 et aucun droit de lecture $SYS", "R7 : 0 message $SYS reçu"],
        ["W8", "Réseaux lab-devices, lab-apps (internal) et lab-edge", "Tests d’isolement I1–I6 et contrôle C1"],
        ["W9", "$SYS désactivé et illisible", "Plus de version lisible anonymement"],
        ["W10", "mTLS et droits d’écriture par appareil", "Tentatives d’usurpation refusées"],
    ],
    [0.5, 3.0, 2.9],
)
doc.add_heading("6.1 Paramètres clés de l’architecture sécurisée", level=2)
add_table(
    ["Élément", "Valeur / comportement"],
    [
        ["Image", "eclipse-mosquitto:2.0.22, épinglée par empreinte"],
        ["Listener", "8883 sur 127.0.0.1 et 192.168.56.1 ; require_certificate true"],
        ["Autorisation", "allow_anonymous false ; use_identity_as_username true"],
        ["ACL", "esp32-01 écrit ses topics, dashboard lit la télémétrie, admin écrit les commandes"],
        ["Durcissement", "utilisateur 1883:1883, lecture seule, cap_drop ALL, no-new-privileges"],
        ["Limites", "pids_limit 100, mem_limit 128m, max_packet_size 4096"],
        ["Réseaux", "lab-devices et lab-apps internal ; lab-edge pour le port publié"],
    ],
    [1.5, 5.0],
)
doc.add_heading("6.2 Transposition réseau", level=2)
add_table(
    ["Élément laboratoire", "Réseau Docker", "Équivalent physique"],
    [
        ["Capteurs simulés", "lab-devices (internal)", "VLAN IoT sans internet ni trafic latéral"],
        ["Tableau de bord", "lab-apps (internal)", "VLAN applications"],
        ["Broker", "lab-devices + lab-apps + lab-edge", "Serveur dans un segment de services"],
        ["Port 8883 publié", "lab-edge", "Règle firewall depuis le segment d’accès"],
    ],
    [1.7, 2.3, 2.6],
)
doc.add_paragraph(
    "Politique proposée en environnement physique : défaut deny entre VLAN ; IoT et Applications vers broker en TCP/8883 "
    "uniquement ; aucun trafic direct IoT ↔ Applications ; accès administration depuis un VLAN dédié ; machine d’audit "
    "autorisée uniquement pendant les fenêtres de test."
)
doc.add_heading("6.3 Risques résiduels identifiés en phase 4", level=2)
add_bullets([
    "Un certificat et sa clé volés permettent encore de publier des données valides sur les topics de l’identité ; les messages ne sont pas signés au niveau applicatif.",
    "Aucune révocation de certificat (CRL/OCSP) n’est implémentée ; validité d’un an.",
    "Un abonnement interdit est acquitté par le broker ; le refus réel se produit à la livraison.",
    "Les conteneurs de test s’exécutent en root et les réseaux Docker ne sont pas des VLAN 802.1Q.",
    "Aucun mécanisme automatisé de mise à jour de l’image n’est prévu.",
])

doc.add_heading("7. Phase 5 – Validation fonctionnelle et tests négatifs", level=1)
doc.add_paragraph(
    "La phase 5 répond à deux questions : l’architecture sécurisée fonctionne-t-elle toujours, et refuse-t-elle les accès "
    "non autorisés ? Les résultats sont positifs sur les deux plans."
)
add_table(
    ["Test", "Attendu", "Observé", "Preuve"],
    [
        ["Connexion certificat valide", "Acceptée", "esp32-01 et dashboard connectés ; CN visible dans le log", "broker-secure.log"],
        ["Vérification certificat serveur", "Chaîne et nom vérifiés", "Verification OK, TLS 1.3, TLS_AES_256_GCM_SHA384", "kali/01-server-cert-check.txt"],
        ["Publication légitime", "Réussite", "2 × 30 cycles × 2 topics, 60 OK et 0 non confirmé par exécution", "publisher-run1/2.log"],
        ["Réception autorisée", "30/30 par métrique", "100 %, 0 invalide, séries identiques à la référence", "subscriber-run*.log, run1/2.csv"],
        ["Fonctionnement segmenté", "Transparence", "lab-devices → broker → lab-apps", "isolation-tests.txt"],
        ["Paramètres TLS", "Suites fortes", "TLS 1.2/1.3 uniquement, suites notées A", "kali/02-tls-params.nmap"],
    ],
    [1.4, 1.2, 2.4, 1.5],
)
doc.add_heading("7.1 Tests négatifs", level=2)
add_table(
    ["Catégorie", "Résultat", "Détail"],
    [
        ["Certificat invalide / non fiable", "Refusé", "Auto-signé, CA rogue, certificat expiré, mauvais purpose"],
        ["Client sans certificat", "Refusé", "Le broker ne reçoit pas de certificat client"],
        ["Client sans CA lab", "Refusé", "Le client refuse le certificat serveur"],
        ["MQTT en clair sur 8883", "Refusé", "Aucune session MQTT non TLS"],
        ["Publication hors ACL", "Refusée", "P3, P4, P6, P7 : Not authorized, non livrée"],
        ["Lecture hors ACL", "Conforme", "R2, R3, R4, R6, R7 : rien livré malgré ACK MQTT"],
        ["Identité usurpée via credentials", "Refusée", "Le CN du certificat prime ; publication admin refusée"],
    ],
    [1.8, 1.0, 3.7],
)
doc.add_paragraph(
    "Le détail des limites est conservé : le premier essai du tableau de bord lors du run 1 a été interrompu ; "
    "Docker Desktop ouvre une connexion TCP qui se ferme avant le handshake TLS (« unexpected eof »), ce qui n’est pas "
    "une attaque ; les journaux ne permettent pas d’attribuer chaque ligne Kali à un test précis en raison des rafales "
    "et des retries automatiques."
)

doc.add_heading("8. Phase 6 – Audit final de l’architecture sécurisée", level=1)
doc.add_paragraph(
    "L’audit final est réalisé le 23 novembre 2026 depuis Kali 192.168.56.101 contre le broker sécurisé 192.168.56.1. "
    "Les preuves textuelles de cette phase sont versionnées dans les commits d6dec49 et d0e682c."
)
add_table(
    ["Élément", "Valeur"],
    [
        ["Horodatage Kali", "Mon Nov 23 08:38:55 AM EST 2026"],
        ["Cible", "192.168.56.1 – Mosquitto 2.0.22 TLS"],
        ["Source", "Kali 192.168.56.101"],
        ["Outils", "Nmap 7.991, mosquitto-clients 2.1.2, OpenSSL"],
        ["Preuves", "captures, pcaps, résumés TLS, sorties Nmap, test de forged telemetry"],
    ],
    [1.5, 5.0],
)
add_table(
    ["Contrôle", "Résultat final", "Interprétation"],
    [
        ["Découverte", "3 hôtes actifs : .1, .100, .101", "Périmètre stable"],
        ["Scan complet", "1 port ouvert (8883), 65 534 filtrés, 65,95 s", "Surface réduite vs phase 3"],
        ["Ports 1883 / 9001", "Filtrés", "Anciens services supprimés"],
        ["Certificat serveur", "CN=mosquitto-lab, SAN inclut 192.168.56.1", "Identité serveur et SAN cohérents"],
        ["Émetteur", "IoT Lab Root CA", "CA de laboratoire"],
        ["Algorithme", "EC 256, ecdsa-with-SHA256", "Cryptographie conforme"],
        ["Validité", "08/11/2026 → 08/11/2027", "Certificat valide pendant la fenêtre d’audit"],
        ["Empreinte SHA-256", "9013 b2bc 0afb … 6f4c", "Traçabilité du certificat"],
        ["Version broker", "Non lisible anonymement", "W9 corrigée"],
        ["Script mqtt-subscribe", "Erreur tcp failed", "Aucune session MQTT anonyme exploitable"],
        ["Connexion sans CA", "Error: Protocol error", "Vérification côté client requise"],
        ["Connexion sans certificat client", "Error: The connection was lost", "mTLS appliquée"],
    ],
    [1.6, 2.4, 2.5],
)
doc.add_heading("8.1 Test de télémétrie forgée", level=2)
doc.add_paragraph(
    "Le test suivant a été exécuté depuis le répertoire ~/audit/phase6-secure de la machine Kali. Il tente de publier "
    "un message seq=999 avec une valeur de température de 99.9, d’abord avec un certificat auto-signé usurpant le CN esp32-01, "
    "puis sans certificat client."
)
add_code(
    "cd ~/audit/phase6-secure\n"
    "openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout self.key -out self.crt -subj \"/CN=esp32-01\" -days 1 2>/dev/null\n"
    "MSG='{\"device_id\": \"ESP32-01\", \"seq\": 999, \"temperature\": 99.9, \"timestamp\": \"2026-11-23T12:00:00\"}'\n"
    "echo \"--- forged cert, CN esp32-01 ---\"; timeout 10 mosquitto_pub -h 192.168.56.1 -p 8883 --cafile ~/audit/ca.crt --cert self.crt --key self.key -t iot/esp32-01/temperature -m \"$MSG\"; echo \"exit: $?\"\n"
    "echo \"--- no certificate ---\"; timeout 10 mosquitto_pub -h 192.168.56.1 -p 8883 --cafile ~/audit/ca.crt -t iot/esp32-01/temperature -m \"$MSG\"; echo \"exit: $?\"\n"
    "--- forged cert, CN esp32-01 ---\n"
    "Error: The connection was lost\n"
    "exit: 7\n"
    "--- no certificate ---\n"
    "Error: The connection was lost\n"
    "exit: 7"
)
doc.add_paragraph(
    "Lecture : dans les deux cas, la publication forgée n’aboutit pas. Le certificat auto-signé est rejeté parce qu’il "
    "n’est pas signé par l’autorité de certification du laboratoire ; l’absence de certificat client empêche l’établissement "
    "de la session mTLS. Le comportement observé en phase 3 (acceptation de seq=999) n’est donc plus reproductible sur "
    "l’architecture sécurisée. Ce résultat confirme la correction de W10 au niveau du transport et de l’identité."
)
doc.add_paragraph(
    "Le fichier forged-test.csv archivé contient uniquement les trois messages légitimes seq=1 à seq=3 de la séquence de "
    "contrôle ; il ne constitue pas la preuve du refus. La preuve du refus est la sortie Kali ci-dessus et le fichier "
    "secure-mqtt-tls-clientid-rejected.pcapng."
)
add_figure(
    ROOT / "evidence" / "phase6-audit-secure" / "Screenshot 2026-11-23 150948.png",
    "Figure 4 – Capture d’audit final 150948 : découverte et exposition des ports.",
)
add_figure(
    ROOT / "evidence" / "phase6-audit-secure" / "Screenshot 2026-11-23 151035.png",
    "Figure 5 – Capture d’audit final 151035 : contrôle TLS et certificat du serveur.",
)
add_figure(
    ROOT / "evidence" / "phase6-audit-secure" / "Screenshot 2026-11-23 151210.png",
    "Figure 6 – Capture d’audit final 151210 : tests de publication et comportements de refus.",
)

doc.add_heading("9. Comparaison avant / après", level=1)
add_table(
    ["Dimension", "Vulnérable", "Sécurisé", "Effet"],
    [
        ["Exposition réseau", "1883 et 9001 ouverts", "8883 seulement", "Surface d’attaque divisée par deux"],
        ["Confidentialité", "Paquets MQTT en clair", "TLS 1.2/1.3", "Écoutes rendues inexploitables"],
        ["Authentification", "Anonymat + compte faible", "Certificat client signé par la CA", "Identité forte"],
        ["Autorisation", "Topic # pour tous", "ACL par CN", "Principe du moindre privilège"],
        ["Information", "Version et $SYS lisibles", "Version masquée, $SYS désactivé", "Moins de reconnaissance"],
        ["Intégrité", "seq=999 accepté", "Publication forgée refusée", "W10 corrigée"],
        ["Isolation", "Réseau unique", "3 réseaux dont 2 internal", "Lateralité réduite"],
        ["Fonctionnalité", "100 %", "100 %", "Aucune régression"],
    ],
    [1.3, 1.7, 1.9, 1.7],
)
add_figure(chart_radar, "Graphique 2 – Maturation comparée des six dimensions de sécurité.")
doc.add_paragraph(
    "La lecture du graphique ne doit pas être interprétée comme une quantification absolue de risque. Les scores sont une "
    "représentation pédagogique des résultats qualitatifs observés : 0 correspond à l’absence de contrôle, 5 à un contrôle "
    "implémenté et vérifié. La segmentation et la non-divulgation sont notées 4 car des limites de simulation subsistent."
)

doc.add_heading("10. Risques résiduels et limites", level=1)
add_table(
    ["Risque / limite", "Impact", "Mesure proposée"],
    [
        ["Vol d’un certificat valide", "Publication légitime avec identité compromise", "Signer les messages au niveau applicatif ; stocker les clés dans un TPM/HSM"],
        ["Absence de CRL/OCSP", "Certificat compromis non révoqué", "Mettre en place une CRL ou OCSP et un processus de révocation"],
        ["Conteneurs de test root", "Élevation possible dans le laboratoire", "Exécuter tous les conteneurs avec un utilisateur non root"],
        ["Docker bridge ≠ VLAN", "Pas de preuve d’isolement physique", "Reproduire sur switch avec VLAN 802.1Q et firewall states"],
        ["Pas de signature applicative", "Intégrité limitée au canal TLS", "Ajouter HMAC ou signature par message"],
        ["Mise à jour manuelle", "Dérive de version", "Épingler et surveiller les mises à jour de l’image Mosquitto"],
        ["Horloge Kali initialement décalée", "Timestamps d’audit peu fiables", "Synchroniser NTP avant toute campagne"],
    ],
    [2.0, 2.2, 2.3],
)

doc.add_heading("11. Recommandations priorisées", level=1)
add_table(
    ["Priorité", "Action", "Justification", "Effort"],
    [
        ["P1", "Signer chaque message IoT avec une clé par appareil", "Couvre le vol de certificat valide", "Moyen"],
        ["P1", "Implémenter CRL ou OCSP", "Permet la révocation effective", "Moyen"],
        ["P1", "Exécuter tous les conteneurs en non root", "Réduit l’impact d’une compromission", "Faible"],
        ["P2", "Reproduire l’architecture sur VLAN physiques", "Valide l’isolement réel", "Élevé"],
        ["P2", "Ajouter une supervision des tentatives refusées", "Détection et corrélation des attaques", "Moyen"],
        ["P2", "Automatiser la vérification des empreintes d’image", "Évite la dérive de supply chain", "Faible"],
        ["P3", "Tester MQTT 5 pour les codes de refus explicites", "Améliore la lisibilité côté client", "Faible"],
        ["P3", "Documenter la procédure de rotation de CA", "Prépare la maintenance à long terme", "Moyen"],
    ],
    [0.7, 2.5, 2.3, 0.9],
)

doc.add_heading("12. Conclusion", level=1)
doc.add_paragraph(
    "Le projet IoT Security Lab est complet et opérationnel. Les six phases ont produit des résultats cohérents : la "
    "référence fonctionne à 100 %, l’architecture vulnérable a été auditée et caractérisée, dix faiblesses ont été traitées, "
    "l’architecture sécurisée conserve une fonctionnalité identique et l’audit final confirme la réduction de la surface "
    "d’exposition ainsi que le refus des tentatives d’usurpation et de télémétrie forgée."
)
doc.add_paragraph(
    "Le résultat le plus important est l’absence de régression fonctionnelle : la sécurité ajoutée (TLS mutuel, ACL, "
    "segmentation, durcissement) n’a pas diminué la qualité du service. Le système livré constitue une base solide pour "
    "une transposition pédagogique vers des environnements IoT plus réalistes, sous réserve des recommandations de la "
    "section 11."
)
doc.add_page_break()

doc.add_heading("Annexe A – Index des preuves", level=1)
add_table(
    ["Phase", "Emplacement", "Contenu"],
    [
        ["Phase 1", "docs/phase1-validation.md, evidence/phase1-reference/", "Logs broker, producteur, abonné, CSV de validation"],
        ["Phase 2", "docs/phase2-weakness-inventory.md, evidence/phase2-validation-vulnerable/", "Configuration vulnérable, inventaire W1–W8"],
        ["Phase 3", "docs/phase3-audit-results.md, evidence/phase3-audit-vulnerable/", "Scans Nmap, captures Wireshark, tests d’accès, spoof-test.csv"],
        ["Phase 4", "docs/phase4-countermeasures.md, docs/phase4-network-isolation.md", "Configuration sécurisée, ACL, tests d’isolement, empreintes"],
        ["Phase 5", "docs/phase5-validation.md, evidence/phase5-validation-secure/", "Validation fonctionnelle, tests négatifs, paramètres TLS"],
        ["Phase 6", "evidence/phase6-audit-secure/", "Captures, pcaps, résumés TLS, sorties Nmap, forged-test.csv"],
    ],
    [0.9, 2.8, 2.8],
)
doc.add_heading("Annexe B – Empreintes des fichiers sécurisés", level=1)
add_table(
    ["Fichier", "SHA-256"],
    [
        ["secure/docker-compose.yml", "364131BAE0E2E44E7C2D5705579C6188CB7B3192031F6C2735472CE269D660C7"],
        ["secure/mosquitto/config/mosquitto.conf", "0607163467A6240EA04BCBA5AE8BD1EFE5660BD58BEA24012AECBD8EA7C74A04"],
        ["secure/mosquitto/config/acl.conf", "4CCD3FA3BD7E143C4E75EBAA97202EE5A68DE437A2FD6F261D55C620D2D96C1B"],
        ["secure/provision.ps1", "6103DF1199EFD75923E0D943AC4F185989ECA3F726824C96F005026DBB4ED605"],
    ],
    [2.3, 4.2],
    size=8,
)
doc.add_heading("Annexe C – Volume des preuves", level=1)
add_figure(chart_evidence, "Graphique 3 – Nombre d’éléments de preuve archivés par phase.")
doc.add_paragraph(
    "Les graphiques de ce rapport ont été générés à partir des résultats décrits dans les sections précédentes. "
    "Ils sont conservés au format PNG dans presentation/qa/report_charts/ afin de garantir la reproductibilité."
)
doc.add_heading("Annexe D – Glossaire", level=1)
add_table(
    ["Terme", "Définition"],
    [
        ["mTLS", "TLS mutuel : le serveur et le client présentent chacun un certificat"],
        ["ACL", "Liste de contrôle d’accès appliquée aux topics MQTT"],
        ["CA", "Autorité de certification qui signe les certificats du laboratoire"],
        ["CN", "Common Name du certificat, utilisé ici comme identité MQTT"],
        ["SAN", "Subject Alternative Name : noms DNS/IP autorisés pour le certificat serveur"],
        ["$SYS", "Topics internes Mosquitto exposant des statistiques du broker"],
        ["Internal network", "Réseau Docker sans accès direct à l’hôte ou à l’internet"],
        ["mTLS refusal", "Refus de session avant tout échange MQTT lorsque le certificat client est absent ou invalide"],
    ],
    [1.4, 5.1],
)

doc.save(OUT)
sha = hashlib.sha256(OUT.read_bytes()).hexdigest().upper()
print(f"SAVED: {OUT}")
print(f"SIZE: {OUT.stat().st_size}")
print(f"SHA256: {sha}")
