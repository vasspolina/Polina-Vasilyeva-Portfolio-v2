"""The Research section: the index and its two pages, both from Open Studios at Yale School of Art, 2016.

The words are Polina's own, from the 2017 website and portfolio. The clips are cut by research_clips.sh;
research_lettering.json is the finished lettering traced from the poster, with an outline around each letter.
"""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
LET = json.load(open(os.path.join(HERE, "research_lettering.json")))
VIMEO = "https://vimeo.com/"
PAGES = [
    dict(slug="choreographed-font", name="Choreographed Creation of a Font", kind="Typography", film="225516253",
         cover="font-7",
         alt={"font-7": "The finished wall, Open Studios 2016, and both of them walking out"},
         lead="I directed the realtime creation of a font by using my anatomy and gestures to articulate the anatomy of the letter forms.",
         text=["These letters were written by Ouliana Ermolova, the interpreter. She interpreted the components of each letter form by following my gestures as I articulated the serifs, stems, apertures, ascenders and descenders of each letter.",
               "The video documentation of this design process became a video invitation for the Open Studios event. The writing became a logo of the event and was used as its poster."]),
    dict(slug="open-studios", name="Open Studios", kind="Film", film="221669234",
         cover="open-3", rows=((1, 2), (4, 3), (6, 7, 9), (5, 8), (11, 10)),
         alt={"open-1": "An artist plays a theremin in the studio", "open-2": "An artist combs the side of the head with one hand, plastic bags hanging behind",
              "open-3": "An artist walks up in a clear plastic coat, opens it and bows", "open-4": "An artist climbs in the gap between two concrete walls",
              "open-5": "An artist unpacks a tower of wooden boxes", "open-6": "An artist folds one arm over the head in a crowded studio",
              "open-7": "An artist waves a hand in front of wire sculptures", "open-8": "An artist unrolls a red and blue textile",
              "open-9": "An artist climbs in the light between two walls", "open-10": "An artist smiles at the camera",
              "open-11": "An artist opens a small blue bead"},
         lead="The creative direction of the film was the word open.",
         text=["Each artist took a different approach with respect to their studio practices, however they all worked within the framework that I established around the word “open”.",
               "The commercial functioned as a vehicle to introduce student artists to visitors of the Open Studio weekend at Yale School of Art and to establish the concept of “open” in relationship to that event.",
               "Thanks to Nate, Constance, Will, Res, Bianca, Ouliana and Erik."])]
BLACK = ("\n<style>:root { --bg: #000; --fg: #fff; --muted: #8f8f8f; --chip: #2b2b2b; --pill: rgba(43, 43, 43, .82); color-scheme: dark; }\n"
         ".nav-pill a:hover, .nav-pill a[aria-current=page], .nav.open .has-menu a, .contact-pill:hover span { background: #4a4a4a; }\n"
         ".menu { background: #1c1c1c; }\n:focus-visible { outline-color: #fff; }</style>")

def css(r, ver, black=True):
    return f'\n<link rel="stylesheet" href="{r}css/research.css?v={ver}">' + (BLACK if black else "")
def size(n): return Image.open(os.path.join(HERE, "assets/research", n + ".webp")).size
def clip(n, r, alt, eager=False):
    w, h = size(n); a = f"{r}assets/research/{n}"
    return (f'<video data-play muted loop playsinline preload="{"auto" if eager else "none"}" poster="{a}.webp" src="{a}.mp4" width="{w}" height="{h}" aria-label="{alt}"></video>')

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
    L, a = LET["L"], f"{r}assets/research/letter-"
    clips = "".join(f'<clipPath id="lt{i}"><polygon points="{p}"/></clipPath>' for i, (_, p) in enumerate(L))
    gs = "".join(f'<g class="rs-l" role="button" tabindex="0" data-i="{i}" aria-label="{c}, letter {i + 1} of {len(L)}"><polygon points="{p}"/><use href="#ltp" clip-path="url(#lt{i})"/></g>'
                 for i, (c, p) in enumerate(L))
    w, h = size("letter-1")
    return f"""<section class="rs-letters" aria-label="Letters">
  <svg class="rs-word" viewBox="0 0 1500 470" role="group" aria-label="Open Studios 2016"><defs><path id="ltp" fill-rule="evenodd" d="{LET['d']}"/>{clips}</defs>{gs}</svg>
  <div class="rs-film"><video muted playsinline preload="none" poster="{a}1.webp" data-src="{a}" data-n="{len(L)}" width="{w}" height="{h}" aria-label="Polina gestures a letter, Ouliana paints it"></video></div>
</section>"""

# Each letter's own box in the lettering, without its drips: x0, y0, x1, y1. Its rows spell the three words.
BOX = [(22, 86, 178, 265), (180, 80, 367, 285), (348, 57, 499, 267), (486, 28, 711, 262), (726, 77, 883, 245), (759, 17, 995, 255), (930, 98, 1057, 265), (1024, 45, 1173, 243),
       (1138, 28, 1217, 278), (1198, 62, 1336, 248), (1269, 21, 1485, 245), (321, 257, 510, 392), (507, 246, 654, 358), (654, 258, 703, 395), (703, 240, 850, 392)]
# Where she is in each still, hand to shoes, on a sheet 236 wide: the letter is fitted to it.
BODY = [(42, 46, 200, 282), (72, 88, 228, 284), (58, 92, 216, 284), (52, 96, 232, 284), (34, 76, 200, 282), (14, 72, 226, 284), (48, 64, 206, 284), (44, 96, 200, 284), (80, 24, 164, 286), (58, 44, 218, 284), (44, 74, 232, 284), (22, 80, 226, 286), (30, 40, 206, 284), (82, 28, 150, 284), (44, 44, 216, 284)]
POSES = ("one arm up, the other down", "bent forward over the legs", "in a deep squat, one arm out low", "legs apart, bent to the floor", "standing on one leg, a hand on the knee", "both arms straight out to the sides",
         "in a long lunge, one arm up", "bent over, both arms turning", "seen from the back, reaching straight up", "one arm up and back", "standing on one leg, holding a foot behind",
         "leaning forward, arms low", "on tiptoe, one arm over the head", "one arm straight up", "leaning back, one arm up")
def poses(r):
    """Polina in the pose of every letter, the painted letter traced over her, as tall as she is (stills: research_stills.py; the outlines are in the lettering below)."""
    o = ""
    for i, ((c, _), (x0, y0, x1, y1), body) in enumerate(zip(LET["L"], BOX, BODY)):
        u0, v0, u1, v1 = (v * 390 / 236 for v in body); kx, ky = (u1 - u0) / (x1 - x0), (v1 - v0) / (y1 - y0); k = min(kx, ky); kx, ky = min(kx, k * 1.42), min(ky, k * 1.42)      # stretched by two fifths at most, as a body stretches
        t = f"translate({(u0 + u1) / 2 - kx * (x0 + x1) / 2:.1f} {v1 - ky * y1:.1f}) scale({kx:.3f} {ky:.3f})"
        o += (f'<figure><img src="{r}assets/research/pose-{i + 1}.webp" width="780" height="1036" alt="{c}: Polina {POSES[i]}, the painted letter drawn over her" decoding="async"{"" if i < 4 else " loading=" + chr(34) + "lazy" + chr(34)}>'
              f'<svg viewBox="0 0 390 518" aria-hidden="true"><clipPath id="lw{i}"><path d="M{x0} 0H{x1}V470H{x0}z"/></clipPath><g transform="{t}" clip-path="url(#lw{i})"><use href="#ltp" clip-path="url(#lt{i})"/></g></svg></figure>')
    return f'<section class="rs-poses" aria-label="Open Studios 2016, every letter as a pose">{o}</section>'
def wall(p, r):
    """All clips at once, in rows of one height."""
    row = lambda ns: "".join(f'<figure style="--ar:{w / h:.4f}">{clip(f"open-{n}", r, p["alt"][f"open-{n}"], n < 3)}</figure>' for n in ns for w, h in [size(f"open-{n}")])
    return f'<section class="rs-wall" aria-label="Clips">{"".join(f"<div>{row(ns)}</div>" for ns in p["rows"])}</section>'

def page(p, r, ver):
    font = p["slug"] == "choreographed-font"
    poster = f'<figure class="rs-poster"><img src="{r}assets/research/poster.svg" alt="Poster: Open Studios 2016, Yale School of Art, April 2nd and 3rd, 12 to 6 pm" width="1580" height="630" loading="lazy"></figure>'
    return f"""<main id="main" class="page rs rs-page">
<header class="rs-head"><p><b>{p["kind"]}</b> <span>April 2016</span></p>
<h1 class="display">{p["name"]}<br><span>Yale School of Art</span></h1></header>
{poses(r) if font else wall(p, r)}
<section class="rs-text"><h2>{p["lead"]}</h2>{"".join(f"<p>{t}</p>" for t in p["text"])}
<p><a class="pill-link" href="{VIMEO}{p["film"]}" rel="noopener">Full film on Vimeo ↗</a></p></section>
{letters(r) + chr(10) + poster if font else ""}
<section class="rs-rel"><div class="section-head"><h2>Related</h2><a href="{r}research.html">View All</a></div>{cards(r, p["slug"])}</section>
</main>
<script src="{r}js/research.js?v={ver}" defer></script>
"""
