"""Builds the site from content.json and the source portfolio's assets.

    python3 build.py --src path/to/Polina-Vasilyeva-Portfolio

content.json holds every project (title, tags, year, description, slides).
Images are copied from <src>/assets at three widths: thumb, slide, cover.
"""
import json, os, re, shutil, sys, html, argparse, importlib.util, time
import furniture_guide  # the digitised brand guidelines on the Furniture.com page
import compass_guide  # the 2018 Campaign Style Guide, live, on the Compass page
import compass_marks  # the logo sheet and the coordinate marks, in vector
import compass_print  # the print pieces, originals and new settings
YEARS = {"compass": "2017–2018"}  # the only date on the page
import bts_guide  # the live brand book on the BTS Advocaten page
import fadaa_guide  # the live brand guidelines on the Fadaa page
import van_guide  # the live brand book on the Van Meekren page
import aw_emails  # the emails on the same page, set live
import vault_guide  # the 72-hour archive sale, black and white, under its website
import flagship_guide  # the black and white flagship guidelines on the same page
import sisters_title  # the SISTERS title and story frames, live vector
import aw_gallery  # the bodywear store photographs under them
import aw_guide  # the bodywear packaging and art direction guidelines on the Alexander Wang page
import clinique_guide  # the clinique iD brand guidelines on the Clinique page
import chobani_library  # the design library, straight on the Chobani page
import indoor_guide  # the interactive brand guidelines on the Indoor Plant Care page
import verizon_guide  # the digitised, animated design guidelines on the Verizon page
import verizon_print  # the retail prints and digital pieces, live, on the same page
import verizon_retail  # the retail design system board on the same page
import verizon_store  # the retail presentations, live, on the same page
import verizon_ultra  # the Ultra campaign guidelines on the same page
import applecare_guide  # the AppleCare brand guidelines, live, under the prototypes
import applecare_phones  # the three prototypes on the AppleCare One page, each on its own phone
import haworth_brief  # the short native guidelines section on the Haworth page
import spiritual_page  # the Spiritual Labour page, whole
import chess_guide  # the chess.irl posters, films and live guidelines
import dada_page  # the Dada specimen, posters, wallpapers and neon
import identity_guides  # Körber, WSJ, Pratt, Lenka Ilic, Literature Paper, Sarah Crowner, Willow and Wu, live
import prattfolio_shapes  # the shapes of the Prattfolio cover, floating under it
import willow_page  # the Willow and Wu page, whole: the title in motion, the wall, the posters
import campus_banners  # the campus banners with the seal: a project of their own above the website
import holiday_card  # the Pratt holiday card, its spheres moving
import young_alumni_axo  # the Young Alumni pattern and drawings on the Pratt page
import sedelnikov_book  # the two stripes and the photobook on the Sasha Sedelnikov page
import research  # the Research section: Open Studios at Yale, in short clips
import logos  # logo tiles for the front page, the hero and the Work page
from fontTools.ttLib import TTFont
VER = str(int(time.time()))

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
args = ap.parse_args()
SRC = args.src
OUT = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location("data", os.path.join(SRC, "data.py"))
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
D.INTRO = D.INTRO.replace("Chobani, and Florida Blue", "and Chobani")  # Florida Blue lives in the product portfolio
D.CLIENTS = [c for c in D.CLIENTS if "Florida Blue" not in str(c)]
P = json.load(open(os.path.join(OUT, "content.json")))
# New projects arrive as manifests in _incoming/<slug>.json with a "project" block; their slides are
# merged into sections further down.
_seen = {p["slug"] for p in P}
_inc = os.path.join(OUT, "_incoming")
for _f in sorted(os.listdir(_inc)) if os.path.isdir(_inc) else []:
    if not _f.endswith(".json"): continue
    _m = json.load(open(os.path.join(_inc, _f))); _pr = _m.get("project"); _slug = _f[:-5]
    if not _pr or _slug in _seen or not (_m.get("slides") or _m.get("prototype")): continue
    _meta = ", ".join(x for x in [_pr.get("client", _pr["name"]), _pr.get("role", ""), _pr.get("scope", "")] if x)
    P.append({"slug": _slug, "name": _pr["name"], "tags": _pr.get("tags", []), "work": _pr.get("scope", ""),
              "year": str(_pr.get("year", "")), "group": "", "cover": _m["slides"][0]["src"] if _m.get("slides") else "",
              "desc": _pr.get("desc", []), "meta": _meta, "figs": [], "_new": True})
# Work-page order: these lead, in this order; every other project follows in content.json order.
LEAD = ["verizon", "alexander-wang", "koerber", "applecare-one", "literature-paper", "isaac-howell", "lenka-ilic"]
P.sort(key=lambda p: LEAD.index(p["slug"]) if p["slug"] in LEAD else len(LEAD))
BY = {p["slug"]: p for p in P}
esc = html.escape

TAGNAME = dict(D.FILTERS)
TAGNAME = {k: v[:1].upper() + v[1:] for k, v in TAGNAME.items()}
TAGNAME["product"] = "UX and Product"

# ---------- images ----------
_variants = {}
def variants(base):
    d, stem = os.path.split(base)
    key = (d, stem)
    if key not in _variants:
        out = set()
        for root in (SRC, OUT):  # pieces added here sit only in the site's own assets
            folder = os.path.join(root, "assets", d)
            for f in os.listdir(folder) if os.path.isdir(folder) else []:
                m = re.fullmatch(re.escape(stem) + r"-(\d+)\.webp", f)
                if m: out.add(int(m.group(1)))
        _variants[key] = sorted(out)
    return _variants[key]

def img(src, want):
    """Copy the variant closest to `want` (never above the source) and return its path."""
    base = re.sub(r"-\d+\.webp$", "", src)
    vs = variants(base)
    under = [v for v in vs if v <= want]
    if not vs: raise SystemExit("no variants for " + src)
    w = max(under) if under else min(vs)
    rel = f"{base}-{w}.webp"
    dst = os.path.join(OUT, "assets", rel)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(SRC, "assets", rel), dst)
    return "assets/" + rel

def srcset(src, root=""):
    """Every width the source has, so a Retina screen gets the full-size file."""
    base = re.sub(r"-\d+\.webp$", "", src)
    return ", ".join(f"{root}{img(f'{base}-{w}.webp', w)} {w}w" for w in variants(base))

# Specimen projects have no figures on the old site: take their folder.
for p in P:
    if not p["figs"] and not p.get("_new"):
        d = os.path.join(SRC, "assets", p["slug"])
        stems = sorted({re.sub(r"-\d+\.webp$", "", f) for f in os.listdir(d) if f.endswith(".webp")})
        stems.sort(key=lambda s: (s != os.path.basename(p["cover"]).rsplit("-", 1)[0], s))
        p["figs"] = [{"src": f"{p['slug']}/{s}-600.webp", "w": 0, "h": 0,
                      "cap": p["name"] + ", " + s.replace("-", " ")} for s in stems]

# Card and hero imagery: a piece of the work rather than the wordmark slide.
PICK = {"verizon": 1, "haworth": 6, "alexander-wang": 64, "compass": 9, "wsj": 0, "lenka-ilic": 0,
        "clinique": 5, "chobani": 0, "furniture": 0, "pratt": 6, "literature-paper": 0,
        "sarah-crowner": 4, "isaac-howell": 0, "sasha-sedelnikov": 0, "indoor-plant-care": 2, "van-meekren": 2}
# Covers that are already a white ground: shown on white, without the grey card background.
BARE = {"bts-advocaten", "lenka-ilic"}
def media_cls(p): return "card-media is-bare" if p["slug"] in BARE else "card-media"
for p in P:
    if p["slug"] == "furniture":  # the opening banner, cropped clear of its black bars
        p["figs"][0].update(src="furniture/find-it-3600.webp", w=3600, h=1734)
    if p["slug"] in PICK and PICK[p["slug"]] < len(p["figs"]):
        p["cover"] = p["figs"][PICK[p["slug"]]]["src"]

# ---------- shared chrome ----------
CATS = [("web", "Web"), ("mobile", "Mobile"), ("ecommerce", "Ecommerce"), ("brand", "Brand"),
        ("product", "UX and Product"), ("editorial", "Editorial"), ("strategy", "Strategy"), ("social", "Social")]
# The menu's picture for each category: always a piece from a project that carries that tag.
CAT_COVER = {"all": "verizon/drop06", "web": "haworth/a059", "mobile": "furniture/mobile-set-1",
             "ecommerce": "alexander-wang/drop07", "brand": "compass/drop04", "product": "furniture/find-it",
             "editorial": "pratt/postcard-yellow", "strategy": "verizon/a032", "social": "haworth/social-five-screens"}
for _k, _src in CAT_COVER.items():
    if _k != "all" and _k not in BY[_src.split("/")[0]]["tags"]: raise SystemExit(f"menu picture for {_k} is from a project without that tag")

# pages on a coloured ground: white posters and white print need it to show their edges
PAGE_BG = {"sasha-sedelnikov": ("#fff7b0", "#5c5415"),  # the light yellow behind the posters, top to bottom
           "isaac-howell": ("#dcdcdc", "#666"), "compass": ("#1f1e1d", "#a5a4a3"),
           "sarah-crowner": ("#1f1e1d", "#a5a4a3"), "willow-and-wu": ("#000", "#a5a4a3")}
ON_BLACK = {"compass", "sarah-crowner", "willow-and-wu"}  # black from top to bottom, white type

def page_bg(slug):
    if slug not in PAGE_BG: return ""
    bg, muted = PAGE_BG[slug]
    if slug in ON_BLACK:
        return (f"\n<style>:root {{ --bg: {bg}; --fg: #fff; --muted: {muted}; --chip: #393837; --pill: rgba(57, 56, 55, .82); color-scheme: dark; }}\n"
                ".nav-pill a:hover, .nav-pill a[aria-current=page], .nav.open .has-menu a, .contact-pill:hover span { background: #555352; }\n"
                ".menu { background: var(--bg); }\n.case-meta, .overview, .footer-touch, .sec-h { border-color: #fff; }\n:focus-visible { outline-color: #fff; }</style>")
    if slug == "sasha-sedelnikov":  # the header's grey glass turns muddy on yellow: white glass, black rules
        return (f"\n<style>:root {{ --bg: {bg}; --muted: {muted}; --chip: rgba(255, 255, 255, .6); --pill: rgba(255, 255, 255, .6); }}\n"
                ".menu { background: var(--bg); }\n.sec-h { border-color: #000; }\n.case-h { max-width: none; }\n.flow .sec-h { text-align: left; margin: 0; padding-bottom: 20px; }\n.sec-note { margin-top: 0; }</style>")
    return f"\n<style>:root {{ --bg: {bg}; --muted: {muted}; }}</style>"

def head(title, root, desc="", extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc or D.INTRO)}">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}fonts/PPTelegraf-Medium.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}css/site.css?v={VER}">{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

def header(root, current):
    def cur(k): return ' aria-current="page"' if k == current else ""
    cats = "".join(
        f'<li><a href="{root}work.html#{k}" data-preview="{root}{img(CAT_COVER[k], 1200)}">{n}</a></li>'
        for k, n in [("all", "All Work")] + CATS)
    first = root + img(CAT_COVER["all"], 1200)
    return f"""<header class="site-header">
  <a class="logo" href="{root}index.html" aria-label="{esc(D.NAME)}, home">PV</a>
  <nav class="nav" aria-label="Primary">
    <ul class="nav-pill">
      <li class="has-menu"><a href="{root}work.html"{cur('work')}><span>Work</span></a></li>
      <li><a href="{root}research.html"{cur('research')}><span>Research</span></a></li>
      <li><a href="{root}about.html"{cur('about')}><span>About</span></a></li>
      <li><a href="{root}resume.html"{cur('resume')}><span>Resume</span></a></li>
    </ul>
    <div class="menu" role="region" aria-label="Explore work">
      <div class="menu-list">
        <p class="menu-label">Explore Work</p>
        <ul>{cats}</ul>
      </div>
      <div class="menu-preview"><img src="{first}" alt="" width="600" height="400"></div>
    </div>
  </nav>
  <a class="contact-pill" href="mailto:{D.EMAIL}"><span>Contact</span></a>
</header>
"""

def footer(root):
    return f"""<footer class="site-footer">
  <div class="footer-touch">
    <h2 class="display">Get in Touch</h2>
    <a class="display muted-link" href="mailto:{D.EMAIL}">{D.EMAIL}</a>
  </div>
  <div class="footer-cols">
    <p>©2026 {esc(D.NAME)}</p>
    <p><a href="{root}work.html">Work</a><br><a href="{root}research.html">Research</a><br><a href="{root}about.html">About</a><br><a href="{root}resume.html">Resume</a></p>
    <p><a href="{D.LINKEDIN}" rel="noopener">LinkedIn ↗</a><br><a href="mailto:{D.EMAIL}">Email ↗</a></p>
    <p>{esc(D.LOCATION)}<br>{esc(D.ROLE)}</p>
  </div>
</footer>
<script src="{root}js/site.js?v={VER}" defer></script>
</body>
</html>
"""

def chips(tags):
    return "".join(f'<li>{TAGNAME.get(t, t)}</li>' for t in tags if t)

SIZES = {"lg": "(max-width: 900px) 100vw, 66vw", "sm": "(max-width: 900px) 100vw, 33vw",
         "center": "(max-width: 900px) 100vw, 66vw", "half": "(max-width: 900px) 100vw, 50vw"}
LOGO_CSS = f'\n<link rel="stylesheet" href="css/logos.css?v={VER}">'
def cover_tile(p, root, sizes, want=1600, lazy=True):
    """A project's face: its logo on the brand's ground, or its poster, whole and with nothing behind it."""
    t = None if p["slug"] in logos.POSTER else logos.tile(p["slug"], root)
    if t: return t.replace('class="lg ', f'role="img" aria-label="{esc(p["name"])}" class="lg ', 1)
    src = logos.POSTER[p["slug"]]
    still = (f'<img class="is-poster" src="{root}{img(src, want)}" srcset="{srcset(src, root)}" sizes="{sizes}" alt="{esc(p["name"])}, {"book cover" if p["slug"] in logos.BOOK else "poster"}" '
             f'{"loading=lazy " if lazy else ""}decoding="async">')
    return f'<span class="lg-poster" data-poster="{root}prototypes/{p["slug"]}/">{still}</span>' if p["slug"] in logos.MOVING else still
def card(p, root, size, want=1600):
    return f"""<article class="card card-{size}" data-tags="{' '.join(p['tags'])}">
  <a href="{root}projects/{p['slug']}.html">
    <div class="card-media">{cover_tile(p, root, "(max-width: 640px) 80vw, 45vw", want)}</div>
    <h3 class="card-title">{esc(p['name'])}</h3>
  </a>
  <ul class="chips">{chips(p['tags'])}</ul>
</article>"""

def write(path, s):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    s = s.replace("\u00a0", "&nbsp;")
    open(full, "w").write(s)

# ---------- home ----------
HERO = ["verizon", "alexander-wang", "haworth", "clinique", "chobani", "furniture"]
# Home grid opens with the same lead as the Work page, then the other picks.
SELECTED = LEAD + [s for s in ["furniture", "compass", "willow-and-wu", "wsj", "fadaa", "van-meekren", "haworth", "clinique", "chobani",
                               "bts-advocaten", "pratt", "chess-irl"] if s not in LEAD]   # under Compass: Willow and Wu beside WSJ, then Fadaa beside Van Meekren
LAYOUT = ["half"] * len(SELECTED)

slides = "".join(
    f'<a class="hero-slide{" is-on" if i == 0 else ""}" href="projects/{s}.html" aria-hidden="{"false" if i == 0 else "true"}">'
    f'{cover_tile(BY[s], "", "60vh", 2400, i > 0)}'
    f'<span class="hero-tag">{esc(BY[s]["name"])}</span></a>'
    for i, s in enumerate(HERO))
dots = "".join(f'<button type="button" class="dot{" is-on" if i == 0 else ""}" aria-label="Slide {i+1}"></button>' for i in range(len(HERO)))
grid = "\n".join(card(BY[s], "", LAYOUT[i]) for i, s in enumerate(SELECTED))

# Words in the home intro that link to a filtered work list or a project page.
INTRO_LINKS = [("product", "work.html#product"), ("web", "work.html#web"), ("brand", "work.html#brand"),
               ("editorial", "work.html#editorial"), ("Verizon", "projects/verizon.html"), ("Haworth", "projects/haworth.html"),
               ("Alexander Wang", "projects/alexander-wang.html"), ("Chobani", "projects/chobani.html")]
def intro_html(text):
    out = esc(text)
    for word, href in INTRO_LINKS:
        out = re.sub(r"\b" + re.escape(esc(word)) + r"\b", f'<a class="intro-link" href="{href}">{esc(word)}</a>', out, count=1)
    return out

write("index.html", head(f"{D.NAME}, {D.ROLE}", "", extra=LOGO_CSS + research.css("", VER, False) + '\n<script>if(!matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.classList.add("ty")</script>') + header("", "home") + f"""<main id="main">
<section class="hero">
  <h1 class="display hero-h">{intro_html(D.INTRO)}</h1>
  <div class="hero-stage" data-autoplay>
    {slides}
    <div class="hero-dots">{dots}</div>
  </div>
</section>
<section class="selected">
  <div class="section-head">
    <h2 class="display">Selected Work</h2>
    <a class="pill-link" href="work.html">All Projects</a>
  </div>
  <div class="grid">
{grid}
  </div>
</section>
{research.home(VER)}</main>
""" + footer(""))

# ---------- work ----------
filt = '<button type="button" class="filter is-on" data-filter="all" aria-pressed="true">All Work</button>' + "".join(
    f'<button type="button" class="filter" data-filter="{k}" aria-pressed="false">{n}</button>' for k, n in CATS)
allcards = "\n".join(card(p, "", "half", 1600) for p in P)
rows = "".join(f"""<a class="idx-row" href="projects/{p['slug']}.html" data-tags="{' '.join(p['tags'])}">
  <span>{esc(p['name'])}</span><span class="muted">{esc(p['work'])}</span><span class="muted">{esc(p['year'])}</span></a>""" for p in P)
write("work.html", head(f"Work, {D.NAME}", "", extra=LOGO_CSS) + header("", "work") + f"""<main id="main" class="page">
<h1 class="display page-h">Work</h1>
<div class="toolbar">
  <div class="filters" role="group" aria-label="Filter by discipline">{filt}</div>
  <div class="views" role="group" aria-label="View">
    <button type="button" class="view is-on" data-view="grid" aria-pressed="true">Gallery</button>
    <button type="button" class="view" data-view="index" aria-pressed="false">Index</button>
  </div>
</div>
<div class="grid work-grid">
{allcards}
</div>
<div class="index-list" hidden>
  <div class="idx-row idx-head"><span>Project</span><span>Work</span><span>Year</span></div>
  {rows}
</div>
</main>
""" + footer(""))

# ---------- research ----------
write("research.html", head(f"Research, {D.NAME}", "", research.PAGES[0]["lead"], research.css("", VER)) + header("", "research") + research.index("", VER) + footer(""))
for q in research.PAGES:
    write(f"research/{q['slug']}.html", head(f"{q['name']}, {D.NAME}", "../", q["lead"], research.css("../", VER)) + header("../", "research") + research.page(q, "../", VER) + footer("../"))

# ---------- about ----------
def link(c):
    h = D.CLIENT_LINKS.get(c)
    if not h: return f"<li>{esc(c)}</li>"
    ext = h.startswith("http")
    return f'<li><a href="{h}"{" rel=noopener" if ext else ""}>{esc(c)}{" ↗" if ext else ""}</a></li>'
about_p = "".join(f"<p>{esc(x)}</p>" for x in D.ABOUT[1:])
write("about.html", head(f"About, {D.NAME}", "") + header("", "about") + f"""<main id="main" class="page">
<h1 class="display page-h about-h">{esc(D.ABOUT[0])}</h1>
<div class="about-grid">
  <div class="about-label">About</div>
  <div class="about-body">{about_p}</div>
</div>
<div class="about-grid">
  <div class="about-label">Clients</div>
  <ul class="client-list">{''.join(link(c) for c in D.CLIENTS)}</ul>
</div>
<div class="about-grid">
  <div class="about-label">Teaching</div>
  <dl class="rows">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in D.TEACHING)}</dl>
</div>
<div class="about-grid">
  <div class="about-label">Education</div>
  <dl class="rows">{''.join(f'<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>' for a, b in D.EDUCATION)}</dl>
</div>
</main>
""" + footer(""))

# resume: keep the old site's resume page content inside the new chrome
old = open(os.path.join(SRC, "resume.html")).read()
body = re.search(r"<main[^>]*>(.*?)</main>", old, re.S).group(1)
body = re.sub(r'<h1 class="about-role">(.*?)</h1>', r'<p class="about-role">\1</p>', body, flags=re.S)
write("resume.html", head(f"Resume, {D.NAME}", "") + header("", "resume") +
      f'<main id="main" class="page resume">\n<h1 class="display page-h">Resume</h1>\n<div class="resume-body">{body}</div>\n</main>\n' + footer(""))

# ---------- projects: themed sections ----------
# Each project is split into sections by theme. A section is a carousel ("deck"), a scroll-down
# stack ("scroll"), a row of pieces side by side ("row"), or a live website prototype ("site").
# Indices point into the project's figs; a fig no section names stays off the page, and the build says so.
def R(a, b): return list(range(a, b + 1))
# Verizon's retail presentations (figs 40 to 55 and 69 to 94) are rebuilt live in verizon_store.py.
VZ_RETAIL_DECK = R(40, 55) + R(69, 94)
SECTIONS = {
    "chess-irl": [("Website", "site"), ("Posters", "chposters"), ("Animation", "chmotion"), ("Brand guidelines", "chguide")],
    "verizon": [("Verizon Ultra campaign guidelines", "uguide"),  # figs 56 to 59, the campaign in store, are its art direction; the Ultra walls (11, 10, 9, 5) are live in it
                # the prints and digital slides (figs 2 to 14, 60, 65, 67, 95) are rebuilt live in verizon_print.py
                ("Retail banners and pricing", "vprint"), ("Digital", "vdigital"),
                # the guideline slides (figs 15 to 38, and the logo, fig 0) are rebuilt live in verizon_guide.py
                ("Design guidelines", "vguide"),
                # the six-theme board (fig 39) is rebuilt live in verizon_retail.py
                ("Retail Design System", "rguide"), ("Retail SEM, strategy and future state", "vstore")],
    # the slides (figs 0 to 20) are redrawn live in haworth_pieces.py and the website prototype sits inside the guidelines
    "haworth": [("Brand guidelines", "brief")],
    "alexander-wang": [("Identity and packaging", "wguide"), ("Retail displays", "wshop"),
                       ("Website", "site"), ("Vault brand guidelines", "vault"),
                       ("Flagship installations and animation", "sguide"),
                       ("Ecommerce and email", [48, 49, 50, 62, 75, 76, 77, 78]),
                       ("SISTERS campaign", [52]), ("Heiress bag", [56]),
                       ("Story cards", [65, 72, 79, 80, 66, 81, 82, 83, 67, 84, 70, 85])],
    "furniture": [("Website", "site"), ("Brand guidelines", "fguide")],
    # the digital and data slides were flat pages of the style guide, now live in compass_guide.py
    "compass": [("Brand guidelines", "cguide"), ("Print and collateral", "cprint"), ("Logo concepts", "cmarks")],
    "wsj": [("Brand guidelines", "ident")],  # the rest play live in the guidelines
    "koerber": [("Website", "site"), ("Design library", "ident")],
    "willow-and-wu": [("Film identity", "ident")],
    "lenka-ilic": [("Website", "site"), ("Business cards", "cards"), ("Brand guidelines", "ident")],
    # the four store screens (figs 4 to 7) are one page with a different hero slide each: now the live prototype
    "clinique": [("Website", "site"), ("Brand guidelines", "qguide")],
    # the website screens repeat the live prototype, so that group of slides is left out ("hide");
    # the design library (the prototype's library.html) sits straight on the page, no browser or phone: chobani_library.py
    "chobani": [("Website", "site"), ("Website", [], "hide"), ("Design library", [], "chlib"),
                # the modules play live in the prototype's Impact page, desktop and phone, in place of flat screens
                ("Modules", R(0, 8), "live", "impact.html")],
    "pratt": [("Website", "site"), ("Campus signage", [16, 13, 18], "banners"), ("Brand guidelines", "ident"), ("Publications and advertising", [5, 14, 15, 12, 17, 19, 20, 23, 24, 25, 26]),
              ("Young Alumni", "yalumni")],
    "bts-advocaten": [("Website", "site"), ("Brand book", "bguide")],
    "van-meekren": [("Website", "site"), ("Brand book", "mguide")],
    "fadaa": [("Website", "site"), ("Brand guidelines", "fadaa")],
    "indoor-plant-care": [("Website", "site"), ("Brand guidelines", "iguide")],
    "sasha-sedelnikov": [("Poster series", R(0, 5), "row-70"),
        ("See you later", "sbook")],
    "sarah-crowner": [("Monograph", R(0, 3), "scroll")],
    "isaac-howell": [("Audiovisual", [0, 1], "duo"), ("Malign Influence", [2, 3], "duo"),
                     ("A rabid dog has no choice but to bite", [6, 7], "duo"),
                     ("By order from above", [8, 9], "duo"),
                     ("The Man Who Turned into a Wall", [4, 5], "duo"),
                     ("Quite an Afternoon", [10, 14, 11, 13, 12], "duo")],
    "literature-paper": [("Brand guidelines", "ident")],
}
# Pieces shown smaller than the rest of their section.
SMALL = set()
# Front and back (or a set of pieces) on one grey ground, side by side at one height, sized to the
# screen: scale 1 is 80% of the window's height. Keyed by the row's first index; figures of a "duo"
# section that start no row here fall back to the two-up grid.
DUO = {"isaac-howell": {0: ((0, 1), 1), 2: ((2, 3), 1.081), 6: ((6, 7), .88), 8: ((8, 9), .625),
                        4: ((4, 5), 1), 10: ((10, 14), 1), 11: ((11, 13), 1), 12: ((12,), 1)}}
# Rows that are the two sides of one sheet: it turns over slowly (js/turn.js). Panels between folds, extra class.
TURN = {("isaac-howell", 0): (1, ""), ("isaac-howell", 6): (1, ""), ("isaac-howell", 8): (1, ""), ("isaac-howell", 10): (1, ""),
        ("isaac-howell", 4): (2, " is-paper"), ("isaac-howell", 11): (3, " is-leaflet")}
# Plain runs in a "duo" section shown one under another, 30% larger than a two-up column (by first index).
STACKED = set()
# The section that carries the script for them.
TURN_LAST = {"isaac-howell": "Quite an Afternoon"}
# Figs left out of a project page altogether on purpose.
DROP = {"chess-irl": {0}, "verizon": set(VZ_RETAIL_DECK) | set(R(0, 14)) | {34, 60, 65, 67, 95} | {39, 56, 57, 58, 59, 61, 62, 63, 64, 66, 68} | set(R(15, 33)) | set(R(35, 38)), "bts-advocaten": set(R(0, 6)), # 64 is the New York avatar again; 68 and 69 are the story cards and looks joined into strips
        "alexander-wang": {5, 6, 59} | set(R(12, 14)) | set(R(16, 20)) | {14, 15, 20, 51, 53, 54, 55, 57, 58, 60, 61, 63, 64, 68, 69, 71, 73, 74} | set(R(21, 31)) | set(R(32, 47)) | set(R(0, 4)) | set(R(7, 11)),  # 59: the street photo, in the Bodywear art direction campaign; 20: the display unit render, now in the guidelines; 21 to 31: the posters and campaign pictures in Art direction; 57, 58: the vault screens, now the live prototype
        # the wordmark is set live in the page's opening, and the card sheet is split into single cards
        # and the website screens are all in the live prototype
        "lenka-ilic": set(R(0, 25)),
        # the website screens are the live prototype
        "pratt": set(R(0, 4)) | set(R(6, 11)) | {13, 21, 22}, "sarah-crowner": set(R(0, 3)), "literature-paper": set(R(0, 5)), "wsj": set(R(0, 15)), "koerber": set(R(0, 60)), "willow-and-wu": set(R(0, 2)), "van-meekren": set(R(0, 7)), "fadaa": {0}, "indoor-plant-care": set(R(0, 5)),
        # the website and phone screens are the live prototype, the color and type slides the live guidelines
        # and the social, display and billboard slides are cut clear of their backgrounds (furniture_guide.work)
        "furniture": set(R(0, 36)),
        "compass": set(R(0, 17)),
        # the opening title repeats the first minute of the CoLab motion piece
        "clinique": set(R(0, 7)),  # figs 0 to 2 are in the guidelines (1 and 2 put together again from their parts), the store screens are the live prototype
        "haworth": set(R(0, 114))}
# Optional sections whose figs come from a manifest written next to the build (new work).
for p in P:
    man = os.path.join(OUT, "_incoming", p["slug"] + ".json")
    if os.path.exists(man) and p["slug"] not in ("lenka-ilic", "pratt", "koerber"):
        m = json.load(open(man))
        if m.get("slides"):
            base = len(p["figs"])
            groups = {}
            for s in m["slides"]:
                p["figs"].append({"src": s["src"], "w": 0, "h": 0, "cap": s["cap"]})
                groups.setdefault(s.get("group") or "More", []).append(len(p["figs"]) - 1)
            secs = SECTIONS.setdefault(p["slug"], [])
            for g, ix in groups.items():
                hit = next((k for k, s in enumerate(secs) if s[0] == g and s[1] != "site"), None)
                if hit is None: secs.append((g, ix))
                else: secs[hit] = (g, list(secs[hit][1]) + ix) + tuple(secs[hit][2:])

# Pictures that belong to a guideline's own Art direction chapter, by figure index.
ART = {"alexander-wang": [59, 27, 31, 28, 29, 30], "verizon": R(56, 59), "compass": [12, 13, 6, 9], "wsj": [0, 12, 1, 10, 13, 14],
       "pratt": [9, 10, 11, 3, 4], "willow-and-wu": [1, 2], "lenka-ilic": R(6, 12) + [17, 18] + R(20, 25),
       "sarah-crowner": R(0, 3), "literature-paper": [5] + R(0, 3)}  # the cover, then the spreads
POSTERS = {"literature-paper": [4],  # shown on their own under the chapter
           "lenka-ilic": [4, 5, 19]}  # the engraving on the metal, shown with the mark
def art_figs(slug, figs, r, sizes, cap="figcaption", idx=None):
    """<figure>s for a guideline's Art direction chapter; the guideline's own css lays them out."""
    out = ""
    for k in ART[slug] if idx is None else idx:
        f = figs[k]; f = {**f, "cap": f.get("cap") or ""}
        c = f"<{cap}>{esc(f['cap'])}</{cap}>" if f["cap"] and slug not in NO_CAPTIONS else ""
        out += f"<figure>{media_tag(f, r, 2, sizes)}{c}</figure>"
    return out

# Every project with a prototype opens on it.
for p in P:
    if os.path.exists(os.path.join(OUT, "prototypes", p["slug"], "index.html")):
        secs = SECTIONS.setdefault(p["slug"], [])
        if not any(x[1] in ("site", "brief") for x in secs): secs.insert(0, ("Website", "site"))

def media_tag(f, r, n, sizes):
    if f["src"].endswith(".svg"): return f'<img src="{r}assets/{f["src"]}?v={VER}" width="{f["w"]}" height="{f["h"]}" alt="{esc(f["cap"])}" {"loading=lazy " if n > 1 else ""}decoding="async">'
    s = img(f["src"], 2400)
    if f.get("video"):
        v = os.path.join(OUT, "assets", f["video"])
        if not os.path.exists(v): shutil.copy2(os.path.join(SRC, "assets", f["video"]), v)
        return (f'<video src="{r}assets/{f["video"]}" poster="{r}{s}" muted playsinline loop preload="none" '
                f'aria-label="{esc(f["cap"])}"></video>')
    mx = f.get("max") or variants(re.sub(r"-\d+\.webp$", "", f["src"]))[-1]
    return (f'<img src="{r}{s}" srcset="{srcset(f["src"], r)}" sizes="{sizes.replace("MX", str(mx))}" '
            f'alt="{esc(f["cap"])}" {"loading=lazy " if n > 1 else ""}decoding="async">')

# Runs of pieces shown as one slideshow frame inside the stacked layout, by figure index.
SHOWS = {"alexander-wang": [[3, 4] + list(range(7, 12)), [6, 5, 12, 13, 16, 17]],
         # Haworth's research slides from the strategy deck click through as one deck
         "haworth": [[16, 17, 18]]}
# Slideshows with no ground: the picture alone, a progress line, then caption and counter pill
# (a click-through).
PLAINSHOW = {("clinique", 1)}
# Slideshows that also step forward on their own, slowly, while on screen.
AUTOSHOW = set()
# Pieces whose frame is white with no shadow (the piece already sits on white).
WHITE = {("alexander-wang", 0), ("alexander-wang", 1), ("alexander-wang", 2),
         # the Hall of Fame invitation, cut off its slide and set on white
         ("haworth", 13)}
# Slideshow runs drawn on a white ground with no shadow, by the run's first figure index.
WHITESHOW = {("alexander-wang", 3)}
# Pieces scaled inside their frame (1 = fit). The two bodywear logos are scaled so the
# word "bodywear" comes out the same width in both: it is 32.2% of the lockup image's
# width and 45.8% of the a mark image's width.
FIT = {("alexander-wang", 0): 1.1, ("alexander-wang", 1): 0.807, ("alexander-wang", 2): 1.15}
# Pieces forced to share one row, listed left to right by figure index.
PAIRS = {"verizon": [(56, 57), (58, 59)], "alexander-wang": [(0, 1), (18, 19)], "lenka-ilic": [(18, 19)], "pratt": [(19, 20), (23, 24), (25, 26)]}
# Explicit rows (left to right, by figure index) that override the automatic two/three-up grouping.
ROWS = {"alexander-wang": [(50, 62, 75), (76, 77, 78), (65, 72, 79, 80), (66, 81, 82, 83), (67, 84, 70, 85)]}  # each drop: its story card, then its lookbook
# Rows whose pieces share one grey ground, side by side at a common height (by the row's first index).
ONEFRAME = {("alexander-wang", 50), ("alexander-wang", 65), ("alexander-wang", 66), ("alexander-wang", 67), ("alexander-wang", 76)}
# Rows drawn a little smaller than the column, by the first figure index of the row.
SMALLROW = set()
# Figures replaced by a live piece.
LIVE = {("pratt", 19): holiday_card.html, ("alexander-wang", 52): sisters_title.campaign, ("alexander-wang", 56): sisters_title.heiress,
        ("alexander-wang", 50): aw_emails.row(50), ("alexander-wang", 76): aw_emails.row(76)}
# Pieces that run edge to edge across their row: no grey ground, no padding.
BLEED = {("alexander-wang", 46), ("alexander-wang", 71)}
# Rows drawn at a share of the column's width, by the first figure index of the row: the Hall of Fame
# invites 30% under their old size (the 1:1 pair frame already takes 20% off), the CoLab film 20% smaller.
SCALE = {("haworth", 11): .875, ("haworth", 20): .8}
# Pieces drawn a little smaller inside their frame.
INSET = {("verizon", 1)}  # the homepage is a GIF frame: drawn smaller so it is not stretched past its pixels

from PIL import Image as _PIL
_dims = {}
def portrait(f):
    """True when a piece is taller than wide; such pieces never get a full row to themselves."""
    src = f["src"]
    if src not in _dims:
        base = re.sub(r"-\d+\.webp$", "", src)
        vs = variants(base)
        try:
            path = os.path.join(SRC, "assets", f"{base}-{vs[0]}.webp")
            if not os.path.exists(path): path = os.path.join(OUT, "assets", f"{base}-{vs[0]}.webp")
            with _PIL.open(path) as im: _dims[src] = im.size
        except Exception: _dims[src] = (16, 9)
    w, h = _dims[src]
    return h > w * 1.08

def chunk(n):
    """Split a run of n tall pieces into rows of three, never leaving one alone."""
    if n <= 3: return [n]
    out = [3] * (n // 3)
    if n % 3 == 2: out.append(2)
    elif n % 3 == 1: out[-1] = 2; out.append(2)
    return out

def group(items, slug=""):
    """items: list of (fig, key). Wide pieces stand alone; runs of tall ones share a row, two or three up.
    A lone tall piece shares its row with the next piece. PAIRS rows keep their given left-to-right order."""
    rows, k = [], 0
    bykey = {key: (f, key) for f, key in items}
    forced = {}
    for pair in PAIRS.get(slug, []) + ROWS.get(slug, []):
        if all(key in bykey for key in pair):
            for key in pair: forced[key] = pair
    done = set()
    while k < len(items):
        key = items[k][1]
        if key in forced:
            pair = forced[key]
            if pair not in done:
                rows.append([bykey[x] for x in pair]); done.add(pair)
            k += 1; continue
        if not portrait(items[k][0]):
            rows.append(items[k:k + 1]); k += 1; continue
        j = k
        while j < len(items) and portrait(items[j][0]) and items[j][1] not in forced: j += 1
        n = j - k
        if n == 1:
            take = 2 if k + 1 < len(items) else 1
            rows.append(items[k:k + take]); k += take; continue
        for c in chunk(n):
            rows.append(items[k:k + c]); k += c
    return rows

def frame(f, r, n, sizes, slug, key):
    white = " is-white" if (slug, key) in WHITE else ""
    white += " is-inset" if (slug, key) in INSET else ""
    white += " is-bleed" if (slug, key) in BLEED else ""
    fit = f' style="--fit:{FIT[(slug, key)]}"' if (slug, key) in FIT else ""
    white += " is-fit" if fit else ""
    return f'<div class="stack-frame{white}"{fit}>' + media_tag(f, r, n, sizes) + '</div>'

def show_html(items, r, slug=""):
    slides = []
    for row in group(items):
        cap = ", ".join(f["cap"] for f, _ in row)
        inner = "".join(media_tag(f, r, 2, "(max-width: 900px) 100vw, min(96vw, MXpx)" if len(row) == 1 else "(max-width: 900px) 50vw, 30vw")
                        for f, _ in row)
        slides.append((len(row), cap, inner))
    html = "".join(f'<figure class="show-slide show-{c}{" is-on" if n == 0 else ""}" data-cap="{esc(cap)}">{inner}</figure>'
                   for n, (c, cap, inner) in enumerate(slides))
    if (slug, items[0][1]) in PLAINSHOW:
        arrow = '<svg viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="{}"/></svg>'
        f = items[0][0]
        return (f'<div class="stack-row stack-full"><div class="stack-item show is-plain" role="group" aria-label="Campaign images" aria-roledescription="carousel" style="--ar:{f["w"]}/{f["h"]};--on:{1 / len(slides):.4f}">'
                f'<div class="show-frame">{html}'
                '<button type="button" class="hit hit-prev" tabindex="-1" aria-hidden="true"></button>'
                '<button type="button" class="hit hit-next" tabindex="-1" aria-hidden="true"></button></div>'
                '<div class="show-line" aria-hidden="true"><i></i></div>'
                f'<div class="show-bar"><span class="show-cap" aria-live="polite">{esc(slides[0][1])}</span>'
                f'<span class="show-pill"><button type="button" class="show-prev" aria-label="Previous image">{arrow.format("M13.5 8h-11M7 3.5 2.5 8 7 12.5")}</button>'
                f'<span class="show-n">1/{len(slides)}</span>'
                f'<button type="button" class="show-next" aria-label="Next image">{arrow.format("M2.5 8h11M9 3.5 13.5 8 9 12.5")}</button></span></div></div></div>')
    return (f'<div class="stack-row stack-full"><div class="stack-item show"{" data-auto" if slug in AUTOSHOW else ""} aria-roledescription="carousel">'
            f'<div class="stack-frame show-frame{" is-white" if (slug, items[0][1]) in WHITESHOW else ""}">{html}'
            '<button type="button" class="hit hit-prev" aria-label="Previous image"></button>'
            '<button type="button" class="hit hit-next" aria-label="Next image"></button></div>'
            f'<div class="show-bar"><span class="show-n">01 / {len(slides):02d}</span><span class="show-cap">{esc(slides[0][1])}</span>'
            '<span class="show-ctrls"><button type="button" class="pill-btn show-prev" aria-label="Previous image">←</button>'
            '<button type="button" class="pill-btn show-next" aria-label="Next image">→</button></span></div></div></div>')

def deck_html(title, figs, r, first, idx=(), slug="", note=""):
    """Stacked media: wide pieces get a full-width frame,
    tall ones sit two or three to a row, and set runs play as one slideshow frame."""
    idx = list(idx) or list(range(len(figs)))
    items = list(zip(figs, idx))
    runs = {run[0]: set(run) for run in SHOWS.get(slug, [])}
    blocks, k, plain = [], 0, []
    while k < len(items):
        if items[k][1] in runs:
            if plain: blocks.append(("rows", plain)); plain = []
            run = runs[items[k][1]]; j = k
            while j < len(items) and items[j][1] in run: j += 1
            blocks.append(("show", items[k:j])); k = j; continue
        plain.append(items[k]); k += 1
    if plain: blocks.append(("rows", plain))
    out, n = [], 0
    for kind, its in blocks:
        if kind == "show":
            out.append(show_html(its, r, slug)); n += len(its); continue
        for row in group(its, slug):
            if (slug, row[0][1]) in LIVE: out.append(LIVE[(slug, row[0][1])](r, VER)); n += len(row); continue
            cls = {1: "stack-full", 2: "stack-pair", 3: "stack-trio"}.get(len(row), "stack-full")
            if len(row) == 1 and portrait(row[0][0]): cls += " is-tall"
            if len(row) > 1 and not any(portrait(f) for f, _ in row): cls += " is-wide"
            if (slug, row[0][1]) in SMALLROW: cls += " is-small"
            if len(row) == 1 and (slug, row[0][1]) in BLEED: cls += " is-bleed"
            sc = SCALE.get((slug, row[0][1]))
            sizes = {1: "(max-width: 900px) 100vw, min(96vw, MXpx)", 2: "(max-width: 900px) 100vw, 48vw", 3: "(max-width: 900px) 100vw, 32vw"}.get(len(row), "(max-width: 900px) 50vw, 24vw")
            if (slug, row[0][1]) in ONEFRAME:
                for f, _ in row: portrait(f)
                ar = [_dims[f["src"]][0] / _dims[f["src"]][1] for f, _ in row]
                imgs = "".join(f'<span class="grp-cell" style="flex:{a:.4f} 1 0">'
                               + media_tag(f, r, n + 2, f"(max-width: 900px) {round(100 * a / sum(ar))}vw, {round(86 * a / sum(ar))}vw") + '</span>'
                               for (f, _), a in zip(row, ar))
                cap = ", ".join(f["cap"] for f, _ in row if f["cap"])
                out.append(f'<div class="stack-row stack-full is-group" style="--ar:{sum(ar):.3f}"><figure class="stack-item"><div class="stack-frame is-group">{imgs}</div>'
                           f'<figcaption>{esc(cap)}</figcaption></figure></div>'); n += len(row); continue
            body = "".join('<figure class="stack-item">' + frame(f, r, n + j if first else n + j + 2, sizes, slug, key)
                           + f'<figcaption>{esc(f["cap"])}</figcaption></figure>' for j, (f, key) in enumerate(row))
            out.append(f'<div class="stack-row {cls}{" is-scaled" if sc else ""}"{f" style=--w:{sc}" if sc else ""}>{body}</div>'); n += len(row)
    out = [o + prattfolio_shapes.html(r, VER) if "prattfolio-2017" in o else o for o in out]   # the cover's shapes float under it
    return (f'<section class="sec stack" aria-label="{esc(title)}"><h2 class="sec-h">{esc(title)}</h2>'
            + (f'<p class="sec-note">{esc(note)}</p>' if note else "") + "".join(out) + "</section>")

def banners_html(title, figs, r):
    """Photographs of the banners straight under the website: the first at full width, the others in one row of equal height."""
    fig = lambda f, s, st="": f'<figure{st}>{media_tag(f, r, 3, s)}<figcaption>{esc(f["cap"])}</figcaption></figure>'
    ar = [f["w"] / f["h"] for f in figs[1:]]
    return (f'<section class="sec banners" aria-label="{esc(title)}">{fig(figs[0], "100vw")}<div class="banners-row">'
            + "".join(fig(f, f"(max-width: 700px) 100vw, {round(100 * a / sum(ar))}vw", f' style="flex:{a:.4f} 1 0"') for f, a in zip(figs[1:], ar)) + "</div></section>")

def duo_html(figs, row, scale, r):
    """One grey ground holding the row's pieces at a shared height that fits the screen."""
    ar = sum((f["w"] / f["h"]) if f.get("h") else 1 for f in figs)
    imgs = "".join(media_tag(f, r, 2, "(max-width: 900px) 60vw, 50vw").replace("<img ", f'<img style="aspect-ratio:{f["w"]}/{f["h"]}" ', 1)
                   for f in figs)
    cap = ", ".join(f["cap"] for f in figs if f["cap"])
    return (f'<figure class="piece duo" style="--s:{scale};--ar:{ar:.4f};--n:{len(figs)}">'
            f'<div class="duo-ground">{imgs}</div><figcaption>{esc(cap)}</figcaption></figure>')

def turn_html(figs, scale, panels, cls, r):
    """Front and back as one sheet that turns over."""
    f = figs[0]; sizes = "(max-width: 900px) 100vw, " + ("74vw" if "paper" in cls else "50vw")
    front, back = (media_tag(x, r, 2, sizes) for x in figs[:2])
    front = front.replace("<img ", f'<img style="aspect-ratio:{f["w"]}/{f["h"]}" ', 1)
    back = back.replace("<img ", '<img class="turn-back" ', 1)
    return (f'<figure class="piece duo turn{cls}" data-panels="{panels}" style="--s:{scale};--ar:{f["w"] / f["h"]:.4f};--n:1">'
            f'<div class="duo-ground"><span class="turn-sheet">{front}{back}</span></div><figcaption>{esc(f["cap"])}</figcaption></figure>')

def malign(figs, row, scale, slug, k, r):
    """The Malign Influence poster is one sheet: text and photos come in once from the sides, then it turns every ten seconds (pieces cut by malign_motion.py)."""
    if (slug, k) in TURN: return turn_html(figs, scale, *TURN[(slug, k)], r)
    if (slug, k) != ("isaac-howell", 2): return duo_html(figs, row, scale, r)
    duo = duo_html(figs[:1], row[:1], scale, r)
    a = f"{r}assets/isaac-howell/"
    return (duo.replace('class="piece duo"', f'class="piece duo malign" data-atlas="{a}malign-atlas.webp?v={VER}" data-back="{a}drop11-1600.webp" data-photo="{a}malign-photo.webp?v={VER}"', 1)
            + f'<script src="{r}js/malign-data.js?v={VER}" defer></script><script src="{r}js/malign.js?v={VER}" defer></script>')

# The swipe dots printed on Sasha's posters, redrawn live over the print so the blue one swipes along:
# left edge, run width, dot size and centre line in % of the poster, the printed position, the grey.
SWIPE = {("sasha-sedelnikov", k): (38.740, 18.187, 2.366, 94.866, 1, "#6f6f6f") for k in (0, 2, 3, 4, 5)}
SWIPE[("sasha-sedelnikov", 1)] = (41.292, 13.746, 1.752, 95.923, 0, "#818181")

def swipe(media, slug, k):
    if (slug, k) not in SWIPE: return media
    x, w, d, y, at, grey = SWIPE[(slug, k)]
    return (f'<span class="poster">{media}<span class="swipe" aria-hidden="true" style="--x:{x}%;--w:{w}%;--y:{y}%;--d:{100 * d / w:.3f}%;'
            f'--step:{(100 - 100 * d / w) / 5:.3f}%;--at:{at};--grey:{grey}">' + "<i></i>" * 6 + "<b></b></span></span>")

# Posters hung on a ground of colour, edge to edge: .flow-ground in site.css.
GROUND = {"sasha-sedelnikov"}

def flow_html(title, figs, idx, slug, r, kind, note):
    if kind == "duo":
        rows, plain, by, k = DUO.get(slug, {}), [], dict(zip(idx, figs)), 0
        blocks, seen = [], set()
        def flush():
            if plain:
                st = " is-stacked" if (slug, plain_keys[0]) in STACKED else ""
                blocks.append(f'<div class="flow-items duo-grid{st}">' + "".join(
                    '<figure class="piece">' + media_tag(f, r, 2, "(max-width: 900px) 100vw, " + ("64vw" if st else "48vw"))
                    + f'<figcaption>{esc(f["cap"])}</figcaption></figure>' for f in plain) + '</div>')
                plain.clear(); plain_keys.clear()
        plain_keys = []
        for k in idx:
            if k in seen: continue
            if k in rows and all(x in by for x in rows[k][0]):
                flush(); row, sc = rows[k]; seen.update(row)
                blocks.append(malign([by[x] for x in row], row, sc, slug, k, r))
            else:
                plain.append(by[k]); plain_keys.append(k); seen.add(k)
        flush()
        return (f'<section class="sec flow flow-duo"><h2 class="sec-h">{esc(title)}</h2>'
                + (f'<p class="sec-note">{esc(note)}</p>' if note else "") + "".join(blocks)
                + (f'<script src="{r}js/turn.js?v={VER}" defer></script>' if title == TURN_LAST.get(slug) else "") + "</section>")
    cls = {"row": "flow-row", "row-small": "flow-row flow-row-small", "row-70": "flow-row flow-row-70", "scroll": "flow-scroll", "pair": "flow-pair", "pair-small": "flow-pair", "strip": "flow-strip"}[kind]
    sizes = {"row": "(max-width: 900px) 100vw, 34vw", "row-small": "(max-width: 900px) 82vw, 28vw", "row-70": "(max-width: 900px) 70vw, 30vw", "scroll": "(max-width: 900px) 100vw, min(1200px, 90vw)",
             "pair": "(max-width: 900px) 100vw, 48vw", "pair-small": "(max-width: 900px) 100vw, 48vw", "strip": "30vw"}[kind]
    if slug == "sarah-crowner": sizes = "(max-width: 900px) 100vw, min(94vw, (100svh - 130px) * 1.57)"  # the spreads fill the screen
    items = "".join(f'<figure class="piece{" is-small" if (slug, k) in SMALL else ""}">' + swipe(media_tag(f, r, 2, sizes), slug, k)
                    + f'<figcaption>{esc(f["cap"])}</figcaption></figure>' for k, f in zip(idx, figs))
    if slug in GROUND: cls += " flow-ground"
    return (f'<section class="sec flow {cls}"><h2 class="sec-h">{esc(title)}</h2>'
            + (f'<p class="sec-note">{esc(note)}</p>' if note else "") + f'<div class="flow-items">{items}</div></section>')

# desktop window height at 1440 wide, where the original screens are not 1440x900
SITE_H = {"pratt": 811, "chess-irl": 810}
SITE_WIDE = {"chess-irl"}  # the browser window as wide as the page, no title over it
# prototypes whose phone opens on another page than the browser, so the two never show the same pictures
SITE_PHONE = {"fadaa": "home.html", "furniture": "sofa.html", "alexander-wang": "newsletter.html"}
# a second page of the prototype that the browser can switch to: (page, button label)
SITE_PAGE = {"alexander-wang": ("newsletter.html", "Newsletter")}

# Projects whose photos carry no visible text; the descriptions stay as alt text.
NO_CAPTIONS = {"lenka-ilic", "isaac-howell"}
# Projects whose own website already says what they are, so the page does not repeat it.
NO_OVERVIEW = {"indoor-plant-care"}
# Projects whose page opens on the client's wordmark, set live in its own typeface, on white.
LOGO_HERO = {"lenka-ilic": ("Lenka Ilic", "prototypes/lenka-ilic/fonts/Roobert-Regular.woff2")}

def logo_hero_html(slug, r):
    word, font = LOGO_HERO[slug]
    return (f'<section class="logo-hero" aria-label="{esc(word)} wordmark" style="--logo-font:url({r}{font})">'
            f'<p class="logo-hero-w" aria-hidden="true">{esc(word)}</p></section>')

# Business cards cut from a sheet into single cards, shown side by side at one size.
CARDS = {"lenka-ilic": [("card-lenka", "Lenka Ilic, Principal Designer"), ("card-william", "William Schmidt, Managing Director")]}

def cards_html(slug, title, r):
    items = "".join(f'<figure class="bcard"><img src="{r}assets/{slug}/{n}-1158.webp" srcset="{r}assets/{slug}/{n}-600.webp 600w, '
                    f'{r}assets/{slug}/{n}-1158.webp 1158w" sizes="(max-width: 900px) 60vw, 26vw" width="1158" height="681" '
                    f'alt="Business card, {esc(cap)}" loading="lazy" decoding="async"></figure>' for n, cap in CARDS[slug])
    return (f'<section class="sec stack" aria-label="{esc(title)}"><h2 class="sec-h">{esc(title)}</h2>'
            f'<div class="stack-row stack-full"><figure class="stack-item"><div class="stack-frame bcards">{items}</div>'
            f'<figcaption>{esc(title)}</figcaption></figure></div></section>')

def site_html(slug, name, r, page="index.html", heading="Website, live prototype", what="website prototype"):
    if slug == "applecare-one": return applecare_phones.section(r, VER) + "\n" + applecare_guide.html(r, VER)
    pdir = os.path.join(OUT, "prototypes", slug)
    if not os.path.exists(os.path.join(pdir, page)): return ""
    extra = ""
    own_lib = any(x[2:3] == ("chlib",) for x in SECTIONS.get(slug, []))
    if page == "index.html" and not own_lib and os.path.exists(os.path.join(pdir, "library.html")):
        extra = '<button type="button" class="pill-btn" data-page="library.html" aria-pressed="false">Design library</button>'
    if page == "index.html" and slug in SITE_PAGE:
        extra = f'<button type="button" class="pill-btn" data-page="{SITE_PAGE[slug][0]}" aria-pressed="false">{SITE_PAGE[slug][1]}</button>'
    src = f"{r}prototypes/{slug}/{page}"
    fh = f' data-h="{SITE_H[slug]}"' if slug in SITE_H and page == "index.html" else ""
    phone = f"{r}prototypes/{slug}/{SITE_PHONE[slug]}" if slug in SITE_PHONE and page == "index.html" else src
    return f"""<section class="sec site site-tall{" site-wide" if slug in SITE_WIDE else ""}" aria-label="{esc(name)} {what}">
  {"" if slug in SITE_WIDE else f'<h2 class="sec-h">{esc(heading)}</h2>'}
  <div class="site-bar">
    <div class="site-views">{extra}</div>
    <a class="pill-btn" href="{src}?v={VER}" target="_blank" rel="noopener">Open in new tab ↗</a>
  </div>
  <div class="site-stage">
    <div class="site-browser">
      <div class="site-chrome" aria-hidden="true"><span class="site-dots"><i></i><i></i><i></i></span><span class="site-url">{esc(name)}</span></div>
      <div class="site-view"><div class="site-frame" data-w="1440"{fh}><iframe src="{src}?v={VER}" data-home="{src}" title="{esc(name)} {what}, desktop" loading="lazy"></iframe></div></div>
    </div>
    <div class="site-phone">
      <div class="site-view"><div class="site-frame" data-w="390"><iframe src="{phone}?v={VER}" data-home="{phone}" title="{esc(name)} {what}, mobile" loading="lazy"></iframe></div></div>
    </div>
  </div>
</section>"""

# ---------- typefaces ----------
# Dada is built by dada_font.py (its neutral letters are Archivo, under the SIL Open Font License) and has a page of its own,
# dada_page.py. Spiritual Labour is Polina's own drawing: spiritual_font.py builds the files, spiritual_page.py the page.
TYPEFACES = ("dada", "spiritual-labour")

for i, p in enumerate(P):
    r = "../"
    nxt = P[(i + 1) % len(P)]
    _sc = p.get("scope")  # a scope with commas of its own, kept whole as the last part of meta
    meta_parts = [x.strip() for x in (p["meta"].removesuffix(_sc).rstrip(", ") if _sc else p["meta"]).split(",")] + ([_sc] if _sc else [])
    role = ", ".join(meta_parts[1:-1]) if len(meta_parts) > 2 else ""
    figs = p["figs"]
    # Typefaces show only their specimen (tester, waterfall, glyphs), no slide carousel.
    secs = [] if p["slug"] in TYPEFACES else SECTIONS.get(p["slug"], [("Presentation", list(range(len(figs))))])
    used = {k for s in secs if s[1] not in ("chposters", "chmotion", "chguide", "site", "yalumni", "cards", "guide", "brief", "vguide", "rguide", "vstore", "uguide", "vprint", "vdigital", "fguide", "iguide", "mguide", "fadaa", "bguide", "cguide", "cprint", "cmarks", "ident", "wguide", "sguide", "qguide", "vault", "sbook") for k in s[1]}
    rest = [] if p["slug"] in TYPEFACES else [k for k in range(len(figs)) if k not in used and k not in DROP.get(p["slug"], ())]
    if rest: print(f"{p['slug']}: figs {rest} are in no section, so not on the page")
    out, first = [], True
    for s in secs:
        title, idx = s[0], s[1]
        kind = s[2] if len(s) > 2 else "deck"
        note = s[3] if len(s) > 3 else ""
        if idx == "site":
            out.append(site_html(p["slug"], p["name"], r)); continue
        if kind == "hide": continue
        if kind == "banners":
            out.append(banners_html(title, [figs[k] for k in idx], r)); continue
        if kind == "live":
            out.append(site_html(p["slug"], p["name"], r, note, f"{title}, live prototype", f"{title.lower()} prototype")); continue
        if isinstance(idx, str) and idx in chess_guide.PART:
            out.append(chess_guide.PART[idx](r, VER)); continue
        if idx == "guide":
            out.append(site_html(p["slug"], p["name"], r, "guidelines.html", title, "brand guidelines")); continue
        if idx == "brief":
            out.append(haworth_brief.html(r, VER, site_html(p["slug"], p["name"], r).replace('class="sec site site-tall"', 'class="site site-tall site-bare"'))); continue
        if idx == "vguide":
            out.append(verizon_guide.html(r, VER)); continue
        if idx == "vprint":
            out.append(verizon_print.html(r, VER)); continue
        if idx == "vdigital":
            out.append(verizon_print.digital(r, VER)); continue
        if idx == "rguide":
            out.append(verizon_retail.html(r, VER)); continue
        if idx == "vstore":
            out.append(verizon_store.html(r, VER)); continue
        if idx == "uguide":
            out.append(verizon_ultra.html(r, VER, art_figs("verizon", figs, r, "(max-width: 700px) 94vw, 46vw"))); continue
        if kind == "chlib":
            out.append(chobani_library.html(r, VER)); continue
        if idx == "cguide":
            out.append(compass_guide.html(r, VER, compass_print.mailer_fig(r, VER) + compass_print.erez_figs(r, VER))); continue
        if idx == "cprint":
            out.append(compass_print.html(r, VER, figs, media_tag)); continue
        if idx == "cmarks":
            out.append(compass_marks.html(r, VER)); continue
        if idx == "vault":
            out.append(vault_guide.html(r, VER)); continue
        if idx == "sguide":
            out.append(flagship_guide.html(r, VER)); continue
        if idx == "ident" and p["slug"] == "willow-and-wu": continue  # willow_page.py lays the whole page out
        if idx == "ident":
            out.append(identity_guides.html(p["slug"], r, VER, art_figs(p["slug"], figs, r, "(max-width: 800px) 86vw, " + ("17vw" if p["slug"] == "wsj" else "60vw")) if p["slug"] in ART else "",
                       art_figs(p["slug"], figs, r, "(max-width: 800px) 94vw, 50vw", idx=POSTERS[p["slug"]]) if p["slug"] in POSTERS else "")); continue
        if idx == "yalumni":
            out.append(young_alumni_axo.html(r, VER)); continue
        if idx == "wguide":
            out.append(aw_guide.html(r, VER, art_figs("alexander-wang", figs, r, "(max-width: 900px) 76vw, 40vw"))); continue
        if idx == "wshop":
            out.append(aw_gallery.html(r, VER)); continue
        if idx == "bguide":
            out.append(bts_guide.html(r, VER)); continue
        if idx == "fadaa":
            out.append(fadaa_guide.html(r, VER)); continue
        if idx == "mguide":
            out.append(van_guide.html(r, VER)); continue
        if idx == "qguide":
            out.append(clinique_guide.html(r, VER)); continue
        if idx == "iguide":
            out.append(indoor_guide.html(r, VER)); continue
        if idx == "fguide":
            out.append(furniture_guide.html(r, VER)); continue
        if idx == "sbook":
            out.append(sedelnikov_book.html(r, VER)); continue
        if idx == "cards":
            out.append(cards_html(p["slug"], title, r)); continue
        fs = [figs[k] for k in idx if k < len(figs)]
        if not fs: continue
        out.append(deck_html(title, fs, r, first, [k for k in idx if k < len(figs)], p["slug"], note) if kind == "deck" else flow_html(title, fs, idx, p["slug"], r, kind, note))
        first = False
    desc = "".join(f"<p>{esc(x)}</p>" for x in p["desc"])
    prv = P[(i - 1) % len(P)]
    out = [o for o in out if o]
    sub = role or meta_parts[-1]
    items = "".join(f"<li>{esc(x)}</li>" for x in p["desc"])
    overview = (f'<section class="sec overview"><div class="overview-head"><h2 class="sec-h">Overview</h2>'
                f'<p class="overview-sub">{esc(sub)}</p></div><ul class="overview-body{" is-one" if len(p["desc"]) == 1 else ""}">{items}</ul></section>') if p["desc"] and p["slug"] not in NO_OVERVIEW else ""
    if p["slug"] in SITE_WIDE: overview = re.sub(r'<div class="overview-head">.*?</div>', "", overview, flags=re.S).replace('class="sec overview"', 'class="sec overview is-bare" aria-label="Overview"')  # no titles on this page
    # Overview sits after the first piece of work, so the page opens on the work itself.
    # (a site prototype followed by its business cards or its banners counts as that first piece)
    lead = 2 if len(secs) > 1 and secs[0][1] == "site" and (secs[1][1] == "cards" or secs[1][-1] == "banners") else 1
    body = out[:lead] + [overview] + out[lead:]
    if p["slug"] == "sasha-sedelnikov":  # a show and a book: each opens with its own stripe in place of one Overview
        body = [sedelnikov_book.show(r, VER), out[0].replace('<h2 class="sec-h">Poster series</h2>', "")] + out[1:]
    if p["slug"] in NO_CAPTIONS:
        body = [re.sub(r"<figcaption>.*?</figcaption>", "", o) for o in body]
    services = "".join(f"<li>{esc(TAGNAME.get(t, t))}</li>" for t in p["tags"])
    h1 = f'<h1 class="display case-h">{esc(p["name"])},<br><span>{esc(meta_parts[-1])}</span></h1>'
    if p["slug"] in LOGO_HERO:
        hero = logo_hero_html(p["slug"], r).replace("</section>", f'<h1 class="vh">{esc(p["name"])}, {esc(meta_parts[-1])}</h1></section>')
    else:
        hero = f'<section class="case-hero">\n  {h1}\n</section>'
    if p["slug"] == "pratt":  # two projects on one page: the campus banners first, then the website under its own title
        hero = campus_banners.project(r, esc(role)) + "\n" + hero.replace('class="case-hero"', 'class="case-hero case-second"').replace("<h1", "<h2").replace("</h1>", "</h2>")
    if p["slug"] == "spiritual-labour":
        write(f"projects/{p['slug']}.html", head(f"{p['name']}, {D.NAME}", r, p["meta"], page_bg(p["slug"])) + header(r, "work") + spiritual_page.html(r, VER, p, prv, nxt) + footer(r)); continue
    if p["slug"] == "willow-and-wu":
        meta = (f'<dl class="case-meta"><div><dt>Client</dt><dd>{esc(meta_parts[0])}</dd></div><div><dt>Year</dt><dd>{esc(YEARS.get(p["slug"], p["year"]))}</dd></div>'
                f'<div><dt>Scope</dt><dd>{esc(meta_parts[-1])}</dd></div><div class="case-services"><dt>Services</dt><dd><ul>{services}</ul></dd></div></dl>')
        pn = (f'<nav class="case-pn" aria-label="More projects">\n  <a class="case-prev" href="{r}projects/{prv["slug"]}.html"><span>Prev:</span>{esc(prv["name"])}</a>\n'
              f'  <a class="case-next" href="{r}projects/{nxt["slug"]}.html"><span>Next:</span>{esc(nxt["name"])}</a>\n</nav>')
        write(f"projects/{p['slug']}.html", head(f"{p['name']}, {D.NAME}", r, p["meta"], page_bg(p["slug"])) + header(r, "work")
              + willow_page.html(r, VER, p, art_figs(p["slug"], figs, r, "(max-width: 800px) 100vw, 60vw"), h1, meta, pn) + footer(r)); continue
    write(f"projects/{p['slug']}.html", head(f"{p['name']}, {D.NAME}", r, p["meta"], page_bg(p["slug"])) + header(r, "work") + f"""<main id="main" class="page project">
{hero}
<dl class="case-meta">
  <div><dt>Client</dt><dd>{esc(meta_parts[0])}</dd></div>
  <div><dt>Year</dt><dd>{esc(YEARS.get(p['slug'], p['year']))}</dd></div>
  {f'<div><dt>Role</dt><dd>{esc(role)}</dd></div>' if role else '<div><dt>Scope</dt><dd>' + esc(meta_parts[-1]) + '</dd></div>'}
  <div class="case-services"><dt>Services</dt><dd><ul>{services}</ul></dd></div>
</dl>

{dada_page.html(r, VER, p) if p["slug"] == "dada" else ""}
{chr(10).join(o for o in body if o)}

<nav class="case-pn" aria-label="More projects">
  <a class="case-prev" href="{r}projects/{prv['slug']}.html"><span>Prev:</span>{esc(prv['name'])}</a>
  <a class="case-next" href="{r}projects/{nxt['slug']}.html"><span>Next:</span>{esc(nxt['name'])}</a>
</nav>
</main>
""" + footer(r))
# fonts + favicon
for w in ("Regular", "Medium"):
    dst = os.path.join(OUT, "fonts", f"PPTelegraf-{w}.woff2")
    if not os.path.exists(dst):
        f = TTFont(os.path.join(SRC, "fonts", f"PPTelegraf-{w}.otf")); f.flavor = "woff2"; f.save(dst)
open(os.path.join(OUT, "favicon.svg"), "w").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#000"/>'
    '<text x="32" y="42" font-family="Helvetica,Arial" font-weight="700" font-size="28" fill="#f7f7f7" text-anchor="middle">PV</text></svg>')
print("built", len(P), "projects")
