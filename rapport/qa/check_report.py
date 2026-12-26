# -*- coding: utf-8 -*-
"""Contrôles QA du rapport : images, légendes, secrets, phrases interdites, nombres traçables."""
import re
import sys
from pathlib import Path
from docx import Document
from docx.shared import Cm

R = Path(__file__).resolve().parent.parent
doc = Document(R / "Rapport_IoT_Security_Lab.docx")
audit = (R / "AUDIT_RAPPORT.md").read_text(encoding="utf-8")

texts = [p.text for p in doc.paragraphs]
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            texts.append(c.text)
full = "\n".join(texts)

problems = []
# 1. images dans la largeur utile, >= moitié
usable = Cm(16).emu
for sh in doc.inline_shapes:
    if sh.width > usable + 10:
        problems.append(f"image trop large: {sh.width/360000:.1f} cm")
    if sh.width < usable / 2:
        problems.append(f"image < moitié largeur: {sh.width/360000:.1f} cm")
print("images:", len(doc.inline_shapes))

# 2. légendes
figs = [p for p in doc.paragraphs if p.style.name == "Caption" and p.text.startswith("Figure")]
tabs = [p for p in doc.paragraphs if p.style.name == "Caption" and p.text.startswith("Tableau")]
print("figure captions:", len(figs), "table captions:", len(tabs), "tables:", len(doc.tables))
if len(figs) != len(doc.inline_shapes):
    problems.append("nb légendes figure != nb images")
for p in figs:
    if "Source" not in p.text and "source" not in p.text and "Preuve" not in p.text:
        problems.append("légende sans source: " + p.text[:80])

# 3. secrets / emails
for pat, label in [(r"[\w.+-]+@[\w-]+\.[\w.]+", "email"), (r"BEGIN (EC |RSA )?PRIVATE KEY", "clé privée"),
                   (r"-----BEGIN", "bloc PEM")]:
    for m in re.finditer(pat, full):
        problems.append(f"{label}: {m.group(0)[:40]}")

# 4. phrases interdites
for pat in [r"radar", r"\bscore\b", r"maturité", r"8 refus conformes", r"éliminé(?!e?s? »)", r"\bcorrigée?s?\b"]:
    for m in re.finditer(pat, full, flags=re.I):
        ctx = full[max(0, m.start() - 60): m.end() + 40].replace("\n", " ")
        problems.append(f"phrase à vérifier « {m.group(0)} » : …{ctx}…")

# 5. nombres traçables : chaque nombre à 2+ chiffres présent dans AUDIT_RAPPORT ou sources
nums = set(re.findall(r"(?<![\w.])\d{2,}(?:[.,]\d+)?(?![\w])", full))
allowed_extra = set()
for src in ["docs", "evidence", "secure", "vulnerable", "reference", "src", "audit"]:
    pass
missing = []
corpus = audit
for f in list((R.parent / "docs").glob("*.md")) + list((R.parent / "evidence").rglob("*.txt")) + \
        list((R.parent / "evidence").rglob("*.nmap")) + list((R.parent / "secure").rglob("*.yml")) + \
        list((R.parent / "secure").rglob("*.conf")) + list((R.parent / "secure").rglob("*.cnf")) + \
        []:
    try:
        corpus += f.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        pass
corpus_n = corpus.replace(",", ".")
for n in sorted(nums):
    if n.replace(",", ".") not in corpus_n and n not in audit:
        missing.append(n)
print("nombres sans source directe:", missing)

print("\n".join(problems) if problems else "aucun problème bloquant")
