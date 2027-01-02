"""Campus banners with the Pratt seal, November 2017: a project of its own, with its own title, at the top of the Pratt page. On campus (campus_mockup.py), the eleven
colour versions cut from the PDF at trim size, and the street poles as a line drawing (campus_banners_axo.py).

python3 campus_banners.py 3323_CampusBanners_KS_R03.pdf   writes assets/pratt/seal-banner-N-{320,640,1080}.webp"""
import json, sys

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
    return f'<figure class="seal-set"><div class="seal-row" tabindex="0" role="group" aria-label="Campus banners">{items}</div></figure>'


def project(r, role, title="Campus Banners"):
    """The whole project: title, facts, photograph, the eleven banners, the street drawing."""
    a = f"{r}assets/pratt/seal-campus-"; d = json.load(open("assets/pratt/seal-street.json"))["poles"]
    photo = (f'<figure><img src="{a}1200.webp" srcset="' + ", ".join(f"{a}{w}.webp {w}w" for w in (600, 1200, 2000, 2680))
             + '" sizes="100vw" width="2680" height="1508" alt="Mockup: Pratt Institute banners with the seal on the brick front of the library and on the lampposts of the Brooklyn campus" loading="lazy" decoding="async"></figure>')
    street = (f'<figure class="seal-street"><img src="{r}assets/pratt/seal-street-poles.svg" width="{d["w"]}" height="{d["h"]}" loading="lazy" decoding="async" '
              'alt="Axonometric line drawing of the banners in pairs, high on street light and traffic light poles along a curb"></figure>')
    return (f'<section class="case-hero">\n  <h1 class="display case-h">Pratt,<br><span>{title}</span></h1>\n</section>\n'
            f'<dl class="case-meta">\n  <div><dt>Client</dt><dd>Pratt Institute</dd></div>\n  <div><dt>Year</dt><dd>2017</dd></div>\n  <div><dt>Role</dt><dd>{role}</dd></div>\n'
            '  <div class="case-services"><dt>Services</dt><dd><ul><li>Brand</li></ul></dd></div>\n</dl>\n'
            f'<section class="sec banners seals" aria-label="{title}">{photo}{html(r)}{street}</section>')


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
