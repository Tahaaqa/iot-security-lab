from pptx import Presentation
from pptx.util import Emu
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
TARGET = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "IoT_Security_Lab.pptx"
prs = Presentation(TARGET)
SW, SH = prs.slide_width, prs.slide_height
print(f"slides={len(prs.slides)} size={SW/914400:.3f}x{SH/914400:.3f}")

issues = []
for idx, slide in enumerate(prs.slides, 1):
    pics = 0
    oob = 0
    min_pt = 999
    texts = []
    for sh in slide.shapes:
        if sh.shape_type == 13:
            pics += 1
        try:
            if sh.left < -10000 or sh.top < -10000 or sh.left + sh.width > SW + 10000 or sh.top + sh.height > SH + 10000:
                oob += 1
        except Exception:
            pass
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if r.text.strip():
                        texts.append(r.text)
                        if r.font.size:
                            min_pt = min(min_pt, r.font.size.pt)
    note = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
    words = len(re.findall(r"\S+", note))
    has_src = "Source :" in note
    body = " ".join(texts)
    print(f"{idx:02d} shapes={len(slide.shapes):02d} pics={pics} oob={oob} minpt={min_pt if min_pt < 999 else '-'} notes={words}w src={has_src} chars={len(body)}")
    if oob:
        issues.append(f"slide {idx}: {oob} out of bounds")
    if idx not in (1, 26):
        if not note:
            issues.append(f"slide {idx}: missing notes")
        elif not has_src:
            issues.append(f"slide {idx}: notes without Source")
        elif not (80 <= words <= 150):
            issues.append(f"slide {idx}: notes {words} words")
    if idx in (11, 12) and pics != 1:
        issues.append(f"slide {idx}: expected 1 picture, got {pics}")
    for bad in ("__PART", "None", "\ufffd"):
        if bad in body:
            issues.append(f"slide {idx}: body contains {bad!r}")

print("ISSUES:", len(issues))
for it in issues:
    print(" -", it)
