"""See you later (До скорой встречи!), Sasha Sedelnikov's photobook: the spreads cut from Polina's own print files.

The black and white pages are the 300 dpi exports of the print document (January 2015); the colour plates are the
photographs linked in "colour print.indd". Each spread is trimmed to the bound book, 240 x 197 mm. The colour plates
are single leaves bound between the black and white ones: PLATES pairs each with the page it faces in the scans of
the real copy. The cover is the scan. The files stay outside the repo; run again only to recut:
python3 sedelnikov_pages.py <"seeu printprint print3 Folder"> <"Sedelnikov" folder with пляж and "See You Later">"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sasha-sedelnikov", "book")
PT = 3497 / 839.528                                  # px of an export to a point of the document
PW, PH = round(340.16 * PT), round(558.43 * PT)      # a page of 120 x 197 mm
# Held back: spreads with nude or undressed people.
HELD = {6, 13, 16, 18, 27, 30, 33, 35, 40, 44, 45, 49, 61, 64, 69, 71, 76, 77, 79, 80, 82, 87}
# export: [(left, right)], a number is that half of the export, a name is a plate (turned so many degrees)
PLATES = {5: [(("01090236", 270), 5)], 15: [(15, ("01100258", 0)), (("01090232", 90), 15)], 25: [(("01090432", 90), 25)],
          34: [(("01100659", 90), 34)], 56: [(("01100655", 90), 56)], 75: [(75, ("01090362", 90))]}
ORDER = [s for n in range(2, 89) if n not in HELD for s in PLATES.get(n, [(n, n)])]

def page(src, right, book, photos):
    if isinstance(src, tuple):
        im = ImageOps.exif_transpose(Image.open(os.path.join(photos, "пляж", src[0] + ".JPG")).convert("RGB")).rotate(src[1], expand=True)
        return ImageOps.fit(im, (PW, PH), Image.LANCZOS)
    im = Image.open(os.path.join(book, f"seeu printprint print3{src}.jpg")).convert("RGB")
    x, y = im.width // 2 - (0 if right else PW), (im.height - PH) // 2
    return im.crop((x, y, x + PW, y + PH))

def cut(job):
    i, (l, r), book, photos = job
    im = Image.new("RGB", (2 * PW, PH), "white")
    im.paste(page(l, False, book, photos), (0, 0)); im.paste(page(r, True, book, photos), (PW, 0))
    for w in (1100, 2200): im.resize((w, round(w * PH / PW / 2)), Image.LANCZOS).save(f"{OUT}/spread-{i:02d}-{w}.webp", quality=80, method=5)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(6) as p: list(p.map(cut, [(i, s, *sys.argv[1:3]) for i, s in enumerate(ORDER, 1)]))
    print(len(ORDER))
