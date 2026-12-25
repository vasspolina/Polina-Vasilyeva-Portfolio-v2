"""The Haworth slides, redrawn live for the guidelines on the project page (haworth_brief.py).

Logo animation, Collection lockup, business cards, social stories, invites, white paper, product
sheets and the research deck: live type and vectors, pictures only where the original has a photo.
Every word is the original piece's own.
"""
import os, re
WM = '<svg class="hb-wm" viewBox="0 0 409.6 49.51" aria-hidden="true"><use href="#hb-wm"/></svg>'

# the opener: the logotype alone on Petrol Black
# the logo color pairs from the book (p34), one panel each; the page script sweeps them over one another
OPEN = ('<div class="hb-open" role="img" aria-label="Haworth logo animation">'
        + "".join(f'<div style="background:{b};color:{c}">{WM}</div>' for b, c in
                  [("#F6424B", "#F5F4F9"), ("#004677", "#00A3E1"), ("#8C1D29", "#FF7F41"), ("#00534C", "#1FE78F"), ("#BC543B", "#E7DCAF"), ("#363D4D", "#F5F0DF")])
        + "</div>")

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
