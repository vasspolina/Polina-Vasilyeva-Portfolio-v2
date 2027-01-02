"""Pratt Young Alumni: six wire-bound spreads, type on one page and a drawing of the stickers on the other.

    python3 young_alumni_books.py        # writes assets/pratt/ya-book-*.svg

After the alphabet books on Grilli Type's GT Eesti page; four ways of setting a page come from there: a large figure with lines that step to
the right, a large figure over a rule, words that grow line by line, and an even block of capitals. Letters, drawings, colours and every
word are the programme's own (young_alumni_stickers.py, young_alumni_print.py). A page is 600 x 800; one margin, one small size.
"""
import young_alumni_geometric as geo
import young_alumni_stickers as s
from young_alumni_axo import COL, flat
Y, O, B, N, W, K = (COL[k] for k in ("yel", "org", "blu", "nav", "wht", "blk"))
PW, PH, M, BOLD, SM, LEAD = 600, 800, 64, 46, 25, 33
MX = PW-2*M; F = s.f

def line(t, x, base, h, col, bold=BOLD, fit=None): return s.word(t, x, base, h, col, bold, fit=fit)
def high(t, fit, bold=BOLD): return s.high(t, 100, fit, bold)
def notes(L, col, x=M): return "".join(s.small(t, x, PH-M-(len(L)-1-i)*LEAD, SM, col) for i, t in enumerate(L))

def steps_(fig, a, b, col, ink):
    """A figure as the initial; the first lines step away from it, the others from the margin."""
    h, g, d = 38, 60, 22; top = M+150; x = M+s.adv(fig, 150, BOLD, 0)[1]+26
    o = line(fig, M, top, 150, col)+"".join(line(t, x+i*d, top+i*g, h, ink) for i, t in enumerate(a))
    y = PH-M-(len(b)-1)*g; return o+"".join(line(t, M+18+i*d, y+i*g, h, ink) for i, t in enumerate(b))
def ruled(fig, L, col, ink):
    h = high(fig, MX); y = PH-M; o = ""
    for t in L[::-1]: k = high(L[0], MX); o = line(t, M, y, k, ink)+o; y -= k+30
    y -= 2; o += s.box(M, y-16, MX, 16, ink); h = min(h, y-16-34-M); return o+line(fig, M, y-50, h, col)
def grown(L, hs, col, top=M, gap=.24):
    o = ""; y = top
    for t, h in zip(L, hs): y += h; o += line(t, M, y, h, col); y += max(h*gap, 19)
    return o
def fitted(L, w, col, gap=22):
    o = ""; y = M
    for t in L: h = high(t, w); y += h; o += line(t, M, y, h, col); y += gap
    return o
def block(L, h, g, col, bold=BOLD): return "".join(line(t, M, M+h+i*g, h, col, bold) for i, t in enumerate(L))

def wire():
    """Double loops of wire through square holes, lying over the fold."""
    o = ""; n = 21
    for i in range(n):
        y = 34+i*(PH-68)/(n-1)
        for x in (PW-25, PW+15): o += f'<rect x="{x}" y="{F(y-7)}" width="10" height="14" rx="2" fill="#111"/>'
        for e in (-3.6, 3.6):
            d = f"M{PW-20} {F(y+e+1)}C{PW-12} {F(y+e-5)} {PW+12} {F(y+e-5)} {PW+20} {F(y+e+1)}"; o += s.p(d, "none", "#5a5a5a", 5, ' stroke-linecap="round"')+s.p(d, "none", "#d9d9d9", 2.8, ' stroke-linecap="round"')
    return o
def book(name, left, right, set_=""):
    """left, right: (ground, drawing); the drawing that is a character has a geometric twin, written beside it as ya-book-<name>-geo.svg."""
    o = ""; art = lambda a: a if isinstance(a, str) else a[1 if set_ else 0]
    for i, (g, a) in enumerate((left, right)): o += f'<svg x="{i*PW}" width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}">{s.box(0, 0, PW, PH, g)}{art(a)}</svg>'
    if not set_: book(name, left, right, "-geo")
    return flat(f"ya-book-{name}{set_}.svg", (0, 0, 2*PW, PH), o+s.box(PW-1.5, 0, 3, PH, "#111")+wire())
put = lambda a, k, x=PW/2, y=PH/2, r=0: s.g(a, x, y, k, r)

ALT = {"newyork": "Wire-bound spread: a large 24 and, in lines that step to the right, Young Alumni Meetup Series, October, One World Observatory, New York City; facing it the pigeon",
       "boston": "Wire-bound spread: the lobster with its two glasses; facing it Boston Network Mixer, February 28, in one block of capitals",
       "next": "Wire-bound spread: The next big thing is here, each word as wide as the page allows; facing it the pencil that flies like a rocket",
       "bay": "Wire-bound spread: Bay Area Network Holiday Party, each word larger than the one before; facing it the sea lion with its ball",
       "day": "Wire-bound spread: a large 29 over a rule, Alumni Day; facing it the cat in its mortarboard",
       "mentor": "Wire-bound spread: a mortarboard and a pencil; facing it Young Alumni Mentorship Program, Pratt Institute, in light capitals"}
def make():
    book("newyork", (W, steps_("24", ["YOUNG", "ALUMNI", "MEETUP", "SERIES"], ["OCTOBER", "ONE WORLD", "OBSERVATORY", "NEW YORK", "CITY"], O, N)), (W, (put(s.pigeon(), 1.58, 226, 390), geo.PAGES["newyork"]())))
    book("boston", (N, (put(s.lobster(), 1.66, y=405), geo.PAGES["boston"]())), (Y, block(["BOSTON", "NETWORK", "MIXER", "FEBRUARY", "28"], 72, 100, N)+notes(["The Ginger Man", "148 State Street", "Boston, MA 02109"], "nav")))
    book("next", (O, fitted(["THE", "NEXT", "BIG", "THING"], 372, W)+s.small("is here.", M, PH-M, 46, "wht")), (W, (put(s.rocket(), 1.86, 300, 392, 14), geo.PAGES["next"]())))
    book("bay", (B, grown(["BAY", "AREA", "NETWORK", "HOLIDAY", "PARTY"], (44, 56, 70, 84, 116), W)+notes(["Thursday", "December 6, 2018", "Parallel 37", "The Ritz-Carlton"], "wht")), (Y, (put(s.lion(), 1.72, 300, 466), geo.PAGES["bay"]())))
    book("day", (W, ruled("29", ["ALUMNI", "DAY"], O, N)), (B, (put(s.cat(), 1.9, 292, 378), geo.PAGES["day"]())))
    book("mentor", (O, (put(s.board(N, Y, W), 2.05, 300, 335)+put(s.pencil(210, Y, K, W, B), 1.9, 300, 585, -5), geo.PAGES["mentor"]())), (W, block(["YOUNG", "ALUMNI", "MENTORSHIP", "PROGRAM", "PRATT", "INSTITUTE"], 54, 88, N, 0)))
def html(r, ver):
    """Both sets of drawings lie in the page; the switch shows one. It works without a script (radio buttons and css/site.css)."""
    src = lambda n: f"{r}assets/pratt/ya-book-{n}.svg?v={ver}"
    img = lambda n: (f'<figure class="ya-fig"><img class="is-drawn" src="{src(n)}" width="{2*PW}" height="{PH}" alt="{ALT[n]}" loading="lazy" decoding="async">'
                     f'<img class="is-geo" src="{src(n+"-geo")}" width="{2*PW}" height="{PH}" alt="{ALT[n]}, built from circles, triangles and bars" loading="lazy" decoding="async"></figure>')
    pick = "".join(f'<label><input type="radio" name="ya-set" value="{v}" aria-label="{a}"{k}><svg viewBox="-100 -100 200 200" aria-hidden="true"><clipPath id="ya-set-{v}"><circle r="100"/></clipPath><g clip-path="url(#ya-set-{v})">{m}</g></svg></label>'
                   for v, a, k, m in zip(("geo", "drawn"), ("Geometric illustrations", "Drawn illustrations"), (" checked", ""), geo.button()[::-1]))
    return f'<div class="ya-books" data-tone="#111111" data-ink="#FFFFFF"><div class="ya-set" role="radiogroup" aria-label="Illustrations">{pick}</div>{"".join(img(n) for n in ALT)}</div>'

if __name__ == "__main__": make()
