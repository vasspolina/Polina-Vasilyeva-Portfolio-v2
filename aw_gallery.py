"""The bodywear stores on the Alexander Wang page: three columns of whole photographs, each at its own shape, ending on one line.

    python3 aw_gallery.py     writes the trimmed photographs (assets/alexander-wang/shop-*.webp)
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); D = "assets/alexander-wang/"
# file: source, cut (left, top, right, bottom) off scan edges and the screen it was saved from, alt
SHOP = {"cases": ("carpet-cases-1633", (3, 3, 3, 3), "Glass-front bodywear cases on red carpet under a mirrored ceiling"),
        "case": ("display-case-1329", (4, 112, 4, 126), "White bodywear cooler stocked with boxes, bags and milk cartons"),
        "store": ("carpet-store-2384", (18, 8, 4, 4), "Bodywear case between clothing rails on red carpet"),
        "units": ("retail-units-1636", (3, 3, 4, 4), "Two bodywear coolers with packs on lit shelves"),
        "platform": ("retail-platform-1650", (3, 3, 3, 3), "Tiered white platform with packs on red trays, seen from the front"),
        "tiers": ("retail-tiers-1633", (6, 4, 6, 6), "Tiered white platform with packs on red trays, seen from the side"),
        "trays": ("retail-display-trays-1329", (4, 112, 4, 140), "Boxes, bags and milk cartons on red trays"),
        "shelf": ("b020-2260", (3, 3, 3, 3), "Cooler shelves filled with bags, boxes and milk cartons")}
COLS = (("cases", "case"), ("store", "units", "platform", "tiers"), ("trays", "shelf"))

def size(n):
    from PIL import Image
    with Image.open(f"{HERE}/{D}shop-{n}-1200.webp") as i: return i.size

def html(r, ver):
    out = ""
    for c in COLS:
        s = {n: size(n) for n in c}; tall = sum(h / w for w, h in s.values())
        out += f'<div style="--w:{1 / tall:.4f};--b:{(4 - len(c)) * 10 / tall:.2f}px">' + "".join(
            f'<img src="{r}{D}shop-{n}-700.webp?v={ver}" srcset="{r}{D}shop-{n}-700.webp?v={ver} 700w, {r}{D}shop-{n}-1200.webp?v={ver} 1200w" sizes="(max-width: 700px) 46vw, 33vw" width="{s[n][0]}" height="{s[n][1]}" alt="{SHOP[n][2]}" loading="lazy" decoding="async">' for n in c) + "</div>"
    return f'<section class="sec aws" aria-label="Retail displays"><link rel="stylesheet" href="{r}css/aw-gallery.css?v={ver}">\n<h2 class="sec-h">Retail displays</h2>\n<div class="aws-g">{out}</div></section>'

if __name__ == "__main__":
    from PIL import Image
    import numpy as np, aw_shelf
    for n, (f, (l, t, r, b), _) in SHOP.items():
        i = Image.open(f"{HERE}/{D}{f}.webp").convert("RGB"); i = i.crop((l, t, i.width - r, i.height - b))
        i = Image.fromarray(aw_shelf.stock(n, np.array(i)))      # the two-ink packs on the shelves, one light grade
        for w in (700, 1200): i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(f"{HERE}/{D}shop-{n}-{w}.webp", quality=88, method=6)
        print(n, i.size)
