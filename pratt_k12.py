"""The three K-12 brochures, July 2019, cut from the emailed PDFs with every student's name and age removed.

python3 pratt_k12.py saturday.pdf dice.pdf scholars.pdf   writes assets/pratt/k12-NAME-{poster,text}-{600,1200,1800}.webp"""
import re, sys
import fitz
from PIL import Image

NAMES = ("saturday", "dice", "scholars")
WIDTHS = (600, 1200, 1800)


def lines(page):
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            yield fitz.Rect(l["bbox"]), "".join(s["text"] for s in l["spans"]).strip()


for name, path in zip(NAMES, sys.argv[1:4]):
    doc = fitz.open(path)
    for n, p in enumerate(doc):
        for box, t in list(lines(p)):
            if re.search(r"^(Image on .*|[A-Z][a-z]+ [A-Z][a-z]+), Age \d+$", t):
                p.add_redact_annot(box + (1, 2, -1, -2), fill=False)
        p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
        assert not any(re.search(r", Age \d+$", t) for _, t in lines(p)), (name, n)
        poster = n == (1 if name == "scholars" else 0)
        z = 1800 / p.rect.width
        m = p.get_pixmap(matrix=fitz.Matrix(z, z))
        im = Image.frombytes("RGB", (m.width, m.height), m.samples)
        for w in WIDTHS:
            im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(
                f"assets/pratt/k12-{name}-{'poster' if poster else 'text'}-{w}.webp", quality=88, method=5)
        print(name, n, im.size)
