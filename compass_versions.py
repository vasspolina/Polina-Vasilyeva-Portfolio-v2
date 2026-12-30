"""Earlier redesigns of the Compass print pieces, set under the current ones so Polina can compare and choose. Temporary.

The files come out of the git history, one of each layout; settings that differ only in the old stand-in typeface are left out, and so
are the originals. The current piece counts as version 1 and the newest of the others is version 2. Delete assets/compass/versions and
every version leaves the page at the next build; the page itself needs no change.
"""
import html as _h, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, "assets/compass/versions")
# the rows under each current piece: (file, caption, version)
PRINT = {
    "sale-new-black": [(("sale-new-black-2", "The For Sale card", 2), ("sale-new-white-2", "The For Sale card", 2))],
    "card-name": [(("card-name-2", "Business card", 2), ("card-news-2", "Announcement card", 2)), (("card-name-3", "Business card", 3), None)],
    "ad-original": [(("ad-2", "Print ad", 2), ("billboard-2", "Billboard", 2)), (("ad-3", "Print ad", 3), None)],
    "brochure": [(("brochure-2", "Brochure", 2), None)] + [((f"brochure-{i}", "Brochure", i), (f"brochure-back-{i - 1}", "Brochure, the back", i - 1)) for i in (3, 4, 5)],
    "brochure-inside": [((f"brochure-inside-{i}", "Brochure, inside", i),) for i in (2, 3, 4, 5)],
    "neighborhood": [((f"neighborhood-2", "245 10th Avenue", 2),)],
    "ads-josh": [(("ads-josh-2", "Josh Goldstein", 2), ("ads-anja-2", "Anja Breden", 2))],
    "ads-commonwealth": [(("ads-commonwealth-2", "25 Commonwealth Avenue", 2), ("ads-barn-2", "10700 Red Barn Lane", 2))],
    "ads-east-end": [(None, ("ads-dc-2", "DC’s Finest Homes", 2))],
    "ads-reservoir": [(("ads-reservoir-2", "57 Reservoir Street", 2), ("ads-glen-oak-2", "7 Glen Oak Court", 2))]}
GUIDE = {
    "mailer": [("mailer-reverse-2", "Brooklyn Market Report, the back of the mailer", 2, 1), ("report-cover-2", "Brooklyn Market Report, the magazine: cover", 2, 0), ("report-letter-2", "The magazine: letter", 2, 0),
               ("report-listings-2", "The magazine: current listings", 2, 0), ("report-sold-2", "The magazine: recently sold", 2, 0), ("report-market-2", "The magazine: market report", 2, 1),
               ("report-listings-3", "The magazine: current listings", 3, 0), ("report-sold-3", "The magazine: recently sold", 3, 0), ("report-listings-4", "The magazine: current listings", 4, 0), ("report-sold-4", "The magazine: recently sold", 4, 0)],
    "erez": [("erez-2", "Agent introduction", 2, 0), ("erez-back-2", "Agent introduction, the back", 2, 0), ("erez-3", "Agent introduction", 3, 0), ("erez-back-3", "Agent introduction, the back", 3, 0)],
    "stats-list": [("stats-list-2", "Local Expertise with National Reach", 2, 1), ("stats-list-3", "Local Expertise with National Reach", 3, 1)]}

def _img(r, ver, f, t, v):
    w, h = re.search(r'width="(\d+)" height="(\d+)"', open(os.path.join(DIR, f + ".svg")).read(300)).groups()
    return f'<img src="{r}assets/compass/versions/{f}.svg?v={ver}" width="{w}" height="{h}" alt="Compass, {_h.escape(t)}, version {v}" loading="lazy" decoding="async">'
def rows(r, ver, key):
    """Under a row of the print section."""
    if not os.path.isdir(DIR): return ""
    cell = lambda c: '<figure class="stack-item" aria-hidden="true"></figure>' if not c else f'<figure class="stack-item"><div class="stack-frame">{_img(r, ver, *c)}</div><figcaption><span>Compass – {_h.escape(c[1])}</span><span>Version {c[2]}</span></figcaption></figure>'
    return "".join(f'<div class="stack-row {"stack-pair cp-pair" if len(c) > 1 else "stack-full cp-spread"}{" is-tall" if key == "sale-new-black" else ""}{" cp-book" if key == "neighborhood" else ""}">{"".join(map(cell, c))}</div>' for c in PRINT.get(key, []))
def figures(r, ver, key):
    """In the guide's grid of two columns."""
    if not os.path.isdir(DIR): return ""
    return "".join(f'<figure{" class=cg-full" if full else ""}><div class="cg-fold">{_img(r, ver, f, t, v)}</div><figcaption>{_h.escape(t)}, version {v}</figcaption></figure>' for f, t, v, full in GUIDE[key])
