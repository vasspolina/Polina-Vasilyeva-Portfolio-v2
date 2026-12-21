"""Builds the site from content.json and the source portfolio's assets.

    python3 build.py --src path/to/Polina-Vasilyeva-Portfolio

content.json holds every project (title, tags, year, description, slides).
Images are copied from <src>/assets at three widths: thumb, slide, cover.
"""
import json, os, re, shutil, sys, html, argparse, importlib.util, time
VER = str(int(time.time()))

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
args = ap.parse_args()
SRC = args.src
OUT = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location("data", os.path.join(SRC, "data.py"))
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
P = json.load(open(os.path.join(OUT, "content.json")))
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
    if not p["figs"]:
        d = os.path.join(SRC, "assets", p["slug"])
        stems = sorted({re.sub(r"-\d+\.webp$", "", f) for f in os.listdir(d) if f.endswith(".webp")})
        stems.sort(key=lambda s: (s != os.path.basename(p["cover"]).rsplit("-", 1)[0], s))
        p["figs"] = [{"src": f"{p['slug']}/{s}-600.webp", "w": 0, "h": 0,
                      "cap": p["name"] + ", " + s.replace("-", " ")} for s in stems]

# Card and hero imagery: a piece of the work rather than the wordmark slide.
PICK = {"verizon": 1, "haworth": 6, "alexander-wang": 64, "compass": 9, "wsj": 0, "lenka-ilic": 0,
        "clinique": 5, "chobani": 0, "furniture": 0, "florida-blue": 4, "pratt": 5, "literature-paper": 0,
        "sarah-crowner": 4, "isaac-howell": 11, "sasha-sedelnikov": 0, "indoor-plant-care": 2, "van-meekren": 2}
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
  <div class="footer-mark" aria-hidden="true">PV.</div>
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
    <div class="card-media"><img src="{root}{c}" srcset="{srcset(p['cover'], root)}" sizes="{SIZES[size]}" alt="{esc(p['name'])}" loading="lazy" decoding="async"></div>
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
LAYOUT = ["lg", "sm", "center", "sm", "lg", "half", "half", "center", "lg", "sm", "half", "half"]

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

# ---------- projects: click-through presentations ----------
for i, p in enumerate(P):
    r = "../"
    nxt = P[(i + 1) % len(P)]
    meta_parts = [x.strip() for x in p["meta"].split(",")]
    role = ", ".join(meta_parts[1:-1]) if len(meta_parts) > 2 else ""
    figs = p["figs"]
    slides = []
    thumbs = []
    for n, f in enumerate(figs):
        s = img(f["src"], 2400)
        t = img(f["src"], 600)
        if f.get("video"):
            v = os.path.join(OUT, "assets", f["video"])
            if not os.path.exists(v): shutil.copy2(os.path.join(SRC, "assets", f["video"]), v)
            media = (f'<video src="{r}assets/{f["video"]}" poster="{r}{s}" muted playsinline loop preload="none" '
                     f'aria-label="{esc(f["cap"])}"></video>')
        else:
            # Never show a slide wider than its largest file, or the browser stretches it soft.
            mx = variants(re.sub(r"-\d+\.webp$", "", f["src"]))[-1]
            media = f'<img src="{r}{s}" srcset="{srcset(f["src"], r)}" sizes="(max-width: 900px) min(100vw, {mx}px), min(92vw, {mx}px)"'
            media += f' alt="{esc(f["cap"])}" {"loading=lazy " if n > 1 else ""}decoding="async">'
        slides.append(f'<figure class="slide{" is-on" if n == 0 else ""}" data-n="{n}">' + media +
                      f'<figcaption>{esc(f["cap"])}</figcaption></figure>')
        thumbs.append(f'<button type="button" class="thumb{" is-on" if n == 0 else ""}" data-n="{n}" aria-label="Slide {n+1}: {esc(f["cap"])}">'
                      f'<img src="{r}{t}" alt="" loading="lazy" decoding="async"></button>')
    desc = "".join(f"<p>{esc(x)}</p>" for x in p["desc"])
    total = len(figs)
    write(f"projects/{p['slug']}.html", head(f"{p['name']}, {D.NAME}", r, p["meta"]) + header(r, "work") + f"""<main id="main" class="page project">
<a class="back" href="{r}work.html">← All Work</a>
<h1 class="display page-h">{esc(p['name'])}</h1>
<div class="project-intro">
  <dl class="facts">
    <div><dt>Client</dt><dd>{esc(meta_parts[0])}</dd></div>
    {f'<div><dt>Role</dt><dd>{esc(role)}</dd></div>' if role else ''}
    <div><dt>Year</dt><dd>{esc(p['year'])}</dd></div>
    <div><dt>Scope</dt><dd>{esc(meta_parts[-1])}</dd></div>
    <div><dt>Disciplines</dt><dd><ul class="chips">{chips(p['tags'])}</ul></dd></div>
  </dl>
  <div class="project-desc">{desc}</div>
</div>

<section class="deck" aria-label="Presentation" data-total="{total}">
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
</section>

<a class="next-project" href="{r}projects/{nxt['slug']}.html">
  <span class="next-label">Next Project</span>
  <span class="display">{esc(nxt['name'])}</span>
  <div class="card-media"><img src="{r}{img(nxt['cover'], 1600)}" srcset="{srcset(nxt['cover'], r)}" sizes="100vw" alt="" loading="lazy"></div>
</a>
</main>
""" + footer(r))

# fonts + favicon
os.makedirs(os.path.join(OUT, "fonts"), exist_ok=True)
from fontTools.ttLib import TTFont
for w in ("Regular", "Medium"):
    dst = os.path.join(OUT, "fonts", f"PPTelegraf-{w}.woff2")
    if not os.path.exists(dst):
        f = TTFont(os.path.join(SRC, "fonts", f"PPTelegraf-{w}.otf")); f.flavor = "woff2"; f.save(dst)
open(os.path.join(OUT, "favicon.svg"), "w").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#000"/>'
    '<text x="32" y="43" font-family="Helvetica,Arial" font-weight="700" font-size="28" fill="#f7f7f7" text-anchor="middle" letter-spacing="-2">PV.</text></svg>')
print("built", len(P), "projects")
