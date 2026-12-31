"""Campus banners with the Pratt seal, November 2017: eleven colour versions, cut from the PDF at trim size.

python3 campus_banners.py 3323_CampusBanners_KS_R03.pdf   writes assets/pratt/seal-banner-N-{320,640,1080}.webp"""
import sys

WIDTHS = (320, 640, 1080)
COLORS = ["black on white", "black on yellow fading to white", "black on yellow", "orange on white", "black on orange fading to cream",
          "black on white with a yellow seal", "blue on white", "white on yellow", "yellow on white", "white on blue", "white on grey"]
LIGHT = {1, 2, 4, 6, 7, 9}  # white edges need the hairline
W, H = 2160, 6048


def html(r):
    a = f"{r}assets/pratt/seal-banner-"
    items = "".join(
        f'<img{" class=lt" if n in LIGHT else ""} src="{a}{n}-640.webp" srcset="' + ", ".join(f"{a}{n}-{w}.webp {w}w" for w in WIDTHS)
        + f'" sizes="(max-width: 700px) 34vw, 9vw" width="{W}" height="{H}" alt="Pratt Institute campus banner with the seal, {c}" loading=lazy decoding="async">'
        for n, c in enumerate(COLORS, 1))
    return f'<figure class="seal-set"><div class="seal-row" tabindex="0" role="group" aria-label="Campus banners">{items}</div><figcaption>Campus banners, 2017</figcaption></figure>'


def cut(pdf):
    import fitz
    from PIL import Image
    for n, p in enumerate(fitz.open(pdf), 1):
        z = 2160 / p.trimbox.width
        m = p.get_pixmap(matrix=fitz.Matrix(z, z), clip=p.trimbox)
        im = Image.frombytes("RGB", (m.width, m.height), m.samples)
        for w in WIDTHS:
            im.resize((w, round(w * H / W)), Image.LANCZOS).save(f"assets/pratt/seal-banner-{n}-{w}.webp", quality=90, method=5)


if __name__ == "__main__":
    cut(sys.argv[1])
