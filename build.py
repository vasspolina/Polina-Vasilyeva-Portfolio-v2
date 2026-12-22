"""Builds the site from content.json and the source portfolio's assets.

    python3 build.py --src path/to/Polina-Vasilyeva-Portfolio

content.json holds every project (title, tags, year, description, slides).
Images are copied from <src>/assets at three widths: thumb, slide, cover.
"""
import json, os, re, shutil, sys, html, argparse, importlib.util, time
from fontTools.ttLib import TTFont
VER = str(int(time.time()))

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
args = ap.parse_args()
SRC = args.src
OUT = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location("data", os.path.join(SRC, "data.py"))
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
P = json.load(open(os.path.join(OUT, "content.json")))
# New projects arrive as manifests in _incoming/<slug>.json with a "project" block; their slides are
# merged into sections further down.
_seen = {p["slug"] for p in P}
_inc = os.path.join(OUT, "_incoming")
for _f in sorted(os.listdir(_inc)) if os.path.isdir(_inc) else []:
    if not _f.endswith(".json"): continue
    _m = json.load(open(os.path.join(_inc, _f))); _pr = _m.get("project"); _slug = _f[:-5]
    if not _pr or _slug in _seen or not _m.get("slides"): continue
    _meta = ", ".join(x for x in [_pr.get("client", _pr["name"]), _pr.get("role", ""), _pr.get("scope", "")] if x)
    P.append({"slug": _slug, "name": _pr["name"], "tags": _pr.get("tags", []), "work": _pr.get("scope", ""),
              "year": str(_pr.get("year", "")), "group": "", "cover": _m["slides"][0]["src"],
              "desc": _pr.get("desc", []), "meta": _meta, "figs": [], "_new": True})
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
        out = []
        for f in os.listdir(os.path.join(SRC, "assets", d)):
            m = re.fullmatch(re.escape(stem) + r"-(\d+)\.webp", f)
            if m: out.append(int(m.group(1)))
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
        "clinique": 5, "chobani": 0, "furniture": 0, "florida-blue": 4, "pratt": 6, "literature-paper": 0,
        "sarah-crowner": 4, "isaac-howell": 0, "sasha-sedelnikov": 0, "indoor-plant-care": 2, "van-meekren": 2}
# Covers that are already a white ground: shown on white, without the grey card background.
BARE = {"bts-advocaten", "lenka-ilic"}
def media_cls(p): return "card-media is-bare" if p["slug"] in BARE else "card-media"
for p in P:
    if p["slug"] in PICK and PICK[p["slug"]] < len(p["figs"]):
        p["cover"] = p["figs"][PICK[p["slug"]]]["src"]

# ---------- shared chrome ----------
CATS = [("web", "Web"), ("mobile", "Mobile"), ("ecommerce", "Ecommerce"), ("brand", "Brand"),
        ("product", "UX and Product"), ("editorial", "Editorial"), ("strategy", "Strategy"), ("social", "Social")]
CAT_COVER = {"all": "verizon", "web": "haworth", "mobile": "chobani", "ecommerce": "alexander-wang",
             "brand": "compass", "product": "florida-blue", "editorial": "pratt",
             "strategy": "furniture", "social": "wsj"}

def head(title, root, desc=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc or D.INTRO)}">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}fonts/PPTelegraf-Medium.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}css/site.css?v={VER}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

def header(root, current):
    def cur(k): return ' aria-current="page"' if k == current else ""
    cats = "".join(
        f'<li><a href="{root}work.html#{k}" data-preview="{root}{img(BY[CAT_COVER[k]]["cover"], 1200)}">{n}</a></li>'
        for k, n in [("all", "All Work")] + CATS)
    first = root + img(BY[CAT_COVER["all"]]["cover"], 1200)
    return f"""<header class="site-header">
  <a class="logo" href="{root}index.html" aria-label="{esc(D.NAME)}, home">PV.</a>
  <nav class="nav" aria-label="Primary">
    <ul class="nav-pill">
      <li class="has-menu"><a href="{root}work.html"{cur('work')}><span>Work</span></a></li>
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
    <p><a href="{root}work.html">Work</a><br><a href="{root}about.html">About</a><br><a href="{root}resume.html">Resume</a></p>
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
def card(p, root, size, want=1600):
    c = img(p["cover"], want)
    return f"""<article class="card card-{size}" data-tags="{' '.join(p['tags'])}">
  <a href="{root}projects/{p['slug']}.html">
    <div class="{media_cls(p)}"><img src="{root}{c}" srcset="{srcset(p['cover'], root)}" sizes="{SIZES[size]}" alt="{esc(p['name'])}" loading="lazy" decoding="async"></div>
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
HERO = ["furniture", "verizon", "clinique", "haworth", "chobani", "alexander-wang"]
SELECTED = ["verizon", "wsj", "furniture", "compass", "haworth", "clinique", "chobani",
            "alexander-wang", "florida-blue", "lenka-ilic", "pratt", "literature-paper"]
LAYOUT = ["half"] * len(SELECTED)

slides = "".join(
    f'<a class="hero-slide{" is-on" if i == 0 else ""}" href="projects/{s}.html" aria-hidden="{"false" if i == 0 else "true"}">'
    f'<img src="{img(BY[s]["cover"], 2400)}" srcset="{srcset(BY[s]["cover"])}" sizes="100vw" alt="{esc(BY[s]["name"])}" {"" if i == 0 else "loading=lazy"} decoding="async">'
    f'<span class="hero-tag">{esc(BY[s]["name"])}</span></a>'
    for i, s in enumerate(HERO))
dots = "".join(f'<button type="button" class="dot{" is-on" if i == 0 else ""}" aria-label="Slide {i+1}"></button>' for i in range(len(HERO)))
grid = "\n".join(card(BY[s], "", LAYOUT[i]) for i, s in enumerate(SELECTED))

write("index.html", head(f"{D.NAME}, {D.ROLE}", "") + header("", "home") + f"""<main id="main">
<section class="hero">
  <h1 class="display hero-h">{esc(D.INTRO)}</h1>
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
</main>
""" + footer(""))

# ---------- work ----------
filt = '<button type="button" class="filter is-on" data-filter="all" aria-pressed="true">All Work</button>' + "".join(
    f'<button type="button" class="filter" data-filter="{k}" aria-pressed="false">{n}</button>' for k, n in CATS)
allcards = "\n".join(card(p, "", "half", 1600) for p in P)
rows = "".join(f"""<a class="idx-row" href="projects/{p['slug']}.html" data-tags="{' '.join(p['tags'])}">
  <span>{esc(p['name'])}</span><span class="muted">{esc(p['work'])}</span><span class="muted">{esc(p['year'])}</span></a>""" for p in P)
write("work.html", head(f"Work, {D.NAME}", "") + header("", "work") + f"""<main id="main" class="page">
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
# Indices point into the project's figs; any fig no section names lands in a closing "More" deck.
def R(a, b): return list(range(a, b + 1))
SECTIONS = {
    "verizon": [("Digital", [1, 2, 7, 34, 88, 91]), ("Retail banners and pricing", R(3, 14)),
                ("The checkmark", [0] + R(15, 24)), ("Typography", R(25, 29)),
                ("Diagrid, network and colour", R(30, 38)), ("Retail SEM system", R(39, 68)),
                ("Retail strategy and future state", [x for x in R(69, 94) if x not in (88, 91)])],
    "haworth": [("Identity", R(0, 3)), ("Website", [4, 5]), ("Social media", [6]),
                ("Art direction and events", R(7, 15)), ("Research and motion", R(16, 20)),
                ("Brand book, strategy and identity", R(21, 47)),
                ("Brand book, layout and art direction", R(48, 79)),
                ("Brand book, materials and templates", R(80, 114))],
    "alexander-wang": [("Identity and packaging", R(0, 11)), ("Retail displays", R(12, 20)),
                       ("Campaigns, social and out of home", R(21, 31)),
                       ("Flagship installations and animation", R(32, 47)),
                       ("Ecommerce and email", [48, 49, 50, 51, 57, 58, 62]),
                       ("SISTERS campaign", [52, 53, 54, 55, 56, 59]),
                       ("Stores and story cards", [60, 61] + R(63, 70))],
    "furniture": [("Campaign", [0, 1, 5, 6]), ("Website", R(7, 10) + R(19, 23)), ("Mobile", [2, 3, 4]),
                  ("Colour and type", R(11, 18)), ("Social media", R(24, 34)), ("Out of home", [35, 36])],
    "florida-blue": [("Loom, the concept", [0, 11, 7, 8]), ("Health Hub", [1, 2, 3, 4, 6, 13]),
                     ("Promise Card", [10]), ("Voice and sentiment", [9, 12, 14, 15]), ("Marketing site", [5])],
    "compass": [("Digital and data", R(2, 5)), ("Print and collateral", [0, 1] + R(6, 13)), ("Logo concepts", R(14, 17))],
    "wsj": [("Subscription offers", [0, 1, 2, 3, 6, 7, 9, 10, 15]), ("Podcasts and email", [4, 5, 8, 11, 12, 13, 14])],
    "lenka-ilic": [("Website", "site"), ("Website screens", [14, 15, 16]), ("Identity", R(0, 5)),
                   ("Furniture photography", R(6, 13))],
    "clinique": [("Product", R(0, 2)), ("Online store", [3, 4]), ("Campaign", R(5, 7))],
    "chobani": [("Website", "site"), ("Website", []), ("Design library", []), ("Modules", R(0, 8))],
    "pratt": [("Website", "site"), ("Website screens", [0, 1, 2]), ("Video", [3, 4]), ("Print", R(5, 12))],
    "bts-advocaten": [("Website", "site"), ("Identity", [0]), ("Business cards", [1, 2], "row-small")],
    "van-meekren": [("Website", "site"), ("Identity", [0, 1]), ("Website screens", R(2, 7))],
    "indoor-plant-care": [("Website", "site"), ("Identity", R(0, 4)), ("Website screens", [5])],
    "sasha-sedelnikov": [("Poster series", R(0, 5), "row",
        "A poster series for the show that takes part in the exhibition itself, out on the city streets. "
        "The citizens on the posters are the participants of the show, in the pictures that hang in it, "
        "so the campaign works as a preview of the exhibition.")],
    "sarah-crowner": [("The book", R(0, 3), "scroll")],
    "isaac-howell": [("Audiovisual", [0, 1], "pair"), ("Malign Influence", [2, 3], "pair"),
                     ("A rabid dog has no choice but to bite", [6, 7], "pair"),
                     ("By order from above", [8, 9], "pair"),
                     ("The Man Who Turned into a Wall", [4, 5], "pair"),
                     ("Quite an Afternoon", [10, 12, 11], "pair-small")],
    "literature-paper": [("The paper", R(0, 4), "row")],
}
# Pieces shown smaller than the rest of their section.
SMALL = {("isaac-howell", 11)}
# Figs left out of a project page altogether (not even in "More").
DROP = {"bts-advocaten": set(R(3, 6))}
# Optional sections whose figs come from a manifest written next to the build (new work).
for p in P:
    man = os.path.join(OUT, "_incoming", p["slug"] + ".json")
    if os.path.exists(man) and p["slug"] not in ("lenka-ilic", "pratt"):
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

# Every project with a prototype opens on it.
for p in P:
    if os.path.exists(os.path.join(OUT, "prototypes", p["slug"], "index.html")):
        secs = SECTIONS.setdefault(p["slug"], [])
        if not any(x[1] == "site" for x in secs): secs.insert(0, ("Website", "site"))

def media_tag(f, r, n, sizes):
    s = img(f["src"], 2400)
    if f.get("video"):
        v = os.path.join(OUT, "assets", f["video"])
        if not os.path.exists(v): shutil.copy2(os.path.join(SRC, "assets", f["video"]), v)
        return (f'<video src="{r}assets/{f["video"]}" poster="{r}{s}" muted playsinline loop preload="none" '
                f'aria-label="{esc(f["cap"])}"></video>')
    mx = variants(re.sub(r"-\d+\.webp$", "", f["src"]))[-1]
    return (f'<img src="{r}{s}" srcset="{srcset(f["src"], r)}" sizes="{sizes.replace("MX", str(mx))}" '
            f'alt="{esc(f["cap"])}" {"loading=lazy " if n > 1 else ""}decoding="async">')

def deck_html(title, figs, r, first):
    total = len(figs)
    if total == 1:
        f = figs[0]
        return (f'<section class="sec sec-single"><h2 class="sec-h">{esc(title)}</h2><figure class="single">'
                + media_tag(f, r, 2, "(max-width: 900px) min(100vw, MXpx), min(92vw, MXpx)")
                + f'<figcaption>{esc(f["cap"])}</figcaption></figure></section>')
    slides, thumbs = [], []
    for n, f in enumerate(figs):
        slides.append(f'<figure class="slide{" is-on" if n == 0 else ""}" data-n="{n}">'
                      + media_tag(f, r, n if first else n + 2, "(max-width: 900px) min(100vw, MXpx), min(96vw, MXpx)")
                      + f'<figcaption>{esc(f["cap"])}</figcaption></figure>')
        thumbs.append(f'<button type="button" class="thumb{" is-on" if n == 0 else ""}" data-n="{n}" aria-label="Slide {n+1}: {esc(f["cap"])}">'
                      f'<img src="{r}{img(f["src"], 600)}" alt="" loading="lazy" decoding="async"></button>')
    return f"""<section class="sec deck" aria-label="{esc(title)}" data-total="{total}">
  <h2 class="sec-h">{esc(title)}</h2>
  <div class="deck-bar">
    <span class="deck-count"><span class="deck-n">01</span> / {total:02d}</span>
    <span class="deck-cap"></span>
    <div class="deck-ctrls">
      <button type="button" class="pill-btn deck-prev" aria-label="Previous slide">←</button>
      <button type="button" class="pill-btn deck-next" aria-label="Next slide">→</button>
      <button type="button" class="pill-btn deck-mode" aria-pressed="false">View all</button>
      <button type="button" class="pill-btn deck-full" aria-label="Full screen">Full screen</button>
    </div>
  </div>
  <div class="deck-stage" tabindex="0" aria-roledescription="carousel" aria-live="polite">
    {''.join(slides)}
    <button type="button" class="hit hit-prev" tabindex="-1" aria-hidden="true"></button>
    <button type="button" class="hit hit-next" tabindex="-1" aria-hidden="true"></button>
  </div>
  <div class="deck-progress"><span></span></div>
  <div class="deck-thumbs">{''.join(thumbs)}</div>
</section>"""

def flow_html(title, figs, idx, slug, r, kind, note):
    cls = {"row": "flow-row", "row-small": "flow-row flow-row-small", "scroll": "flow-scroll", "pair": "flow-pair", "pair-small": "flow-pair"}[kind]
    sizes = {"row": "(max-width: 900px) 100vw, 34vw", "row-small": "(max-width: 900px) 82vw, 28vw", "scroll": "(max-width: 900px) 100vw, min(1200px, 90vw)",
             "pair": "(max-width: 900px) 100vw, 48vw", "pair-small": "(max-width: 900px) 100vw, 48vw"}[kind]
    items = "".join(f'<figure class="piece{" is-small" if (slug, k) in SMALL else ""}">' + media_tag(f, r, 2, sizes)
                    + f'<figcaption>{esc(f["cap"])}</figcaption></figure>' for k, f in zip(idx, figs))
    return (f'<section class="sec flow {cls}"><h2 class="sec-h">{esc(title)}</h2>'
            + (f'<p class="sec-note">{esc(note)}</p>' if note else "") + f'<div class="flow-items">{items}</div></section>')

def site_html(slug, name, r):
    pdir = os.path.join(OUT, "prototypes", slug)
    if not os.path.exists(os.path.join(pdir, "index.html")): return ""
    extra = ""
    if os.path.exists(os.path.join(pdir, "library.html")):
        extra = '<button type="button" class="pill-btn" data-page="library.html" aria-pressed="false">Design library</button>'
    src = f"{r}prototypes/{slug}/index.html"
    return f"""<section class="sec site" aria-label="{esc(name)} website prototype">
  <h2 class="sec-h">Website, live prototype</h2>
  <div class="site-bar">
    <div class="site-views">{extra}</div>
    <a class="pill-btn" href="{src}" target="_blank" rel="noopener">Open in new tab ↗</a>
  </div>
  <div class="site-stage">
    <div class="site-browser">
      <div class="site-chrome" aria-hidden="true"><span class="site-dots"><i></i><i></i><i></i></span><span class="site-url">{esc(name)}</span></div>
      <div class="site-view"><div class="site-frame" data-w="1440"><iframe src="{src}" data-home="{src}" title="{esc(name)} website prototype, desktop" loading="lazy"></iframe></div></div>
    </div>
    <div class="site-phone">
      <div class="site-view"><div class="site-frame" data-w="390"><iframe src="{src}" data-home="{src}" title="{esc(name)} website prototype, mobile" loading="lazy"></iframe></div></div>
    </div>
  </div>
</section>"""

# ---------- typefaces: specimen, tester, waterfall, glyphs ----------
# Dada is drawn over Helvetica Neue LT Com outlines owned by Linotype, so it is shown but not offered
# for download. Spiritual Labour is Polina's own drawing and downloads as OTF + WOFF2.
import zipfile
TYPEFACES = {
    "dada": {"family": "Dada", "file": "Dada-Regular", "download": False,
             "hero": "DADA", "lines": ["QUARTZ", "ARP AND TAEUBER ARP", "A CRY AGAINST REASON", "CAPITALS AND FIGURES 0123456789"],
             "glyphs": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&!?@#$%*+=()[]{}/:;,.",
             "note": "Built on Helvetica Neue LT Com, whose outlines belong to Linotype, so it is shown here and not released."},
    "spiritual-labour": {"family": "Spiritual Labour", "file": "SpiritualLabour-Regular", "download": True,
             "hero": "SPIRITUAL LABOUR", "lines": ["SPIRITUAL LABOUR", "BOWLS SWELL AND CLOSE", "TERMINALS TURN BACK", "CAPITALS AND FIGURES 0123456789"],
             "glyphs": None, "note": ""},
}
WATERFALL = [200, 140, 96, 64, 40, 24]

def type_assets(slug, t):
    fdir = os.path.join(OUT, "fonts")
    w2 = os.path.join(fdir, t["file"] + ".woff2")
    if not os.path.exists(w2): shutil.copy2(os.path.join(SRC, "fonts", t["file"] + ".woff2"), w2)
    src = next(os.path.join(SRC, "fonts", t["file"] + e) for e in (".otf", ".ttf") if os.path.exists(os.path.join(SRC, "fonts", t["file"] + e)))
    tt = TTFont(src); cmap = tt.getBestCmap()
    glyphs = t["glyphs"] or "".join(chr(c) for c in sorted(cmap) if 32 < c < 0x2100 and not chr(c).islower())
    z = None
    if t["download"]:
        os.makedirs(os.path.join(fdir, "download"), exist_ok=True)
        z = f"fonts/download/{t['file']}.zip"
        with zipfile.ZipFile(os.path.join(OUT, z), "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(src, os.path.basename(src)); zf.write(w2, os.path.basename(w2))
            zf.writestr("README.txt", f"{t['family']}, a display typeface by {D.NAME}.\nCapitals and figures, one weight.\n"
                        f"Free for personal and commercial use. Credit is appreciated.\n")
    return len(cmap), glyphs, z

def type_html(p, r):
    t = TYPEFACES[p["slug"]]
    n, glyphs, z = type_assets(p["slug"], t)
    fam = f"'{t['family']}'"
    dl = (f'<a class="pill-btn type-dl" href="{r}{z}" download>Download {esc(t["family"])}, OTF and WOFF2</a>' if z
          else f'<p class="type-note">{esc(t["note"])}</p>')
    rows = "".join(f'<div class="wf-row"><span class="wf-size">{s}px</span>'
                   f'<p class="wf-line" style="font-size:{s}px" contenteditable spellcheck="false">{esc(t["lines"][k % len(t["lines"])])}</p></div>'
                   for k, s in enumerate(WATERFALL))
    cells = "".join(f'<button type="button" class="glyph">{esc(g)}</button>' for g in glyphs)
    return f"""<style>@font-face {{ font-family: {fam}; src: url("{r}fonts/{t['file']}.woff2") format("woff2"); font-display: block; }}</style>
<section class="sec type" style="--face: {fam}">
  <h2 class="sec-h">The typeface</h2>
  <div class="type-hero" contenteditable spellcheck="false">{esc(t['hero'])}</div>
  <div class="type-meta">
    <dl class="type-facts">
      <div><dt>Family</dt><dd>{esc(t['family'])}</dd></div>
      <div><dt>Styles</dt><dd>Regular</dd></div>
      <div><dt>Glyphs</dt><dd>{n}</dd></div>
      <div><dt>Formats</dt><dd>OTF, WOFF2</dd></div>
      <div><dt>Year</dt><dd>{esc(p['year'])}</dd></div>
      <div><dt>Design</dt><dd>{esc(D.NAME)}</dd></div>
    </dl>
    <div class="type-act">{dl}</div>
  </div>
  <div class="tester">
    <div class="tester-bar">
      <label>Size <input type="range" min="16" max="320" value="120" class="tester-size"> <output>120px</output></label>
      <label>Leading <input type="range" min="80" max="140" value="95" class="tester-lh"> <output>0.95</output></label>
      <span class="muted">Type to try it</span>
    </div>
    <p class="tester-text" contenteditable spellcheck="false">{esc(t['lines'][0])}</p>
  </div>
  <div class="waterfall">{rows}</div>
  <div class="glyphs-wrap">
    <div class="glyph-big" aria-live="polite">{esc(glyphs[0])}</div>
    <div class="glyphs">{cells}</div>
  </div>
</section>"""

for i, p in enumerate(P):
    r = "../"
    nxt = P[(i + 1) % len(P)]
    meta_parts = [x.strip() for x in p["meta"].split(",")]
    role = ", ".join(meta_parts[1:-1]) if len(meta_parts) > 2 else ""
    figs = p["figs"]
    # Typefaces show only their specimen (tester, waterfall, glyphs), no slide carousel.
    secs = [] if p["slug"] in TYPEFACES else SECTIONS.get(p["slug"], [("Presentation", list(range(len(figs))))])
    used = {k for s in secs if s[1] != "site" for k in s[1]}
    rest = [] if p["slug"] in TYPEFACES else [k for k in range(len(figs)) if k not in used and k not in DROP.get(p["slug"], ())]
    if rest: secs = secs + [("More", rest)]
    out, first = [], True
    for s in secs:
        title, idx = s[0], s[1]
        kind = s[2] if len(s) > 2 else "deck"
        note = s[3] if len(s) > 3 else ""
        if idx == "site":
            out.append(site_html(p["slug"], p["name"], r)); continue
        fs = [figs[k] for k in idx if k < len(figs)]
        if not fs: continue
        out.append(deck_html(title, fs, r, first) if kind == "deck" else flow_html(title, fs, idx, p["slug"], r, kind, note))
        first = False
    desc = "".join(f"<p>{esc(x)}</p>" for x in p["desc"])
    prv = P[(i - 1) % len(P)]
    out = [o for o in out if o]
    overview = f'<section class="sec overview"><h2 class="sec-h">Overview</h2><div class="overview-body">{desc}</div></section>' if desc else ""
    # Overview sits after the first piece of work, the way the case study opens on the work itself.
    body = out[:1] + [overview] + out[1:]
    services = "".join(f"<li>{esc(TAGNAME.get(t, t))}</li>" for t in p["tags"])
    write(f"projects/{p['slug']}.html", head(f"{p['name']}, {D.NAME}", r, p["meta"]) + header(r, "work") + f"""<main id="main" class="page project">
<section class="case-hero">
  <h1 class="display case-h">{esc(p['name'])},<br><span>{esc(meta_parts[-1])}</span></h1>
</section>
<dl class="case-meta">
  <div><dt>Client</dt><dd>{esc(meta_parts[0])}</dd></div>
  <div><dt>Year</dt><dd>{esc(p['year'])}</dd></div>
  {f'<div><dt>Role</dt><dd>{esc(role)}</dd></div>' if role else '<div><dt>Scope</dt><dd>' + esc(meta_parts[-1]) + '</dd></div>'}
  <div class="case-services"><dt>Services</dt><dd><ul>{services}</ul></dd></div>
</dl>

{type_html(p, r) if p["slug"] in TYPEFACES else ""}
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
    '<text x="32" y="43" font-family="Helvetica,Arial" font-weight="700" font-size="28" fill="#f7f7f7" text-anchor="middle" letter-spacing="-2">PV.</text></svg>')
print("built", len(P), "projects")
