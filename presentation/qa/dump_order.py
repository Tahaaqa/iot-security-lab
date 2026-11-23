import docx
import io
from docx.oxml.ns import qn

path = r"C:\Users\benzo\Documents\iot-security-lab\Etape_3_Guide_detaille_Documentation_technique.docx"
d = docx.Document(path)
out = io.open(r"C:\Users\benzo\Documents\iot-security-lab\presentation\qa\body_order.txt", "w", encoding="utf-8")
pi = 0
ti = 0
for el in d.element.body.iterchildren():
    if el.tag == qn("w:p"):
        # find matching paragraph object by index
        p = d.paragraphs[pi] if pi < len(d.paragraphs) else None
        text = p.text if p is not None else ""
        out.write(f"P{pi}: {text[:100]}\n")
        pi += 1
    elif el.tag == qn("w:tbl"):
        out.write(f"TABLE {ti}: rows={len(d.tables[ti].rows)}\n")
        ti += 1
out.close()
print("paras", pi, "tables", ti)
