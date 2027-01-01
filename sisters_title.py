"""The SISTERS campaign: its title and story frames set live,
then every outcome as large tiles (pieces from _mockup/aw/sisters_campaign.py).

The title and stories: outlines from the campaign decks, photographs cutting through the type.

Outlines and crops come from _mockup/aw/sisters_art.py. Motion: js/aw-sisters.js. Complete and still without JS.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "sisters_outlines.json")))
D = "assets/alexander-wang/sis-"
PICS = ["warrior", "mentor", "princess", "bikes", "table", "squad"]
paths = lambda k: "".join(f'<path d="{p}" style="--i:{i}"/>' for i, p in enumerate(A[k]))

def title(r, ver):
    # where a tall portrait sits behind the wide card: its eyes on the lettering
    pic = lambda n, cls: (f'<image class="{cls} p-{n}" data-href="{r}{D}{n}.webp?v={ver}" ' +
                          ('x="0" y="-60" width="2000" height="1165"' if n in PICS[3:] else {"warrior": 'x="0" y="-1180" width="2000" height="3555"', "mentor": 'x="0" y="-770" width="2000" height="3557"', "princess": 'x="0" y="-480" width="2000" height="3557"'}[n])
                          + ' preserveAspectRatio="xMidYMid slice"/>')
    return f"""<div class="stack-row stack-full"><figure class="stack-item"><link rel="stylesheet" href="{r}css/aw-sisters.css?v={ver}">
<button type="button" class="si-title" aria-label="SISTERS, 06. 07. 2021. Pause or play"><svg viewBox="0 0 2000 1045" aria-hidden="true"><defs><clipPath id="si-type">{paths("title")}</clipPath><clipPath id="si-box"><rect x="530" y="228" width="940" height="512"/></clipPath></defs>
<g class="si-full">{"".join(pic(n, "") for n in PICS)}</g><g class="si-in" clip-path="url(#si-type)">{"".join(pic(n, "") for n in PICS)}</g>
<g class="si-type" clip-path="url(#si-box)">{paths("title")}</g><text class="si-date" x="1000" y="811" text-anchor="middle" font-size="26.2" textLength="205">06. 07. 2021</text></svg></button><figcaption>SISTERS, campaign identity</figcaption></figure></div>"""

def stories(r, ver):
    face = lambda n: (f'<div class="si-fr is-{n}"><img src="{r}{D}{n}.webp?v={ver}" alt="{n.upper()}" loading="lazy" decoding="async">'
                      f'<svg viewBox="0 0 339 602.7" aria-hidden="true"><g class="si-type">{paths(n)}</g></svg></div>')
    return f"""<div class="stack-row stack-full"><figure class="stack-item"><div class="si-row">{face("warrior")}{face("mentor")}{face("princess")}
<div class="si-fr is-upright"><svg viewBox="0 0 339 602.7" role="img" aria-label="SISTERS, 06.07.2021"><g class="si-type">{paths("upright")}</g><text x="169.5" y="533.7" text-anchor="middle" font-size="9" textLength="76">06 . 07 . 2021</text></svg></div>
<div class="si-fr is-credit"><svg viewBox="0 0 339 602.7" role="img" aria-label="written and directed by PAVEL BRENNER"><text x="169.5" y="304.7" text-anchor="middle" font-size="9" textLength="243">written and directed by PAVEL BRENNER</text></svg></div></div>
<figcaption>Story frames for film, written and directed by Pavel Brenner</figcaption></figure></div><script src="{r}js/aw-sisters.js?v={ver}" defer></script>"""

# ---------- the outcomes, as large tiles ----------
from PIL import Image
C = "assets/alexander-wang/sisters/"
def pic(r, ver, n, alt):
    a, b = Image.open(os.path.join(HERE, C + n + ".webp")).size
    return f'<img src="{r}{C}{n}.webp?v={ver}" width="{a}" height="{b}" alt="{alt}" loading="lazy" decoding="async">'
def row(kind, inner, cap=""):
    return f'<figure class="si-set"><div class="si-g is-{kind}">{inner}</div>' + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>"

def drawing():
    """The lettering as a drawing: outline, points, and the lines it stands on."""
    pts, boxes = [], []
    for p in A["title"]:
        q = []
        for c, a in re.findall(r"([MLC])([^MLCZ]*)", p):
            v = [float(x) for x in a.split()]; q.append((v[-2], v[-1]))
        pts += q; boxes.append((min(x for x, _ in q), max(x for x, _ in q), min(y for _, y in q), max(y for _, y in q)))
    top, foot = min(b[2] for b in boxes), max(b[3] for b in boxes); left, right = boxes[0][0], boxes[-1][1]
    L = "".join(f"M{x:.1f} {top - 70:.1f}V{foot + 70:.1f}" for b in boxes for x in b[:2]) + "".join(f"M{left - 160:.1f} {y:.1f}H{right + 160:.1f}" for y in (top, (top + foot) / 2, foot))
    dots = "".join(f"M{x - 2.2:.1f} {y - 2.2:.1f}h4.4v4.4h-4.4z" for x, y in sorted(set(pts)))
    return (f'<svg class="si-draw" viewBox="{left - 160:.0f} {top - 110:.0f} {right - left + 320:.0f} {foot - top + 220:.0f}" role="img" aria-label="SISTERS, the lettering as a drawing">'
            f'<path class="g" d="{L}"/><path class="o" d="{"".join(A["title"])}"/><path class="d" d="{dots}"/></svg>')

def mark(x, y, w):
    """The wordmark as vector, its ink starting at x, y and w wide."""
    d = re.search(r' d="([^"]+)"', open(os.path.join(HERE, "assets/alexander-wang/guide/wordmark-black.svg")).read()).group(1); k = w / 1000
    return f'<path transform="translate({x} {y}) scale({k:.4f}) translate(-5.81 74)" d="{d}"/>'
def box(r, ver, n, alt):
    """A mall light box: the clean photograph, the wordmark set over it live so it stays sharp at any size."""
    return f'<div class="si-lb">{pic(r, ver, f"ifc-{n}-clean", alt)}<svg viewBox="0 0 2400 1101" aria-hidden="true">{mark(45, 45, 2310)}</svg></div>'

def shelter(r, ver, n, alt, eye):
    """A bus shelter whose screen plays (js/aw-shelter.js): the corners of its glass, and a patch that puts the clock's colon out.
    Measured by _mockup/aw/sisters_shelter.py; eye is the row of the eyes in the flattened screen."""
    d = json.load(open(os.path.join(HERE, "sisters_shelter.json")))[n]; (w, h), (x, y, cw, ch) = d["size"], d["colon"]
    return (f'<div class="si-shelter" data-n="{n}" data-eye="{eye}" data-size="{json.dumps(d["size"])}" data-quad="{json.dumps(d["quad"])}">{pic(r, ver, n, alt)}'
            f'<i class="si-colon" style="left:{x / w * 100:.3f}%;top:{y / h * 100:.3f}%;width:{cw / w * 100:.3f}%;height:{ch / h * 100:.3f}%;background-image:url({r}{C}{n}-colon.png?v={ver})"></i></div>')

def letters(r, ver):
    """PRINCESS and SISTERS as outlines for the posts, stories and posters that move (js/aw-posts.js)."""
    return f'<script type="application/json" class="si-letters">{json.dumps({"princess": A["post"], "sisters": A["title"], "bands": A["bands"]})}</script><script src="{r}js/aw-posts.js?v={ver}" defer></script>'

def campaign(r, ver):
    p = lambda n, alt: pic(r, ver, n, alt)
    faces = "Warrior, Princess and Mentor in three strips over the word SISTERS"
    big = "".join(p(f"poster-{n}", f"Poster: {faces}") for n in ("00", "20", "21", "33"))
    wall = "".join(p(f"poster-{n}", "") for n in ("01", "02", "03", "10", "11", "12", "22", "13", "23", "30", "31", "32"))
    film = (f'<a class="si-film" href="https://vimeo.com/560908404" data-film="560908404" aria-label="Play SISTERS, the film">{p("still-1", "")}'
            '<svg viewBox="0 0 60 60" aria-hidden="true"><path d="M12 5L54 30L12 55Z"/></svg></a>')
    return (title(r, ver)
        + row("film", film + "".join(p(f"credit-{n}", a) for n, a in enumerate(("Credit: written and directed by Pavel Brenner", "Credits: Ashley Wang, Piya Chitsmaran, Yoa Mizuno", "Credits: executive producers, director of photography, production designer, composer", "Credits: the princess, mentor and warrior squads", "Credits: producers, casting, styling, camera"), 1)), "SISTERS, film, directed by Pavel Brenner")
        + row("two", p("card-warrior", "Title card: WARRIOR") + p("still-5", "Four riders standing on moving motorcycles, arms out")
              + p("still-2", "Princess and her friends in a classroom") + p("card-princess", "Title card: PRINCESS")
              + p("card-mentor", "Title card: MENTOR") + p("still-mop", "Mentor swinging a mop like a staff"), "Title cards and film stills")
        + stories(r, ver)
        + row("four", big, "Posters")
        + row("one", drawing())
        + row("one", f'<div class="si-wall" role="img" aria-label="Twelve more poster layouts">{wall}</div>', "Poster layouts")
        + row("two", shelter(r, ver, "shelter-1", "Bus shelter with the Warrior poster", 315) + shelter(r, ver, "shelter-2", "Bus shelter with the Princess poster", 160), "Bus shelter posters")
        + f'<script src="{r}js/aw-shelter.js?v={ver}" defer></script><script src="{r}js/aw-cards.js?v={ver}" defer></script>'   # aw-cards.js: the story cards further down the page
        + row("four", p("post-40", "Post introducing Ashley Wang as Princess") + p("post-51", "Princess post, the name on top") + p("post-72", "Princess post, the name over the photograph") + p("post-53", "Princess post with a large date"), "Announcement posts")
        + row("four", p("story-90", "Story: ashley wang as PRINCESS") + p("story-91", "Story: She rules the school and leads by example") + p("story-92", "Story: SISTERS, 06. 07. 2021") + p("story-93", "Story: written and directed by Pavel Brenner"), "Story sequence")
        + letters(r, ver)
        + row("one", box(r, ver, "bikes", "Light box: four riders in a garage under the alexanderwang wordmark"))
        + row("two", box(r, ver, "table", "Light box: Mentor at the head of a boardroom table") + box(r, ver, "squad", "Light box: Princess and her friends in a paneled hall"))
        + row("one", f'<svg class="si-lb is-red" viewBox="0 0 2400 689" role="img" aria-label="Light box: the wordmark in red on black">{mark(133, 246, 2134)}</svg>', "Screens and light boxes, IFC mall, Shanghai")
        + row("fit", f'<img src="{r}assets/alexander-wang/sisters-teaser-1170.webp?v={ver}" width="1170" height="2532" alt="Teaser on a phone" loading="lazy" decoding="async">' + p("email", "Launch email: sisters, now playing")
              + f'<div class="si-col">{p("still-couch", "The three sisters on a leather sofa")}{p("still-4", "Princess and Mentor on a staircase")}</div>', "Teaser, launch email, film stills"))

def heiress(r, ver):
    return row("four", "".join(pic(r, ver, f"heiress-{n}", a) for n, a in ((1, "Crystal mesh pushing up through a floor drain"), (2, "The mesh crossing the locker room floor"), (3, "The Heiress bag formed on a bench"), (4, "Two Heiress bags pulling apart"))),
               "Heiress bag, 3D animation stills")
