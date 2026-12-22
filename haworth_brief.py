"""Haworth brand guidelines, in brief: a short native section under the embedded guidelines site.

Written straight into the project page (no device frame): logo colour, palette with a live
composition, a type tester, illustration styles and the icon set. Copy and values come from the
2019 brand book, as already used in prototypes/haworth/guidelines.html.

    import haworth_brief; haworth_brief.html("../", VER)
"""
import html as _h
esc = _h.escape

C = {  # name, group, hex, PMS
    "gray": ("Gray Tint", "Neutral", "#F5F4F9", "Tint 70% Cool Gray 1"),
    "cream": ("Cream Tint", "Neutral", "#F5F0DF", "Tint 40% PMS 7500"),
    "petrol": ("Petrol Black", "Dark", "#363D4D", "PMS 303"),
    "dred": ("Dark Red", "Dark", "#8C1D29", "PMS 201"),
    "terra": ("Dark Terracotta", "Dark", "#BC543B", "PMS 173"),
    "dgreen": ("Dark Green", "Dark", "#00534C", "PMS 329"),
    "dblue": ("Dark Blue", "Dark", "#004677", "PMS 2187"),
    "red": ("Bright Red", "Bright", "#F6424B", "PMS 2035"),
    "bblue": ("Bright Blue", "Bright", "#00A3E1", "PMS 2191"),
    "borange": ("Bright Orange", "Bright", "#FF7F41", "PMS 164"),
    "bcream": ("Bright Cream", "Bright", "#E7DCAF", "PMS 7500"),
    "bgreen": ("Bright Green", "Bright", "#1FE78F", "PMS 2412"),
}
# Start on a recommended pair: Dark Blue with Bright Blue on Cream Tint.
PICK = {"Neutral": "cream", "Dark": "dblue", "Bright": "bblue"}

LOGO = [  # mode, background, logo, usage line, where it is used
    ("Corporate", "#FFFFFF", "red", "Bright Red on white", "Business cards, stationery, ID and name badges"),
    ("Corporate", "red", "gray", "Gray Tint on Bright Red", "The business card background"),
    ("Standard", "cream", "petrol", "Petrol Black on Cream Tint", "Marketing collateral, presentations, white papers, website"),
    ("Standard", "petrol", "cream", "Knock-out Cream Tint on Petrol Black", "With photography and illustration"),
    ("Expressive", "dblue", "bblue", "Bright Blue on Dark Blue", "Fairs, special events, social media"),
    ("Expressive", "dgreen", "bgreen", "Bright Green on Dark Green", "Fairs, special events, social media"),
    ("Expressive", "dred", "borange", "Bright Orange on Dark Red", "Fairs, special events, social media"),
    ("Expressive", "terra", "bcream", "Bright Cream on Dark Terracotta", "Fairs, special events, social media"),
]
LOGO_P = {
    "Corporate": "Signature pieces and heritage, used where the main content is information about Haworth.",
    "Standard": "The large majority of uses, when the subject is products or activities, or the logo sits with photography or illustration.",
    "Expressive": "For items that need more flexibility and expression. Any color in the Haworth palette can be selectively applied to the logo.",
}

FAMS = [  # key, name, role
    ("xc", "Founders Grotesk Bold XCnd", "Headlines, titles and top level short messages"),
    ("fg", "Founders Grotesk", "Titles, technical copy, captions and information"),
    ("pl", "Plantin MT Pro", "Body copy, pull quotes and messaging"),
]

ILLUS = [  # file, aspect, style, credit
    ("p60-1", 1.43, "Sketch", "Textured sketch"), ("lineart", 1.31, "Sketch", "Line art sketch"),
    ("p61-6", .8, "Narrative", "Collage"), ("p61-4", 1.41, "Narrative", "Collage"),
    ("p61-7", 1.41, "Narrative", "Line art, Timo Kuilder"), ("p61-2", .72, "Narrative", "Line art, Lennard Kok"),
    ("p62-2", .76, "Abstract", "Noémie Cédille"), ("p62-1", .75, "Abstract", "John Zabawa"),
    ("p62-3", .76, "Abstract", "Ana Montiel"), ("infographic", 1.32, "Infographics", "Haworth Creative Studio"),
]
STYLES = {
    "Sketch": "Visualizes design services for customers’ projects and spaces, precise and true to reality.",
    "Narrative": "Visual storytelling with a human touch: collage and gestural lines in a reduced palette.",
    "Abstract": "Color, shape and texture setting a mood or standing in for a concept, preferably as a background.",
    "Infographics": "Bold messaging and graphics in a mix of muted and accent colors, used at a large scale.",
}

# Icons in rows that read together: people, profiles, states of work, places. Wide ones span two
# cells; the set fills 30 cells, so rows close evenly at 6 across on desktop and 3 on a phone.
ICONS = [("man", "Man"), ("woman", "Woman"), ("sitting", "Sitting"), ("in-motion", "In motion"), ("group", "Group of people", 1),
         ("profile", "Profile"), ("profile-man", "Profile, man"), ("profile-woman", "Profile, woman"), ("profile-focus", "Profile, focus"),
         ("collaboration", "Collaboration", 1),
         ("profile-creative", "Profile, creative thinking"), ("profile-divergent", "Profile, divergent"), ("profile-convergent", "Profile, convergent"),
         ("ideas", "Innovation and ideas"), ("focus", "Focus"), ("restore", "Restore"),
         ("well-being", "Well-being"), ("engaged", "Engaged employee"), ("disengaged", "Disengaged employee"),
         ("fern-front", "Fern chair, front"), ("fern-side", "Fern chair, 90° side"), ("global", "Global"),
         ("furniture", "Furniture application", 1), ("network", "Technology and network"), ("building", "Building"), ("trees", "Trees"), ("city", "Buildings and trees")]
TINTS = ["petrol", "red", "dblue", "bblue", "dgreen", "terra", "borange"]

WM = ('<svg class="hb-wm" viewBox="0 0 409.6 49.51" aria-hidden="true"><use href="#hb-wm"/></svg>')
WM_SYMBOL = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="hb-wm" viewBox="0 0 409.60 49.51"><path d="M409.60 48.09L409.60 1.41L401.84 1.41L401.84 19.28L372.95 19.28L372.95 1.41L365.18 1.41L365.18 48.09L372.95 48.09L372.95 26.150L401.84 26.15L401.84 48.09L409.60 48.09M334.83 8.37L354.20 8.37L354.20 1.41L307.68 1.41L307.68 8.37L327.14 8.37L327.14 48.09L334.83 48.09L334.83 8.37M300.24 48.09L288.19 28.71C295.040 26.98 299.43 21.89 299.43 15.65C299.43 12.28 298.10 9.08 295.58 6.40C292.10 2.95 287.59 1.41 280.96 1.41L253.42 1.41L253.42 48.09L261.18 48.09L261.18 29.890L280.21 29.89L291.37 48.09L300.24 48.09M282.55 23.02L261.18 23.02L261.18 8.37L280.96 8.37C284.82 8.37 287.51 8.83 289.81 11.19C290.99 12.44 291.67 14.06 291.67 15.65C291.67 19.78 287.66 23.02 282.55 23.02M241.18 24.71C241.18 11.09 228.83 0.00 213.64 0.00C198.59 0.00 186.35 11.09 186.35 24.71C186.35 38.61 198.34 49.51 213.64 49.51C229.09 49.51 241.18 38.61 241.18 24.71M233.08 24.71C233.08 34.60 224.36 42.64 213.64 42.64C203.06 42.64 194.46 34.60 194.46 24.71C194.46 14.87 203.06 6.87 213.64 6.87C224.36 6.87 233.08 14.87 233.08 24.71M162.64 48.09L181.30 1.41L173.38 1.41L158.83 37.90L146.79 1.60L146.72 1.41L141.11 1.41L129.03 37.90L114.32 1.41L105.99 1.41L124.72 47.91L124.78 48.09L132.35 48.09L143.70 14.35L155.16 48.09L162.64 48.09M107.34 48.09L84.08 1.57L84.00 1.41L76.95 1.41L53.80 47.69L53.60 48.09L61.68 48.09L68.14 34.96L92.30 34.96L98.76 47.94L98.84 48.09L107.340 48.09M89.25 28.76L71.18 28.76L80.22 10.44L80.30 10.44L89.25 28.76M36.66 48.09L44.42 48.09L44.42 1.41L36.66 1.41L36.66 19.28L7.77 19.28L7.77 1.41L0.00 1.41L0.00 48.09L7.77 48.09L7.77 26.15L36.66 26.15L36.66 48.09"/></symbol></svg>'


def _hex(k): return C[k][2] if k in C else k


def html(r, ver):
    gl = f"{r}prototypes/haworth/gl/"
    # 01 logo colour
    modes = []
    for mode in ("Corporate", "Standard", "Expressive"):
        dots = "".join(
            f'<button type="button" class="hb-pair" role="radio" aria-checked="{"true" if i == 2 else "false"}" '
            f'data-bg="{_hex(bg)}" data-fg="{_hex(fg)}" data-mode="{m}" data-u="{esc(u)}" data-b="{esc(b)}" '
            f'aria-label="{esc(u)}" style="--a:{_hex(bg)};--b:{_hex(fg)}"></button>'
            for i, (m, bg, fg, u, b) in enumerate(LOGO) if m == mode)
        modes.append(f'<div class="hb-mode"><p>{mode}</p><div class="hb-pairs">{dots}</div></div>')
    logo = f"""<div class="hb-band hb-b-logo" id="hb-logo">
    <div class="hb-copy hb-rv">
      <p class="hb-k">Logo color <span>01</span></p>
      <h3 class="hb-h">Our Logo</h3>
      <p class="hb-p">Based on mid-century letterforms with a geometric cut, the wordmark is confident and elegant: a nod to Haworth’s heritage with an eye to the future.</p>
      <div class="hb-modes" role="radiogroup" aria-label="Logo color">{"".join(modes)}</div>
    </div>
    <div class="hb-logo-stage hb-rv" style="--lbg:{_hex("cream")};--lfg:{_hex("petrol")}">
      {WM}
      <div class="hb-logo-read" aria-live="polite"><p class="hb-lu">Petrol Black on Cream Tint</p><p class="hb-lb">Marketing collateral, presentations, white papers, website</p><p class="hb-lp">{esc(LOGO_P["Standard"])}</p></div>
    </div>
  </div>"""

    # 02 colour: three groups, the chosen one of each feeds the composition
    rows = []
    for g in ("Neutral", "Dark", "Bright"):
        sws = "".join(
            f'<button type="button" class="hb-sw" role="radio" aria-checked="{"true" if PICK[g] == k else "false"}" '
            f'data-g="{g}" data-hex="{c[2]}" data-n="{esc(c[0])}" style="--c:{c[2]}" aria-label="{esc(c[0])}, {c[2]}">'
            f'<span class="hb-sw-n">{esc(c[0])}</span><span class="hb-sw-v">{c[2]}<span class="hb-sw-pms"><br>{esc(c[3])}</span></span></button>'
            for k, c in C.items() if c[1] == g)
        rows.append(f'<div class="hb-swrow"><p class="hb-swk">{g} <span>choose 1</span></p>'
                    f'<div class="hb-sws" role="radiogroup" aria-label="{g}">{sws}</div></div>')
    n, d, b = (_hex(PICK[g]) for g in ("Neutral", "Dark", "Bright"))
    color = f"""<div class="hb-band hb-b-color" id="hb-color">
    <div class="hb-head hb-rv">
      <p class="hb-k">Color <span>02</span></p>
      <h3 class="hb-h">Neutral + Dark + Bright</h3>
      <p class="hb-p">Complementary darks and brights against a neutral, drawn with the furniture palette in mind. Choose one of each to build a composition.</p>
    </div>
    <div class="hb-color">
      <div class="hb-swrows hb-rv">{"".join(rows)}</div>
      <div class="hb-comp hb-rv" style="--n:{n};--d:{d};--br:{b}" aria-hidden="true">
        <div class="hb-comp-a">{WM}<p class="hb-comp-h">You’re<br>Invited</p><p class="hb-comp-f">Design Miami 2020</p></div>
        <div class="hb-comp-b"><p>Thursday, December 6<br>8 pm Reception<br>8:30 pm Dinner</p><p class="hb-comp-m">A private reception and dinner celebrating design.</p></div>
      </div>
    </div>
  </div>"""

    # 03 type
    fams = "".join(
        f'<button type="button" class="hb-fam" role="radio" aria-checked="{"true" if i == 0 else "false"}" data-fam="{k}">'
        f'<span class="hb-fam-aa hb-f-{k}">Aa</span><span class="hb-fam-n">{esc(nm)}</span><span class="hb-fam-r">{esc(role)}</span></button>'
        for i, (k, nm, role) in enumerate(FAMS))
    typ = f"""<div class="hb-band hb-b-type" id="hb-type">
    <div class="hb-head hb-rv">
      <p class="hb-k">Typography <span>03</span></p>
      <h3 class="hb-h">Founders Grotesk and Plantin</h3>
      <p class="hb-p">Modern design and heritage in combination. The interplay of the two is unique to Haworth and communicates design leadership.</p>
    </div>
    <div class="hb-fams hb-rv" role="radiogroup" aria-label="Typeface">{fams}</div>
    <p class="hb-tester hb-f-xc hb-rv" contenteditable="true" spellcheck="false" aria-label="Type tester, editable">Inspired Design</p>
    <p class="hb-tester-hint">Type to try it</p>
  </div>"""

    # 04 illustration
    chips = '<button type="button" class="hb-chip" aria-pressed="true" data-s="">All</button>' + "".join(
        f'<button type="button" class="hb-chip" aria-pressed="false" data-s="{s}">{s}</button>' for s in STYLES)
    tiles = "".join(
        f'<figure class="hb-il" data-s="{s}" style="--ar:{ar}"><img src="{gl}{f}.webp" alt="{s} illustration, {esc(c)}" loading="lazy" decoding="async">'
        f'<figcaption><b>{s}</b>{esc(c)}</figcaption></figure>'
        for f, ar, s, c in ILLUS)
    illus = f"""<div class="hb-band hb-b-illus" id="hb-illus">
    <div class="hb-head hb-rv">
      <p class="hb-k">Illustration <span>04</span></p>
      <h3 class="hb-h">Align Your Message with the Right Style</h3>
      <p class="hb-p hb-sd" aria-live="polite">From informational, telling a story or a specific point, to abstract, setting a mood or standing in for a concept.</p>
    </div>
    <div class="hb-chips hb-rv" role="group" aria-label="Illustration style">{chips}</div>
    <div class="hb-ils">{tiles}</div>
  </div>"""

    # 05 icons
    tints = "".join(
        f'<button type="button" class="hb-tint" role="radio" aria-checked="{"true" if i == 0 else "false"}" style="--c:{_hex(k)}" data-c="{_hex(k)}" aria-label="{esc(C[k][0])}"></button>'
        for i, k in enumerate(TINTS))
    icons = "".join(
        f'<li class="hb-ic{" is-wide" if len(t) > 2 else ""}"><i style="--m:url({gl}icons/{t[0]}.png)"></i><p>{esc(t[1])}</p></li>'
        for t in ICONS)
    icon = f"""<div class="hb-band hb-b-icons" id="hb-icons">
    <div class="hb-head hb-rv">
      <p class="hb-k">Icons <span>05</span></p>
      <h3 class="hb-h">One Grid</h3>
      <p class="hb-p">Every icon is drawn on a grid of 2.5 pt squares, with all lines at 90° and curves made from perfect circles. Hover an icon to see its grid.</p>
    </div>
    <div class="hb-tints hb-rv" role="radiogroup" aria-label="Icon color">{tints}</div>
    <ul class="hb-ics" style="--ic:{_hex("petrol")}">{icons}</ul>
  </div>"""

    nav = "".join(f'<a href="#hb-{k}">{t}</a>' for k, t in
                  [("logo", "Logo"), ("color", "Color"), ("type", "Type"), ("illus", "Illustration"), ("icons", "Icons")])
    return f"""<section class="sec hb" aria-label="Haworth brand guidelines, in brief">
<link rel="stylesheet" href="{r}css/haworth-brief.css?v={ver}">
<h2 class="sec-h">Brand guidelines, in brief</h2>
{WM_SYMBOL}
<div class="hb-site">
  <div class="hb-top">
    <a class="hb-top-mark" href="#hb-logo" aria-label="Haworth">{WM}</a>
    <p class="hb-top-t">Brand Guidelines</p>
    <nav class="hb-nav" aria-label="Brand guidelines sections">{nav}</nav>
  </div>
  {logo}
  {color}
  {typ}
  {illus}
  {icon}
  <div class="hb-foot"><p>© 2019 Haworth, Inc. Brand guidelines designed with Apartamento Studios.</p></div>
</div>
<script src="{r}js/haworth-brief.js?v={ver}" defer></script>
</section>"""
