"""The Research section: the index and its two pages, both from Open Studios at Yale School of Art, 2016.

The words are Polina's own, from the 2017 website and portfolio. The Open Studios clips are cut by research_open.py; the font film is
cut from its master by research_film.py. The poster is the 2016 sheet (research_poster.py); the typeface drawn from it is research_font.py.
"""
import hashlib, json, os
from PIL import Image
import research_guide, specimen
HERE = os.path.dirname(os.path.abspath(__file__))
VIMEO = "https://vimeo.com/"
PAGES = [
    dict(slug="choreographed-font", name="Choreographed Creation of a Font", kind="Typography", film="225516253",
         cover="letter-15",
         alt={"letter-15": "Polina gestures the last figure of Open Studios 2016 and Ouliana paints it on the wall"},
         lead="I directed the realtime creation of a font by using my anatomy and gestures to articulate the anatomy of the letter forms.",
         text=["These letters were written by Ouliana Ermolova, the interpreter. She interpreted the components of each letter form by following my gestures as I articulated the serifs, stems, apertures, ascenders and descenders of each letter.",
               "The video documentation of this design process became a video invitation for the Open Studios event. The writing became a logo of the event and was used as its poster."]),
    dict(slug="open-studios", name="Open Studios", kind="Film", film="221669234",
         cover="open-3", rows=((1, 2), (3,), (4, 8), (6,), (7, 10), (11,)),
         alt={"open-1": "An artist plays a theremin in the studio", "open-2": "An artist pulls on one ear, plastic bags hanging behind",
              "open-3": "An artist walks up in a clear plastic coat, opens it and bows", "open-4": "An artist climbs in the gap between two concrete walls",
              "open-6": "An artist throws both arms over the head and looks out between the hands, in a crowded studio",
              "open-7": "An artist waves a hand in front of wire sculptures", "open-8": "An artist unrolls a red and blue textile",
              "open-10": "An artist smiles at the camera",
              "open-11": "An artist unwraps something small and blue, and holds it out on an open hand"},
         lead="The creative direction of the film was the word open.",
         text=["Each artist took a different approach with respect to their studio practices, however they all worked within the framework that I established around the word “open”.",
               "The commercial functioned as a vehicle to introduce student artists to visitors of the Open Studio weekend at Yale School of Art and to establish the concept of “open” in relationship to that event.",
               "Thanks to Nate, Constance, Will, Res, Bianca, Ouliana and Erik."])]
BLACK = ("\n<style>:root { --bg: #000; --fg: #fff; --muted: #8f8f8f; --chip: #2b2b2b; --pill: rgba(43, 43, 43, .82); color-scheme: dark; }\n"
         ".nav-pill a:hover, .nav-pill a[aria-current=page], .nav.open .has-menu a, .contact-pill:hover span { background: #4a4a4a; }\n"
         ".menu { background: #1c1c1c; }\n:focus-visible { outline-color: #fff; }</style>")

def css(r, ver, black=True):
    return f'\n<link rel="stylesheet" href="{r}css/research.css?v={ver}">' + (BLACK if black else "")
def stamp(f): return hashlib.md5(open(os.path.join(HERE, "assets/research", f), "rb").read()).hexdigest()[:8]
def src(r, f): return f"{r}assets/research/{f}?v={stamp(f)}"          # a picture made again gets a new address, so that nobody is shown the old one
def size(n): return Image.open(os.path.join(HERE, "assets/research", n + ".webp")).size
def clip(n, r, alt, eager=False):
    w, h = size(n)
    return (f'<video data-play muted loop playsinline preload="{"auto" if eager else "none"}" poster="{src(r, n + ".webp")}" src="{src(r, n + ".mp4")}" width="{w}" height="{h}" aria-label="{alt}"></video>')

def cards(r, skip=None):
    return '<div class="rs-cards">' + "".join(
        f'<a class="rs-card" href="{r}research/{p["slug"]}.html"><span class="rs-pic">{clip(p["cover"], r, p["alt"][p["cover"]])}</span>'
        f'<h3>{p["name"]}</h3><p>{p["kind"]}, 2016</p></a>' for p in PAGES if p["slug"] != skip) + "</div>"

def index(r, ver):
    return f"""<main id="main" class="page rs">
<h1 class="display page-h">Research</h1>
{cards(r)}
</main>
<script src="{r}js/research.js?v={ver}" defer></script>
"""

def home(ver):
    """The two studies under Selected Work on the front page."""
    return f"""<section class="selected rs rs-home">
  <div class="section-head">
    <h2 class="display">Research</h2>
    <a class="pill-link" href="research.html">All Research</a>
  </div>
{cards("")}
</section>
<script src="js/research.js?v={ver}" defer></script>
"""

def letters(r):
    """One moment in three pictures: Polina shows the letter, it writes itself as Ouliana's hand goes, Ouliana paints it
    (film: research_film.py, hand and ink: research_poster.py, js/research-lettering.js)."""
    w, h = size("letter-1"); v = " ".join(stamp(f"letter-{i}.mp4") for i in range(1, 16))
    return f"""<section class="rs-film" aria-label="Every letter: the gesture, the letter and the brush">
  <div class="rs-half"><video muted playsinline preload="auto" poster="{src(r, "letter-1.webp")}" data-src="{r}assets/research/letter-" data-v="{v}" width="{w}" height="{h}" aria-label="Polina shows the letter"></video></div>
  <svg class="rs-write" viewBox="0 0 300 400" role="img" aria-label="O, writing itself"></svg>
  <canvas width="{w // 2}" height="{h}" role="img" aria-label="Ouliana paints the letter on the wall"></canvas>
</section>"""

def poster(r):
    return f'<figure class="rs-poster"><img src="{src(r, "poster.svg")}" alt="Poster: Open Studios 2016, Yale School of Art, April 2nd and 3rd. The small words run down the drips of the paint, letter by letter" width="1761" height="645"></figure>'

POSES = ("one arm up, the other down", "bent forward over the legs", "in a deep squat, one arm out low", "legs apart, bent to the floor", "standing on one leg, a hand on the knee", "both arms straight out to the sides",
         "in a long lunge, one arm up", "bent over, both arms turning", "seen from the back, reaching straight up", "one arm up and back", "standing on one leg, holding a foot behind",
         "leaning forward, arms low", "on tiptoe, one arm over the head", "one arm straight up", "leaning back, one arm up")
def poses(r):
    """Polina in the pose of every letter, always the same size and in the middle, the letter traced over her (stills: research_film.py)."""
    o = ""; F = json.load(open(os.path.join(HERE, "research_film.json")))["poses"]
    for i, (k, (x0, y0, x1, y1), c) in enumerate(zip(research_guide.KEYS, research_guide.BOX, F)):
        u0, v0, u1, v1 = c["body"]; u0, u1, v0, v1 = u0 - c["x"], u1 - c["x"], v0 - 34, v1 - 34; kx, ky = (u1 - u0) / (x1 - x0), (v1 - v0) / (y1 - y0); m = min(kx, ky); kx, ky = min(kx, m * 1.42), min(ky, m * 1.42)      # stretched by two fifths at most, as a body stretches
        w = kx * (x1 - x0) / 2; cx = min(max((u0 + u1) / 2, w + 14), 486 - w)
        o += (f'<figure><img src="{src(r, f"pose-{i + 1}.webp")}" width="1000" height="1334" alt="{k[0]}: Polina {POSES[i]}, the letter drawn over her" decoding="async" loading="lazy">'
              f'<svg viewBox="0 0 500 667" aria-hidden="true"><path transform="translate({cx - kx * (x0 + x1) / 2:.1f} {v1 - ky * y1:.1f}) scale({kx:.4f} {ky:.4f})" d="{research_guide.G[k]["d"]}"/></svg></figure>')
    return f'<section class="rs-poses" aria-label="Open Studios 2016, every letter as a pose">{o}</section>'
def windows(r):
    """The poster in the windows of Green Hall (research_window.py)."""
    alt = {"front": "Open Studios 2016 in the front windows of the Yale School of Art at dusk, one word to a pane", "terrace": "Two Open Studios posters in the windows beside the entrance of the Yale School of Art"}
    o = "".join('<figure style="--ar:{0:.4f}"><img src="{1}" width="{3}" height="{4}" alt="{5}" loading="lazy" decoding="async"></figure>'.format(w / h, src(r, f"window-{n}.webp"), n, w, h, a) for n, a in alt.items() for w, h in [size("window-" + n)])
    return f'<section class="rs-windows" aria-label="Poster at the Yale School of Art">{o}<p>Photographs courtesy of TenBerke Architects</p></section>'
def tester():
    return ('<section class="rs-type" aria-label="Typeface">' + specimen.html({"c": ("Choreographed", "Choreographed", "fonts/Choreographed-Regular.woff2", 400)}, [dict(kind="fit", face="c", text="Open Studios 2016")]) + "</section>")
def wall(p, r):
    """All clips at once, in rows of one height."""
    row = lambda ns: "".join(f'<figure style="--ar:{w / h:.4f}">{clip(f"open-{n}", r, p["alt"][f"open-{n}"], n < 3)}</figure>' for n in ns for w, h in [size(f"open-{n}")])
    return f'<section class="rs-wall" aria-label="Clips">{"".join(f"<div>{row(ns)}</div>" for ns in p["rows"])}</section>'

def page(p, r, ver):
    font = p["slug"] == "choreographed-font"
    return f"""<main id="main" class="page rs rs-page">
<header class="rs-head"><p><b>{p["kind"]}</b> <span>April 2016</span></p>
<h1 class="display">{p["name"]}<br><span>Yale School of Art</span></h1></header>
{letters(r) if font else wall(p, r)}
<section class="rs-text"><h2>{p["lead"]}</h2><div>{"".join(f"<p>{t}</p>" for t in p["text"])}
<p><a class="pill-link" href="{VIMEO}{p["film"]}" rel="noopener">Full film on Vimeo ↗</a></p></div></section>
{chr(10).join((research_guide.html(), tester(), poses(r), poster(r), windows(r))) if font else ""}
<section class="rs-rel"><div class="section-head"><h2>Related</h2><a href="{r}research.html">View All</a></div>{cards(r, p["slug"])}</section>
</main>
{f'<script src="{r}js/research-lettering.js?v={ver}" defer></script>' if font else ""}<script src="{r}js/research.js?v={ver}" defer></script>{specimen.links(r, ver) if font else ""}
"""
