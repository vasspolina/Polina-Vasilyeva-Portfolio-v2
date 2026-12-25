"""The SISTERS title and story frames, set live: outlines from the campaign decks, photographs cutting through the type.

Outlines and crops come from _mockup/aw/sisters_art.py. Motion: js/aw-sisters.js. Complete and still without JS.
"""
import json, os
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
<figcaption>Story frames for the film, written and directed by Pavel Brenner</figcaption></figure></div><script src="{r}js/aw-sisters.js?v={ver}" defer></script>"""
