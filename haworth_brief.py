"""Haworth brand guidelines, native on the project page: opens on the logo animation, with the slides
redrawn live inside it (haworth_pieces.py) and the website prototype on the page's own ground.

Written straight into the project page (no device frame): logo color, palette, typefaces,
inspiration, infographics and sketch, and the icon set. The wording and values are the 2019
brand book's own (page numbers in the comments); nothing here is paraphrased and there are no
controls, because the book has none.

    import haworth_brief; haworth_brief.html("../", VER, site)
"""
import html as _h
import haworth_infographics as ig
import haworth_layouts as lay
import haworth_pieces as pc
esc = _h.escape

C = {  # p31 to 33: name, group, hex, PMS
    "gray": ("Gray Tint", "Neutral", "#F5F4F9", "Tint 70% PMS Cool Gray 1 U / C"),
    "cream": ("Cream Tint", "Neutral", "#F5F0DF", "Tint 40% PMS 7500 U / C"),
    "petrol": ("Petrol Black", "Dark", "#363D4D", "PMS 303 U / C"),
    "dred": ("Dark Red", "Dark", "#8C1D29", "PMS 201 U / C"),
    "terra": ("Dark Terracotta", "Dark", "#BC543B", "PMS 173 U / C"),
    "dgreen": ("Dark Green", "Dark", "#00534C", "PMS 329 U / C"),
    "dblue": ("Dark Blue", "Dark", "#004677", "PMS 2187 U / C"),
    "red": ("Bright Red", "Bright", "#F6424B", "PMS 2035 U / C"),
    "bblue": ("Bright Blue", "Bright", "#00A3E1", "PMS 2191 U / C"),
    "borange": ("Bright Orange", "Bright", "#FF7F41", "PMS 164 U / C"),
    "bcream": ("Bright Cream", "Bright", "#E7DCAF", "PMS 7500 U / C"),
    "bgreen": ("Bright Green", "Bright", "#1FE78F", "PMS 2412 U / C"),
}
CMYK = {"gray": "3 2 4 0", "cream": "3 3 12 0", "petrol": "100 47 22 82", "dred": "7 100 68 32", "terra": "20 78 84 8", "dgreen": "100 14 60 49",
        "dblue": "100 47 0 48", "red": "0 97 100 3", "bblue": "82 11 0 0", "borange": "0 59 80 0", "bcream": "3 4 27 2", "bgreen": "48 0 45 0"}
ON_DARK = {"petrol", "dred", "terra", "dgreen", "dblue"}  # swatches that take Cream Tint text

FAMS = [  # key, name, role
    ("xc", "Founders Grotesk Bold XCnd", "Communicates headlines, titles, or top level short messages."),
    ("fg", "Founders Grotesk", "Used for supporting texts such as captions and for pure information (when, where, how to get there)."),
    ("pl", "Plantin MT Pro", "Used for body copy that is longer than one paragraph such as white papers or customer stories."),
]

INSPO = [  # p61 and 62: file, aspect, illustrator, style
    ("p61-6", .797, "Mike McQuade", "Collage"), ("p61-4", 1.406, "Cristiana Couceiro", "Collage"), ("p61-1", 1, "Matthew Hancock", "Collage"),
    ("p61-7", 1.41, "Timo Kuilder", "Line art"), ("p61-2", .724, "Lennard Kok", "Line art"), ("p61-5", 1.499, "Jonathan Calugi", "Line art"),
    ("p62-2", .762, "Noémie Cédille", "Abstract"), ("p62-1", .752, "John Zabawa", "Abstract"), ("p62-3", .758, "Ana Montiel", "Abstract"),
]
SKETCH = [("p60-1", "Textured sketch of a lounge", "Textured sketch"), ("p60-2", "Textured sketch of a meeting table", "Textured sketch"),
          ("lineart", "Line drawing of an office floor", "Line art sketch")]  # p60

# p64, in rows that read together. Wide icons span two cells; the set fills 30 cells, so rows
# close evenly at 6 across on desktop and 3 on a phone.
ICONS = [("man", "Man"), ("woman", "Woman"), ("sitting", "Sitting"), ("in-motion", "In motion"), ("group", "Group of people", 1),
         ("profile", "Profile"), ("profile-man", "Profile: man"), ("profile-woman", "Profile: woman"), ("profile-focus", "Profile: focus"),
         ("collaboration", "Collaboration", 1),
         ("profile-creative", "Profile: creative/thinking"), ("profile-divergent", "Profile: divergent"), ("profile-convergent", "Profile: convergent"),
         ("ideas", "Innovation/Ideas"), ("focus", "Focus"), ("restore", "Restore"),
         ("well-being", "Well-being"), ("engaged", "Engaged employee"), ("disengaged", "Disengaged employee"),
         ("fern-front", "Fern chair front"), ("fern-side", "Fern chair 90° side"), ("global", "Global"),
         ("furniture", "Furniture application", 1), ("network", "Technology/Network"), ("building", "Building"), ("trees", "Trees"), ("city", "Buildings and Trees")]

WM = ('<svg class="hb-wm" viewBox="0 0 409.6 49.51" aria-hidden="true"><use href="#hb-wm"/></svg>')
WM_SYMBOL = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="hb-wm" viewBox="0 0 409.60 49.51"><path d="M409.60 48.09L409.60 1.41L401.84 1.41L401.84 19.28L372.95 19.28L372.95 1.41L365.18 1.41L365.18 48.09L372.95 48.09L372.95 26.150L401.84 26.15L401.84 48.09L409.60 48.09M334.83 8.37L354.20 8.37L354.20 1.41L307.68 1.41L307.68 8.37L327.14 8.37L327.14 48.09L334.83 48.09L334.83 8.37M300.24 48.09L288.19 28.71C295.040 26.98 299.43 21.89 299.43 15.65C299.43 12.28 298.10 9.08 295.58 6.40C292.10 2.95 287.59 1.41 280.96 1.41L253.42 1.41L253.42 48.09L261.18 48.09L261.18 29.890L280.21 29.89L291.37 48.09L300.24 48.09M282.55 23.02L261.18 23.02L261.18 8.37L280.96 8.37C284.82 8.37 287.51 8.83 289.81 11.19C290.99 12.44 291.67 14.06 291.67 15.65C291.67 19.78 287.66 23.02 282.55 23.02M241.18 24.71C241.18 11.09 228.83 0.00 213.64 0.00C198.59 0.00 186.35 11.09 186.35 24.71C186.35 38.61 198.34 49.51 213.64 49.51C229.09 49.51 241.18 38.61 241.18 24.71M233.08 24.71C233.08 34.60 224.36 42.64 213.64 42.64C203.06 42.64 194.46 34.60 194.46 24.71C194.46 14.87 203.06 6.87 213.64 6.87C224.36 6.87 233.08 14.87 233.08 24.71M162.64 48.09L181.30 1.41L173.38 1.41L158.83 37.90L146.79 1.60L146.72 1.41L141.11 1.41L129.03 37.90L114.32 1.41L105.99 1.41L124.72 47.91L124.78 48.09L132.35 48.09L143.70 14.35L155.16 48.09L162.64 48.09M107.34 48.09L84.08 1.57L84.00 1.41L76.95 1.41L53.80 47.69L53.60 48.09L61.68 48.09L68.14 34.96L92.30 34.96L98.76 47.94L98.84 48.09L107.340 48.09M89.25 28.76L71.18 28.76L80.22 10.44L80.30 10.44L89.25 28.76M36.66 48.09L44.42 48.09L44.42 1.41L36.66 1.41L36.66 19.28L7.77 19.28L7.77 1.41L0.00 1.41L0.00 48.09L7.77 48.09L7.77 26.15L36.66 26.15L36.66 48.09"/></symbol></svg>'


def _hex(k): return C[k][2] if k in C else k


def _band(key, cls, head, text, body):
    return f"""<div class="hb-band {cls}" id="hb-{key}">
    <div class="hb-head"><h3 class="hb-h">{esc(head)}</h3>{f'<p class="hb-p">{esc(text)}</p>' if text else ""}</div>
    {body}
  </div>"""


def html(r, ver, site=""):
    a = f"{r}assets/haworth/"
    gl = f"{r}prototypes/haworth/gl/"

    def fig(f, alt, cap="", ar=""):
        style = f' style="--ar:{ar}"' if ar else ""
        return (f'<figure{style}><img src="{gl}{f}.webp?v={ver}" alt="{esc(alt)}" loading="lazy" decoding="async">'
                + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")

    logo = _band("logo", "hb-b-sand", "Our Logo",
                 "Our Haworth logo is the primary frame of reference for our brand and the unifying element across all communications. "
                 "It is based on mid-century letter forms with a geometric cut. The result is confident and elegant, a nod to Haworth’s heritage with an eye to the future.",
                 pc.LOCKUPS + pc.logo_rules(gl))

    # the palette as columns that open one at a time while the page scrolls, from the first interactive guidelines
    def col(j, k, c):
        codes = [("HEX", c[2]), ("RGB", " ".join(str(int(c[2][i:i + 2], 16)) for i in (1, 3, 5))), ("CMYK", CMYK[k]), ("PMS", c[3].replace("PMS ", ""))]
        return (f'<div class="hb-cc{"" if j else " is-open"}" style="background:{c[2]};color:{_hex("cream" if k in ON_DARK else "petrol")}">'
                f'<div class="hb-cc-in"><h4 class="hb-cc-n">{c[0]}</h4><p>{c[1]}</p><div class="hb-cc-v">'
                + "".join(f'<span>{n}</span><span>{v}</span><button type="button" data-v="{v}" aria-label="Copy {n} {v}">Copy</button>' for n, v in codes)
                + f'</div></div><button type="button" class="hb-cc-go" aria-label="{c[0]}"></button></div>')
    color = _band("color", "hb-b-gray", "Color Formula: Neutral + Dark + Bright",
                  "We use colors in the right proportions to create harmony. The neutral color is a backdrop for and paired with complementary dark and bright colors.",
                  '<div class="hb-cols">' + "".join(col(j, k, c) for j, (k, c) in enumerate(C.items())) + "</div>").replace(
        '<div class="hb-head">', '<div class="hb-stage"><div class="hb-head">', 1) + "</div>"

    fams = "".join(
        f'<div class="hb-fam"><p class="hb-fam-aa hb-f-{k}" aria-hidden="true">Aa</p><h4 class="hb-s">{esc(nm)}</h4><p class="hb-fam-r">{esc(role)}</p>'
        f'<p class="hb-fam-g hb-f-{k}" aria-hidden="true">ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789</p></div>'
        for k, nm, role in FAMS)
    typ = _band("type", "hb-b-dark", "Typography",
                "The use of Founders Grotesk and Plantin is key to the integrity of the Haworth design system. They are used when the brand expression is the strongest "
                "to convey clear and confident messaging. The interplay of this typeface combination is unique to Haworth and communicates design leadership.",
                f'<div class="hb-fams">{fams}</div>' + pc.typography())

    inspo = _band("inspiration", "hb-b-gray", "Inspiration",
                  "Some styles can be executed in-house while others may be commissioned to external illustrators to develop our illustration library.",
                  '<div class="hb-ils">' + "".join(fig(f, f"{st} by {by}", f"<b>{esc(by)}</b> {st}", ar) for f, ar, by, st in INSPO) + "</div>")

    info = _band("infographics", "hb-b-cream", "Infographics",
                 "Infographics are visual representations of information that use bold messaging and graphics to create confident compositions by using the entire page and mix of muted and accent colors.",
                 ig.figures(light=True))  # p59
    sketch = _band("sketch", "hb-b-cream is-next", "Sketch",
                   "Sketch is an approach to representing spaces. This style adds collage techniques with a hand-drawn look. "
                   "An alternative approach is to use a precise, in-perspective line art style that maintains size and construction details true to reality.",
                   '<div class="hb-figs is-3">' + "".join(fig(*x) for x in SKETCH) + "</div>")

    icons = "".join(
        f'<li{" class=is-wide" if len(t) > 2 else ""}><i style="--m:url({gl}icons/{t[0]}.png)"></i><p>{esc(t[1])}</p></li>' for t in ICONS)
    icon = _band("icons", "hb-b-dark", "One Grid",
                 "Icons are conceptualizations of ideas and crystallize an idea in a single, abstract image. They are used as a shorthand, whereas illustrations are used to explain "
                 "a longer story or concepts. Our icons follow a grid of 2.5 pt squares with all lines at 90° angles and curves created from perfect circles.",
                 f'<ul class="hb-ics">{icons}</ul>')

    # texts below are the brand book's own (p43, 77, 80 on)
    layout = _band("layout", "hb-b-sand", "Modular Layout",
                   "Our modular system is based on dividing the page in fourths. Compositions are created by placing content inside the modular fourths. "
                   "Recommended modular layouts are half-half and 1 to 3.", lay.html(gl))  # p42 and 43
    cards = _band("cards", "hb-b-cream", "Business Card",
                  "Our business cards were designed to accommodate bilingual usage for global regions and different color usage for sub-brands.", pc.cards())
    social = _band("social", "hb-b-dark", "Social",
                   "On social media, people have less time to read and there is much more competing messaging. Social media applications should be more immediate "
                   "and expressive in color, photography, and illustration.", pc.social(gl))
    photo = _band("photo", "hb-b-gray", "Photography elevates the brand",
                  "Photography humanizes the deep research that goes into our understanding of how people use space, and brings product to life in an aspirational way "
                  "by showing how it fits into lives and spaces.", pc.photos(a)).replace(
        '<div class="hb-head">', '<div class="hb-head"><p class="hb-s">Art direction</p>')
    invites = _band("invites", "hb-b-dark", "Invites", "Printed invites should capture the audience’s attention through color, imagery, and headlines.", pc.invites())
    coll = _band("collateral", "hb-b-cream", "Collateral",
                 "White papers showcase our depth of research and innovation. The product sheet shows product in use with a succinct summary of product features.", pc.collateral(a))
    motion = (f'<div class="hb-motion"><video src="{a}haworth-motion.mp4?v={ver}" poster="{a}haworth-motion-1920.webp" width="1920" height="1080" '
              'aria-label="Haworth motion graphics" muted loop playsinline controls preload="none"></video></div>')
    res = _band("research", "hb-b-gray", "Opportunity: Shift from manufacturer to premium solution provider.", "", pc.research()).replace(
        '<div class="hb-head">', '<div class="hb-head"><p class="hb-s">Brand strategy</p>')

    nav = "".join(f'<a href="#hb-{k}">{t}</a>' for k, t in
                  [("logo", "Logo"), ("color", "Color"), ("type", "Typography"), ("layout", "Layout"), ("site", "Website"), ("social", "Social"), ("photo", "Art direction"),
                   ("collateral", "Collateral"), ("infographics", "Infographics"), ("icons", "Icons"), ("research", "Brand strategy")])
    return f"""<section class="sec hb" aria-label="Haworth brand guidelines">
<link rel="stylesheet" href="{r}css/haworth-brief.css?v={ver}">
<link rel="stylesheet" href="{r}prototypes/haworth/infographics.css?v={ver}">
<h2 class="sec-h">Brand guidelines</h2>
{WM_SYMBOL}
<div class="hb-site">
  {pc.opener(gl)}
  <div class="hb-top">
    <a class="hb-top-mark" href="#hb-logo" aria-label="Haworth">{WM}</a>
    <p class="hb-top-t">Brand Guidelines</p>
    <nav class="hb-nav" aria-label="Brand guidelines sections">{nav}</nav>
  </div>
  {logo}
  {color}
  {typ}
  {layout}
  {cards}
</div>
<div class="hb-web" id="hb-site">{site}</div>
<div class="hb-site">
  {social}
  {photo}
  {invites}
  {coll}
  {inspo}
  {info}
  {sketch}
  {icon}
  {motion}
  {res}
  <div class="hb-foot"><p>© 2019 Haworth, Inc., Holland, Michigan. All rights reserved.</p></div>
</div>
<script src="{r}prototypes/haworth/infographics.js?v={ver}" defer></script>
<script>
(() => {{
  const v = document.querySelector(".hb-motion video"); // the motion piece runs only while it is on screen
  new IntersectionObserver(es => es.forEach(e => e.isIntersecting && !matchMedia("(prefers-reduced-motion: reduce)").matches ? v.play().catch(() => {{}}) : v.pause()), {{ threshold: .2 }}).observe(v);

  // logo: each color pair wipes up over the last as the page scrolls
  const wipe = document.querySelector(".hb-wipe"), wl = [...wipe.querySelectorAll(".hb-wl")];
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, clamp = x => Math.min(1, Math.max(0, x));
  let shown = -1; // the page, its header too, takes the color pair on show
  const draw = () => {{
    let top = 0;
    const at = clamp(-wipe.getBoundingClientRect().top / (wipe.offsetHeight - innerHeight)) * (wl.length - 1);
    wl.forEach((el, i) => {{
      const e = i ? ease(clamp((at - i + .7) / .7)) : 1;
      el.style.visibility = e > 0 ? "visible" : "hidden";
      el.style.clipPath = `inset(${{(1 - e) * 100}}% 0 0 0)`;
      if (e > .5) top = i;
    }});
    if (top !== shown) {{ shown = top; const c = getComputedStyle(wl[top]); wipe.dataset.tone = top ? c.backgroundColor : "#fff"; wipe.dataset.ink = top ? c.color : "#363D4D"; dispatchEvent(new Event("tone")); }}
  }};
  addEventListener("scroll", draw, {{ passive: true }}); addEventListener("resize", draw); draw();

  // logo rules: a tab changes what the stage shows
  const lab = document.querySelector(".hb-lab"), tabs = [...lab.querySelectorAll("[aria-pressed]")];
  tabs.forEach(b => b.addEventListener("click", () => {{
    tabs.forEach(x => x.setAttribute("aria-pressed", x === b));
    lab.querySelector(".hb-lab-stage").dataset.mode = b.dataset.mode;
    lab.querySelectorAll("[data-note]").forEach(n => n.hidden = n.dataset.note !== b.dataset.mode);
  }}));

  // layout rows: scrolled by hand or one page at a time with the buttons
  document.querySelectorAll(".hb-rail-w").forEach(w => {{
    const r = w.firstElementChild, bs = [...w.querySelectorAll("button")];
    const sync = () => {{ bs[0].disabled = r.scrollLeft < 4; bs[1].disabled = r.scrollLeft > r.scrollWidth - r.clientWidth - 4; }};
    bs.forEach(b => b.addEventListener("click", () => r.scrollBy({{ left: b.dataset.d * (r.children[1].offsetLeft - r.children[0].offsetLeft), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }})));
    r.addEventListener("scroll", sync, {{ passive: true }}); addEventListener("resize", sync); sync();
  }});

  // palette: scrolling through the section opens one color after another; a click goes to that color's place in the scroll
  const sec = document.getElementById("hb-color"), cc = [...sec.querySelectorAll(".hb-cc")];
  const span = () => sec.offsetHeight - innerHeight;
  const open = () => {{
    const at = Math.round(Math.min(1, Math.max(0, -sec.getBoundingClientRect().top / span())) * (cc.length - 1));
    cc.forEach((c, i) => c.classList.toggle("is-open", i === at));
  }};
  addEventListener("scroll", open, {{ passive: true }}); addEventListener("resize", open); open();
  cc.forEach((c, i) => {{
    c.querySelector(".hb-cc-go").addEventListener("click", () => scrollTo({{ top: sec.getBoundingClientRect().top + scrollY + span() * i / (cc.length - 1), behavior: "instant" }}));
    c.querySelectorAll("[data-v]").forEach(b => b.addEventListener("click", () => navigator.clipboard.writeText(b.dataset.v).then(() => {{
      b.textContent = "Copied"; clearTimeout(b.t); b.t = setTimeout(() => b.textContent = "Copy", 1400);
    }}).catch(() => {{}})));
  }});
}})();
</script>
</section>"""
