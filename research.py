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
         cover="font-7", clips=[f"font-{i}" for i in range(1, 8)] + ["poster"],
         alt={"font-1": "Two halves of one film: Polina gestures in the dark, Ouliana paints the N on a white wall",
              "font-2": "Polina draws the stem and bowl of the P with an arm and a bend", "font-3": "Ouliana paints the P as Polina gestures it",
              "font-4": "Polina opens both arms for the crossbar of the T", "font-5": "Ouliana starts the S of Studios",
              "font-6": "Polina draws the E, from the raised arm to the low terminal", "font-7": "The finished wall, Open Studios 2016, and both of them walking out",
              "poster": "Poster: Open Studios 2016, Yale School of Art, April 2nd and 3rd, 12 to 6 pm"},
         lead="I directed the realtime creation of a font by using my anatomy and gestures to articulate the anatomy of the letter forms.",
         text=["These letters were written by Ouliana Ermolova, the interpreter. She interpreted the components of each letter form by following my gestures as I articulated the serifs, stems, apertures, ascenders and descenders of each letter.",
               "The video documentation of this design process became a video invitation for the Open Studios event. The writing became a logo of the event and was used as its poster."]),
    dict(slug="open-studios", name="Open Studios", kind="Film", film="221669234",
         cover="open-3", clips=[f"open-{i}" for i in range(1, 12)],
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

def page(p, r, ver):
    n = len(p["clips"])
    def slide(c, i):
        if c == "poster": inner, ar = f'<img src="{r}assets/research/poster.svg" alt="{p["alt"][c]}" width="1580" height="630" loading="lazy">', "1580 / 630"
        else: inner, (w, h) = clip(c, r, p["alt"][c], i < 2), size(c); ar = f"{w} / {h}"
        return f'<figure style="--ar:{ar}">{inner}</figure>'
    def thumb(c, i):
        pic = f'<img src="{r}assets/research/{c}.{"svg" if c == "poster" else "webp"}" alt="" loading="lazy">'
        return f'<button type="button" aria-label="Clip {i + 1} of {n}">{pic}</button>'
    arrow = lambda d, l: f'<button type="button" class="rs-arrow" data-d="{d}" aria-label="{l}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="{"M10 2.5 4.5 8 10 13.5" if d < 0 else "M6 2.5 11.5 8 6 13.5"}" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></button>'
    other = next(q for q in PAGES if q is not p)
    return f"""<main id="main" class="page rs rs-page">
<header class="rs-head"><p><b>{p["kind"]}</b> <span>April 2016</span></p>
<h1 class="display">{p["name"]}<br><span>Yale School of Art</span></h1></header>
<section class="rs-gal" aria-label="Clips">
  <div class="rs-row" tabindex="0" role="group" aria-label="{n} clips">{"".join(slide(c, i) for i, c in enumerate(p["clips"]))}</div>
  <div class="rs-bar"><div class="rs-thumbs">{"".join(thumb(c, i) for i, c in enumerate(p["clips"]))}</div><div class="rs-arrows">{arrow(-1, "Previous clip")}{arrow(1, "Next clip")}</div></div>
</section>
<section class="rs-text"><h2>{p["lead"]}</h2>{"".join(f"<p>{t}</p>" for t in p["text"])}
<p><a class="pill-link" href="{VIMEO}{p["film"]}" rel="noopener">Full film on Vimeo ↗</a></p></section>
{letters(r) if p["slug"] == "choreographed-font" else ""}
<section class="rs-rel"><div class="section-head"><h2>Related</h2><a href="{r}research.html">View All</a></div>{cards(r, p["slug"])}</section>
</main>
<script src="{r}js/research.js?v={ver}" defer></script>
"""
