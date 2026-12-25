"""The Haworth slides, redrawn live for the guidelines on the project page (haworth_brief.py).

Logo animation, Collection lockup, business cards, social stories, invites, white paper, product
sheets and the research deck: live type and vectors, pictures only where the original has a photo.
Every word is the original piece's own.
"""
import os, re
WM = '<svg class="hb-wm" viewBox="0 0 409.6 49.51" aria-hidden="true"><use href="#hb-wm"/></svg>'

# the opener, from the first interactive guidelines: old and new logo side by side, then each logo color
# pair of the book (p34) wipes up over the last as the page scrolls
_EVO = [("2004–2018", "#FFFFFF", "Our Brand Evolution", "The Haworth logotype and design have evolved organically over time, showing the shift from a furniture manufacturer to a premium solutions provider."),
        ("2019", "#F5F4F9", "Our Mark in the World", "Our logo stands out in the global landscape of commercial interiors. It communicates our stature as a leader in our industry and one of the largest privately owned furniture companies in the world.")]
_STD = "The Petrol Black or knock-out neutral logo is used when the content and subject are products or activities or when the logo appears with photography or illustration."
_EXP = "The expressive logo is applied in special cases where items require more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo."
_STD_U, _EXP_U = "Marketing collateral, presentations, white papers, case studies, website", "Fairs and special events, social media"
_WIPE = [  # background, logo, color names, use, text, sample applications
    ("#FFFFFF", "#F6424B", "Bright Red on white", "Corporate", "The red logo is used in corporate communication where the main content is information about Haworth.", "Business cards, stationery, ID badge, name badge"),
    ("#F6424B", "#F5F4F9", "Gray Tint on Bright Red", "Corporate", "Use Bright Red as an accent (e.g., logo or small callout); note that it’s also used for the business card background.", ""),
    ("#F5F0DF", "#363D4D", "Petrol Black on Cream Tint", "Standard", _STD, _STD_U),
    ("#363D4D", "#F5F0DF", "Knock-out Cream Tint on Petrol Black", "Standard", _STD, _STD_U),
    ("#004677", "#00A3E1", "Bright Blue on Dark Blue", "Expressive", _EXP, _EXP_U),
    ("#00534C", "#1FE78F", "Bright Green on Dark Green", "Expressive", _EXP, _EXP_U),
    ("#8C1D29", "#FF7F41", "Bright Orange on Dark Red", "Expressive", _EXP, _EXP_U),
    ("#BC543B", "#E7DCAF", "Bright Cream on Dark Terracotta", "Expressive", _EXP, _EXP_U)]


def opener(gl):
    txt = lambda h, p: f'<h3 class="hb-wl-h">{h}</h3><p class="hb-wl-p">{p}</p>'
    cols = "".join(
        f'<div class="hb-wl-col" style="background:{bg}"><div class="hb-wl-mark">'
        + (WM if j else f'<img src="{gl}logo-2004.svg" alt="Haworth logotype, {y}">')
        + f'</div><p class="hb-s">{y}</p><div class="hb-wl-t">{txt(h, p)}</div></div>' for j, (y, bg, h, p) in enumerate(_EVO))
    tiles = "".join(
        f'<div class="hb-wl" style="background:{bg};color:{fg}">{WM}<div class="hb-wl-d">{txt("Logo Color Usage: " + k, p)}</div>'
        f'<div class="hb-wl-c"><p class="hb-s">{n}</p>' + (f"<p>{u}</p>" if u else "") + "</div></div>" for bg, fg, n, k, p, u in _WIPE)
    return f'<div class="hb-wipe"><div class="hb-wipe-in"><div class="hb-wl"><div class="hb-wl-cols">{cols}</div></div>{tiles}</div></div>'


# logo rules from the book: one stage that changes with the chosen rule, then the misuse examples
_RULES = [
    ("clear", "Clearspace", "X is defined as the area around a logotype that excludes other graphics and typography. Allow for at least double the height (x) clearspace around all sides of the logotype."),
    ("min", "Minimum Size", "Files will be provided of the standard logotype (12 pt) as well as the minimum size. The majority of applications require the standard logo size, with stated exceptions where a minimum size logo is appropriate."),
    ("place", "Placement &amp; Margins", "The logotype acts as a visual anchor and should always be placed toward the top and left-aligned in both print and digital applications. All margins should adhere to the (x) logic and apply appropriate usage (1x, 2x, 3x) depending on scale of the logotype."),
    ("sub", "Sub-Brands", "Sub-brands like Haworth Collection and Haworth Health emphasize the Haworth logo and do not require additional design for differentiation. For sub-brand, use the Haworth logotype followed by descriptors set in Plantin."),
    ("tm", "Trademark", "A registered trademark (®) is used in conjunction with Haworth logo at least once within each application. Recommended placement: in footer with legal text at minimum height.")]


def logo_rules(gl):
    w = lambda css="", svg=WM: f'<div class="hb-dont-w" style="{css}">{svg}</div>'
    word = lambda t, size: f'<span class="hb-dont-o" style="font-size:{size}">{t}</span>'
    grad = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><linearGradient id="hb-grad" x1="0" x2="1"><stop offset="0" stop-color="#363D4D"/><stop offset="1" stop-color="#363D4D" stop-opacity="0"/></linearGradient></svg>'
    donts = [
        ("Do not use drop shadows on the logotype", w("filter:drop-shadow(5px 6px 0 rgba(54,61,77,.35))")),
        ("Do not cut off the logotype", w("overflow:hidden;place-items:start center;aspect-ratio:409.6/33")),
        ("Do not rotate, invert, spin, angle, or pivot the logotype", w("transform:rotate(-8deg)")),
        ("Do not stretch the logotype", w("transform:scaleY(.62)")),
        ("Do not enclose the logotype in a shape", w("border:2px solid currentColor;padding:5% 6%;width:72%;aspect-ratio:auto")),
        ("Do not type the logotype", word("HAWORTH", "clamp(20px,2.4vw,34px)")),
        ("Do not outline the logotype", w("", WM.replace("<svg", '<svg style="fill:none;stroke:currentColor;stroke-width:1.1px"'))),
        ("Do not fade into the background with type on top", w("opacity:.32") + word("Organic Workspace", "clamp(17px,1.7vw,24px)")),
        ("Don’t use more than one logo per visual surface", w("width:40%;place-self:start;margin:12% 0 0 12%") + w("width:34%;position:absolute;right:8%;bottom:14%")),
        ("Do not use gradients in the logotype", grad + w("", WM.replace("<svg", '<svg style="fill:url(#hb-grad)"'))),
        ("Try to avoid a background that makes the logo illegible", w()),
        ("Do not use colors outside of the Haworth palette", w("color:#A45BD8"))]
    tabs = "".join(f'<button type="button" aria-pressed="{"false" if j else "true"}" data-mode="{k}">{t}</button>' for j, (k, t, _) in enumerate(_RULES))
    notes = "".join(f'<p class="hb-p" data-note="{k}"{" hidden" if j else ""}>{n}</p>' for j, (k, _, n) in enumerate(_RULES))
    lis = "".join(f'<li><div class="hb-dont-t"{f""" style="background:url({gl}p52-2.webp) center/cover" """.rstrip() if "illegible" in t else ""}>{b}<i class="hb-dont-x"></i></div><p>{t}</p></li>' for t, b in donts)
    return (f'<div class="hb-lab"><div class="hb-lab-tabs" role="group" aria-label="Logo rules">{tabs}</div><div class="hb-lab-stage" data-mode="clear"><div class="hb-lab-m3"></div>'
            f'<div class="hb-lab-logo"><div class="hb-lab-box"><i>2X</i><i>2X</i><i>2X</i><i>2X</i></div>{WM}<span class="hb-lab-sub">collection</span><span class="hb-lab-tm">®</span><i class="hb-lab-xh">X</i></div>'
            f'<p class="hb-lab-min">1.764 mm minimum height</p><p class="hb-lab-legal">© 2019 Haworth, Inc., Holland, Michigan. All rights reserved. {WM}® is a registered trademark of Haworth, Inc.</p></div>'
            f'<div aria-live="polite">{notes}</div></div>'
            '<div class="hb-head hb-head-s"><h3 class="hb-h">Do Not Change the Logo!</h3><p class="hb-p">Use the Haworth logotype correctly and consistently to maintain design integrity. Here are examples of incorrect logotype usage.</p></div>'
            f'<ul class="hb-donts">{lis}</ul>')


# p44 to 47: type styles at their own size and leading, letter spacing, do and don't
_SPEC = [
    ("xc", 40, 36, "Founders Grotesk Headline", "Founders Grotesk Bold XCnd", "Reserved for the most important item on the page. Maximum 24 characters per line composed in maximum two lines."),
    ("md", 22, 24, "Founders Grotesk Large Title", "Founders Grotesk Medium", "For titles in publications, brochures, i.e customer story. Maximum 24 characters per line."),
    ("md", 15, 18, "Founders Grotesk Medium Title", "Founders Grotesk Medium", "For titles within copy, e.g., white paper. Maximum 30 characters in a maximum of 1 line."),
    ("fg", 10, 12, "Founders Grotesk Standard Text", "Founders Grotesk Regular", "For technical body copy and information e.g. dates, time."),
    ("fg", 8, 10, "Founders Grotesk Subtext", "Founders Grotesk Regular", "For captions, texts in diagrams, running titles, and short supportive copy."),
    ("pl", 24, 30, "Plantin Large Text", "Plantin MT Pro Regular", "For emphasis on messaging. Maximum 24 characters per line. Two line max. Plantin MT Pro is not used for headlines."),
    ("pl", 14, 18, "Plantin Medium Text", "Plantin MT Pro Regular", "For pull quotes and quotes within copy, and short paragraphs not spanning more than one page."),
    ("pl", 9.65, 12, "Plantin Standard Text", "Plantin MT Pro Regular", "For body copy in messaging or long copy blocks spanning multiple pages. Plantin MT Pro is not used for captions and subheads.")]
_LS = [("xc", "Founders Grotesk Bold XCnd"), ("md", "Founders Grotesk Medium"), ("fg", "Founders Grotesk Regular"), ("pl", "Plantin MT Pro Regular")]
_DO = ["Use type to emphasize", "Be concise", "Use title case for headlines, without punctuation", "The larger the type size, the shorter the copy",
       "Stack type rather than forcing it into one line", "Apply callout treatments sparingly to headlines", "Use quotations as pull quotes or introduced within the context of body copy"]
_DONT = ["Never add a period or an exclamation point to a headline", "Never use all caps", "No floating quotations", "Don’t overemphasize everything—this feels too “shouty”",
         "If what you’re trying to say is too long, maybe it should be a caption or body copy and not a headline",
         "Avoid underlining text in all applications unless the text is a digital hyperlink"]


def typography():
    head = lambda h, p="": f'<div class="hb-head hb-head-s"><h3 class="hb-h">{h}</h3>' + (f'<p class="hb-p">{p}</p>' if p else "") + "</div>"
    ul = lambda xs: '<ul class="hb-dash">' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    spec = "".join(f'<div class="hb-sp"><p class="hb-sp-t hb-f-{f}" style="--pt:{pt};--ld:{ld}">{t}</p><div class="hb-sp-n"><p><b>{pt} pt</b></p><p><b>Leading {ld} pt</b></p><p>{n}</p><p>{u}</p></div></div>'
                   for f, pt, ld, t, n, u in _SPEC)
    ls = "".join(f'<div class="hb-ls"><p>{n}</p><p class="hb-f-{f}"><span>Just Right</span><span style="letter-spacing:-.05em">Too Tight</span><span style="letter-spacing:.07em">Too Loose</span></p></div>' for f, n in _LS)
    join = "Join us to celebrate Interior Design’s Hall of Fame Awards at an exclusive pre-dinner reception."
    return (head("Typography Prioritizes Messaging", "Typographic variations built into the use of multiple typefaces and styles define the brand look and feel. Typographic hierarchy is based on a 12 pt grid.")
            + f"<div>{spec}</div>"
            + head("Letter Spacing", "Letter spacing or tracking should typically be set to its default (0). However, when fine-tuning text up to -10 and 10 units of tracking are allowed. "
                   "Never add additional tracking to Founders Grotesk or Plantin outside of the -10 and 10 bracket.")
            + f"<div>{ls}</div>" + head("Typography for Different Kinds of Content")
            + f'<div class="hb-kinds"><div><div class="hb-kd">{WM}<p class="hb-kd-h">Hall of Fame<br>Awards</p><div class="hb-kd-f"><p>Thursday, November 29<br>4:30–7 pm<br><br>The Rose Club<br>in the Plaza Hotel<br>768 5th Avenue</p><p class="hb-kd-s">{join}</p></div></div>'
            + f'<h4 class="hb-s">Do</h4>{ul(_DO)}</div>'
            + f'<div><div class="hb-kd is-no">{WM}<p class="hb-kd-h">You are invited to the Interior Design Hall of Fame Awards Pre-Dinner.</p><div class="hb-kd-g"><p class="hb-kd-s">{join}</p><p>Thursday, November 29 at 4:30–7 pm<br>The Rose Club in the Plaza Hotel, 768 5th Avenue</p></div></div>'
            + f'<h4 class="hb-s">Don’t</h4>{ul(_DONT)}</div></div>')


LOCKUPS = (f'<div class="hb-lock"><div class="is-white">{WM}</div>'
           f'<div class="is-petrol"><div class="hb-col" role="img" aria-label="Haworth Collection">{WM}<sup>®</sup><span>collection</span></div></div></div>')


def cards():  # p77, both sides; contact details are the guidelines' own placeholders
    n, t = "Name and Last Name", "Title/Position"
    front = lambda c: f'<div class="bc is-{c}">{WM}</div>'

    def back(c, n, t, sub=""):
        return (f'<div class="bc bc-b"><div class="bc-sub is-{c}">{WM}{sub}</div><p class="bc-n">{n}</p>'
                f'<p class="bc-t">{t}<br><br>T ### ### ####<br>C ### ### ####<br><br>One Haworth Center, Holland, MI 49423-9576 USA</p></div>')
    rows = [("Standard Business Card", front("red"), back("red", n, t)),
            ("Bilingual Business Card", back("red", n, t), back("red", '<span lang="zh-Hant">姓名</span>', '<span lang="zh-Hant">職位</span>')),
            ("Sub-Brand Business Card", front("petrol"), back("petrol", n, t, "<span>collection</span>"))]
    return '<div class="hb-cards">' + "".join(f"<figure>{a}{b}<figcaption>{c}</figcaption></figure>" for c, a, b in rows) + "</div>"


def social(gl):
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototypes/haworth/gl.js"), encoding="utf8").read()
    ios = re.search(r"const IOS = `(.*?)`;", js, re.S).group(1).replace('"#wm"', '"#hb-wm"').replace("#st-t", "#hb-st-t").replace("#st-b", "#hb-st-b")
    ios = re.sub(r"\n\s*", "", ios)
    org = "".join(f'<p>{"Orgatec"[:k]}<i>{"Orgatec"[k:]}</i></p>' for k in range(1, 8))
    im = lambda f: f'<img src="{gl}{f}" alt="" loading="lazy" decoding="async">'
    S = [("neocon", "NeoCon ‘19, June 11-13", im("neocon-photo.webp") + '<p class="st-a">NeoCon ‘19</p><p class="st-b">June 11-13</p>'),
         ("quote", "Quote by Patricia Urquiola", '<p class="st-a">We all have our own personal preferences for our ideal workspace, but in the future, we will carry their “habitats” with us everywhere we go, to hubs both online and physical.</p><p class="st-b">— Patricia Urquiola</p>' + ios),
         ("orgatec", "Orgatec", f'<div class="st-a">{org}</div>{ios}'),
         ("work", "Work Socially", im("work-socially.webp") + f'<p class="st-a">Work<br>Socially</p><p class="st-b">Learn More</p>{ios}'),
         ("worker", "The Worker/Workplace Relationship, Thursday, September 12", im("worker-workplace.svg") + f'<p class="st-a"><b>The Worker/Workplace Relationship</b><br>Thursday, September 12<br>6–8 pm<br>The Haworth Showroom, NYC</p>{ios}')]
    grad = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
            '<linearGradient id="hb-st-t" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-opacity=".14"/><stop offset="1" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="hb-st-b" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-opacity=".14"/><stop offset="1" stop-opacity="0"/></linearGradient></svg>')
    return grad + '<div class="hb-so" tabindex="0" role="group" aria-label="Social">' + "".join(
        f'<div class="st st-{k}" role="img" aria-label="{l}"><div class="st-in" aria-hidden="true">{h}</div></div>' for k, l, h in S) + "</div>"


JOIN = "Join us to celebrate Interior Design’s<br>Hall of Fame Awards at an exclusive<br>pre-dinner reception."
ART = ('<svg class="pz-art" viewBox="0 0 640 897" preserveAspectRatio="none" aria-hidden="true"><path fill="#005069" d="M0 0h640v897H0z"/>'
       '<path fill="#D9D9DA" d="M0 330h640v567H0z"/>'
       '<path fill="#C4533B" d="M0 262C110 292 230 318 350 318 460 318 560 300 640 276V455C590 428 540 405 475 393 340 368 170 352 0 355z"/>'
       '<path fill="#F2EACB" d="M0 355C170 352 340 368 475 393 505 450 541 510 541 590 541 700 520 812 430 812 300 812 0 700 0 568z"/>'
       '<path fill="#363D4D" d="M0 568C70 610 90 650 190 687 280 720 370 760 415 808 440 835 465 865 483 897H0z"/>'
       '<path fill="#1F2A3C" opacity=".36" d="M372 0C300 80 270 210 284 300 298 395 350 468 425 468 520 466 600 385 640 348V0z"/></svg>')


def invites():
    return f"""<div class="hb-inv">
<div class="pz pz-hof" style="--ar:.714">{WM}<h5>Hall of Fame<br>Awards</h5><p class="pz-se">{JOIN}</p><div class="pz-low"><p>Thursday, November 29<br>4:30–7 pm<br><br>The Rose Club<br>in the Plaza Hotel<br>768 5th Avenue</p><p class="pz-rs">RSVP to hfa@haworth.com</p></div></div>
<div class="pz pz-wide" style="--ar:1.434">{WM}<h5>Hall of Fame<br>Awards</h5><p>Thursday, November 29<br>4:30–7 pm<br><br>The Rose Club<br>in the Plaza Hotel</p><p class="pz-se">{JOIN}</p></div>
<div class="pz pz-art-p" style="--ar:.714">{ART}{WM}<h5>Interior Design<br>Hall of Fame Awards</h5><p>Thursday, November 29<br>4:30–7 pm</p><p class="pz-rs">RSVP haworthevent.com/HallofFame</p></div>
</div>"""


def collateral(a):
    im = lambda f, alt: f'<img src="{a}{f}.webp" alt="{alt}" loading="lazy" decoding="async">'
    line = "".join(f"<li>{x}</li>" for x in ["Tile mounted<br>shelves", "External mounted<br>floating shelves", "Hanging<br>sorter", "Desk Height<br>Nook", "Trays", "Tool cup"])
    return f"""<div class="hb-coll">
<figure><div class="pz pz-paper">{WM}<h5>Designing the Workplace<br>for Innovation</h5><p class="pz-d">July 2019</p>{im("live-paper", "Collage of a woman reading")}</div><figcaption>White Paper</figcaption></figure>
<figure><div class="pz pz-paper">{WM}<p class="pz-r">Workspaces</p><h5>Active Components Upper Storage</h5>{im("live-sheet-cover", "Desk with Active Components upper storage")}</div><figcaption>Product Sheet</figcaption></figure>
<figure><div class="pz pz-paper pz-sheet">{WM}<p class="pz-r"><b>Active Components Upper Storage</b>&ensp;Workspaces</p>{im("live-sheet", "Two people working at desks with upper storage")}
<p class="pz-se">Active Components Upper Storage™ offers a variety of adaptable elements, making open floorplans and smaller workspaces more personal, comfortable, and efficient.</p>
<div class="pz-f"><b>Features</b><ul><li>Personal Divider with Drawer: Connects us to others through cut out details, while allowing for personal space through the partition and storage options.</li><li>Nook: Increases visual privacy, includes organizational elements, and provides USB power access.</li></ul></div>
<div class="pz-l"><b>Statement of Line</b>{im("live-sheet-line", "")}<ul>{line}</ul></div>
<p class="pz-g">HAWORTH® is a registered trademark of Haworth, Inc.<br>© Haworth, Inc. All rights reserved. 2019 9.19<br>haworth.com 800.344.2600</p></div><figcaption>Product Sheet</figcaption></figure>
</div>"""


COLS = [("Visualizer", "p"), ("Price list", "p"), ("Online Store/<br>Quick Ship", "p"), ("Blog", "i"), ("Case<br>Studies", "i"), ("Product<br>Videos", "i"),
        ("White Papers<br>&amp; Research", "a"), ("Planning<br>Services", "a"), ("Resources<br>Portal", "r"), ("Downloadable<br>models", "r"), ("Image<br>Library", "r")]
ROWS = [("Haworth", "11101011111"), ("Herman Miller", "11111111111"), ("Knoll", "11111111111"), ("Vitra", "10111110010"),
        ("Steelcase", "10111x11111"), ("Poltrona Frau", "10101x00010"), ("Arper", "10011x00111")]  # x: the grey dots


def research():
    u = lambda s: f"<u>{s}</u>"
    L = [f"We want to be the brand people view as a solution provider to an entire space…now the whole industry is saying {u('you have to be more than a provider of product, you have to create a whole ecosystem')}, the dealer becomes the person who does that.",
         f"{u('We want to be a design leader')}, that doesn’t mean that it’s just our product, but that we can provide you with the solutions that you need.",
         f"We are becoming a holding company…we have a {u('dual personality as a furniture provider but we are actually a much broader company')}. I think we have to anticipate where it’s headed and at least set the stage for the brand to accommodate that shift.",
         f"We are evolving the company to be {u('more of a premium, but not expensive, provider')}. A premium comes from something in the product, where the client will experience it. Over time that experience will translate into the brand.",
         f"{u('15% of our business in North America and more in Europe is custom made designed by client studio')} for critical clients with the idea we can design together. Our catalogue is 50 million, shipped in 4 to 6 weeks globally. Execution and the attention of service is paramount. We don’t communicate that well."]
    say = {"1": "yes", "0": "no", "x": "yes"}
    head = "".join(f'<th scope="col">{c}</th>' for c, _ in COLS)
    body = "".join(f'<tr><th scope="row">{n}</th>' + "".join(
        f'<td><i class="is-{ {"1": k, "0": "no", "x": "x"}[v] }"></i><span class="vh">{say[v]}</span></td>' for v, (_, k) in zip(vs, COLS)) + "</tr>" for n, vs in ROWS)
    key = "".join(f'<li><i class="is-{k}"></i>{t}</li>' for k, t in [("i", "Inspirational content"), ("a", "A&amp;D resources"), ("r", "Research &amp; services"), ("p", "Purchase tools")])
    return f"""<div class="hb-quotes">{"".join(f"<p>{x}</p>" for x in L)}</div>
<h3 class="hb-h hb-h-s">They express their approaches to design and research differently.</h3>
<div class="hb-mx" tabindex="0" role="group" aria-label="Competitor matrix"><table><thead><tr><td></td>{head}</tr></thead><tbody>{body}</tbody></table></div>
<div class="hb-key"><ul>{key}</ul><p>Sales figures via: FEMB, Marketwatch, Hoovers and Curbed</p></div>
<div class="hb-co"><div><h3 class="hb-h">Challenge:<br>Differentiation.</h3><p class="hb-p">As many companies blend contract and residential, Haworth needs to define where it fits in.</p></div>
<div><h3 class="hb-h">Opportunity:<br>High performance as a service.</h3><p class="hb-p">It’s not about the look of furniture but how it works as a system that benefits company culture.</p></div></div>"""


def photos(a):
    P = [("b064-2-1174", 1174, .667, "New York headquarters, art direction"), ("b065-1-1393", 1393, .995, "Apartamento Studios, art direction"), ("b065-2-1348", 1348, .787, "Orange lounge chair with draped fabric against a blue brick wall")]
    return '<div class="hb-ph">' + "".join(f'<img src="{a}{f}.webp" alt="{t}" style="--ar:{r}" loading="lazy" decoding="async">' for f, w, r, t in P) + "</div>"
