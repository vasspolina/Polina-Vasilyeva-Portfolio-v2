"""Pratt Young Alumni: the four posters, live. One size of type, stacked flush left on one margin, printed over figures as large as the sheet.
young_alumni_print.html() calls html(); js/young-alumni-posters.js moves them. Without the script, or with motion reduced, they are still posters.

The cover: the name stands in two straight rows, then falls into the turned letters of the T-shirt, which is where it rests.
October 24: the second figure counts 0 to 4 and comes nearer at every count, until the two meet. February 28, a mixer: the 2 and the 8 trade colours where they meet, part, and meet again to give them back. It always reads 28.
December 6, 6 to 9 PM: the 6 turns an hour at a time until it is a 9.
"""
import math
import young_alumni_print as y
from young_alumni_axo import COL, ABC, A, L_, letter, shirt_l
W, H, M = 500, 700, y.M
S, LEAD_ = 46, 44                 # the one size and its line
f = y.f_

def lines(L, last=None, first=None):
    """Flush left, hung by the capitals from first or standing on last."""
    y0 = first+S*y.CAP if first is not None else last-(len(L)-1)*LEAD_
    return "".join(y.text(M, y0+i*LEAD_, s, S, track=-6) for i, s in enumerate(L)).replace(f' fill="{COL["blk"]}"', "")
def fig(c, extra=""): w, d, b = ABC[c][:3]; return f'<path{extra} stroke-width="{b}" fill-rule="evenodd" d="{d}"/>'
paint = lambda ref, col, more="": f'<use href="#{ref}" fill="{col}" stroke="{col}"{more}/>'

def sheet(n, ground, ink, art, alt, attrs=""):
    edge = f'<path fill="none" stroke="#111" stroke-width="1" d="M.5 .5H{W-.5}V{H-.5}H.5Z"/>' if ground == "wht" else ""
    return (f'<figure class="ya-fig"><svg class="yp" data-yp="{n}"{attrs} viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><path fill="{COL[ground]}" d="M0 0H{W}V{H}H0Z"/>'
            f'{art}{y.corner(W, H, ink)}{edge}</svg></figure>')

def cover():
    X, Y = [p[0] for p in y.INKS], [p[1] for p in y.INKS]; x0, x1, y0 = min(X), max(X), min(Y); k = (W-2*M)/(x1-x0)
    row = {}; name = {"Y": 0, "O": 0, "G": 0, "A": 1, "L": 1, "M": 1, "I": 1}; box = []
    for l in A["shirt"]:
        P = y.ink(l) if l[0] == "L" else y.ink(l[:4]+[0]+l[5:]); a = [min(p[0] for p in P), max(p[0] for p in P), max(p[1] for p in P)]
        r = name.get(l[0], 0 if l[3] < 300 else 1); box.append((l, a, r)); row.setdefault(r, []).append((l[2], len(box)-1))
    go = {}
    for r, L in row.items():
        L.sort(); w = [box[i][1][1]-box[i][1][0] for _, i in L]; gap = (x1-x0-sum(w))/(len(L)-1); x = x0
        for (_, i), v in zip(L, w): a = box[i][1]; go[i] = (x-a[0], y0+84+r*100-a[2], len(go)); x += v+gap
    s = ""
    for i, (l, a, r) in enumerate(box):
        c = "blk" if l[1] == "yel" else l[1]; g = shirt_l(c) if l[0] == "L" else letter(l[0], c, *l[2:])
        s += f'<g class="yp-l" data-g="{go[i][0]:.2f} {go[i][1]:.2f} {-math.degrees(l[4]):.2f} {l[2]:.2f} {l[3]:.2f} {go[i][2]}">{g}</g>'
    return sheet("name", "yel", "blk", f'<g transform="translate({f(M-x0*k)} {f(M-y0*k)}) scale({k:.5f})">{s}</g><g fill="{COL["blk"]}">{lines(["The next", "big thing", "is here."], last=H-M)}</g>',
                 "Young Alumni poster, yellow: the name in the turned letters of the T-shirt, and under it, large, The next big thing is here.")

def pair(n, ground, ink, a, b, both, k, xa, xb, yy, title, rest, alt, count="", flip=False):
    """Two figures printed one over the other; both: the colour where they meet. flip: the type turns black on the figures."""
    at = lambda x: f'transform="translate({f(x)} {f(yy)}) scale({k})"'
    B = "".join(fig(c, f' data-n="{i}"'+("" if c == b[0] else ' display="none"')) for i, c in enumerate(count)) if count else fig(b[0])
    p = f"yp-{n}-"; mask = lambda i, *r: f'<mask id="{p}{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">{"".join(paint(p+q, "#fff") for q in r)}</mask>'
    # flip: each figure again in the other's colour, seen through a circle that opens from where they meet
    trade = f'<clipPath id="{p}c"><circle cx="{f((xb+xa+ABC[a[0]][0]*k)/2)}" cy="{f(yy+k*330)}" r="0"/></clipPath><g clip-path="url(#{p}c)">{paint(p+"a", COL[b[1]])}{paint(p+"b", COL[a[1]])}</g>' if flip else ""
    art = (f'<defs><g id="{p}a" {at(xa)}>{fig(a[0])}</g><g id="{p}b" {at(xb)}>{B}</g><g id="{p}t">{lines(title, first=M)}{lines(rest, last=H-M)}</g>{mask("m", "a")}{mask("u", "a", "b") if flip else ""}</defs>'
           +paint(p+"a", COL[a[1]])+paint(p+"b", COL[b[1]])+trade+f'<g mask="url(#{p}m)">{paint(p+"b", COL[both])}</g>'
           +f'<use href="#{p}t" fill="{COL[ink]}"/>'+(f'<g mask="url(#{p}u)"><use href="#{p}t" fill="{COL["blk"]}"/></g>' if flip else ""))
    return sheet(n, ground, ink, art, alt, f' data-k="{k}" data-a="{xa}" data-b="{xb}" data-y="{yy}" data-w="{ABC[a[0]][0]}"')

def six():
    k = .98; w, d, b = ABC["6"][:3]; at = f"translate({W/2} {H/2})"
    art = (f'<g class="yp-6" fill="{COL["yel"]}" stroke="{COL["yel"]}" transform="{at}"><g transform="scale({k}) translate({f(-w/2)} -350)">{fig("6")}</g></g>'
           f'<g fill="{COL["blk"]}">{lines(["Pratt Alumni", "Bay Area Network", "Holiday Party"], first=M)}{lines(["Thursday", "December 6, 2018", "6:00–9:00 PM", "Parallel 37", "The Ritz-Carlton", "San Francisco, CA"], last=H-M)}</g>')
    return sheet("six", "blu", "blk", art, "Pratt Alumni Bay Area Network Holiday Party, Thursday, December 6, 2018, 6 to 9 PM, Parallel 37, The Ritz-Carlton, San Francisco: a 6 the height of the sheet")

def html(r, ver):
    k = .78; w = lambda c: ABC[c][0]*k; yy = 76     # clear of the first line of type and of the last
    return ('<div class="ya-cards ya-posters">'+cover()
        +pair("meet", "wht", "blk", ("2", "org"), ("4", "blu"), "yel", k, -8, W+8-w("4"), yy, ["Young Alumni", "Meetup Series"], ["October 24", "One World", "Observatory", "New York City"],
              "Young Alumni Meetup Series, October 24, One World Observatory, New York City: the figures 2 and 4 across the whole sheet", count="01234")
        +pair("mix", "blk", "wht", ("2", "yel"), ("8", "org"), "wht", k, -8, W+8-w("8"), yy, ["Pratt Alumni", "Boston Network", "Mixer"],
              ["Thursday", "February 28, 2019", "6:30–9:30 PM", "The Ginger Man", "148 State Street", "Boston, MA 02109"],
              "Pratt Alumni Boston Network Mixer, Thursday, February 28, 2019, 6:30 to 9:30 PM, The Ginger Man, 148 State Street, Boston: the figures 2 and 8 across the whole sheet", flip=True)
        +six()+f'</div><script src="{r}js/young-alumni-posters.js?v={ver}" defer></script>')
