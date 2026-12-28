"""Artists & Leaders: the Fall 2019 brochure of Pratt's School of Continuing and Professional Studies, set again.

    python3 pratt_brochure.py             # writes assets/pratt/artists-leaders-{outside,inside}.svg
    python3 pratt_brochure.py --type FONT # first reads the letters it needs from Apercu Regular Pro into pratt_brochure_type.json

Words, painting and photograph are those of the printed brochure (assets/pratt/scps-2019-5400.webp). Layouts after typography-references: the second
line of the title pushed right (1843), the picture as a block under it (1722), the dates as a programme with a hairline between months (1719).
"""
import base64, io, json, os, sys
from PIL import Image
import young_alumni_print as y
HERE = os.path.dirname(os.path.abspath(__file__)); y.TYPE = os.path.join(HERE, "pratt_brochure_type.json"); y.USED = set()
if os.path.exists(y.TYPE): y.T.clear(); y.T.update(json.load(open(y.TYPE)))
W, H, M, SM, LEAD = 500, 750, y.M, 13, 17; f_, COL = y.f_, y.COL; OUT = os.path.join(HERE, "assets/pratt/artists-leaders-")
SRC = Image.open(os.path.join(HERE, "assets/pratt/scps-2019-5400.webp")).convert("RGB")
def picture(im, x, by, w, h, q=88):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return f'<image x="{f_(x)}" y="{f_(by)}" width="{f_(w)}" height="{f_(h)}" preserveAspectRatio="none" href="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"/>'
def wrap(s, w):
    L = [""]
    for t in s.split():
        n = (L[-1]+" "+t).strip()
        if y.width(n, SM) > w and L[-1]: L.append(t)
        else: L[-1] = n
    return L
def lines(x, top, L, col="blk"): return y.top(x, top, L, SM, LEAD, col=col)
def blocks(x, items, w, top=None, foot=None):
    """A name in colour, its text straight under it, one line between; hung from top or standing on foot."""
    B = [(n, [l for t in T for l in wrap(t, w)]) for n, T in items]; n = sum(len(L)+1 for _, L in B)+len(B)-1
    if top is None: top = foot-(n-1)*LEAD-SM*y.CAP
    s = ""; at = top
    for name, L in B: s += lines(x, at, [name], "org")+lines(x, at+LEAD, L); at += (len(L)+2)*LEAD
    return s, top
def save(name, *panels):
    s = "".join(f'<g transform="translate({i*W} 0)"><path fill="{c}" d="M0 0H{W}V{H}H0Z"/>{p}</g>' for i, (c, p) in enumerate(panels))
    s += f'<path fill="none" stroke="{COL["blk"]}" stroke-width="1" d="M.5 .5H{2*W-.5}V{H-.5}H.5ZM{W} 0V{H}"/>'
    open(OUT+name+".svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2*W} {H}" width="{2*W}" height="{H}">{s}</svg>')

def cover():
    art = SRC.transform((1180, 974), Image.QUAD, (4050+94, 801, 4050+91, 1767, 4050+1262, 1767, 4050+1267, 801), Image.BICUBIC)   # the canvas alone, squared
    h = W*974/1180; s = picture(art, 0, H-h, W, h, 90)
    z = 66; s += y.head(M, M, ["ARTISTS"], z, 30)+y.text(W-M, M+z*y.CAP+z*1.02, "& LEADERS", z, "blk", 30, 1)
    foot = H-h-M; at = foot-2*LEAD-SM*y.CAP
    s += lines(M, at, ["Pratt Institute", "School of Continuing and", "Professional Studies"])+lines(W/2, at, ["Architecture, Art, Design,", "and Creative Writing", "pratt.edu/scps-fall2019"])
    return s+y.logo(W-M-y.LW, M, y.LH)
def back():
    """The mailing side, read with the sheet turned; the address goes in the empty part."""
    s = y.logo(M, M, y.LH); at = W-M-3*LEAD-SM*y.CAP
    s += y.text(H-M, M+SM*y.CAP, "Non Profit Org", SM, "blk", 6, 1)+"".join(y.text(H-M, M+SM*y.CAP+(i+1)*LEAD, t, SM, "blk", 6, 1) for i, t in enumerate(["US Postage", "PAID", "Pratt Institute"]))
    s += lines(M, at-LEAD, ["Pratt Institute", "School of Continuing and Professional Studies", "Pratt Manhattan Center", "144 West 14th Street, Room 209", "New York, NY 10011"])
    s += lines(H/2+M, at+LEAD, ["pratt.edu/scps-fall2019", "prostudy@pratt.edu", "855.551.7727"])
    return f'<g transform="translate(0 {H}) rotate(-90)">{s}</g>'
def general():
    c = W/2; w = W/2-M-12
    left, t = blocks(M, [("Pratt Institute", ["School of Continuing and Professional Studies", "Pratt Manhattan Center", "144 West 14th Street, Room 209", "New York, NY 10011"]),
        ("Accessibility", ["Pratt strives to make all programs, services, and activities accessible and will provide assistance to accommodate any individuals with disabilities. Security personnel are available for assistance located at booths at 200 Willoughby Avenue and in the lobby entrance of Pratt Manhattan Center, 144 West 14th Street. Additional accessibility resources are available at www.pratt.edu/accessibility."])], w, foot=H-M)
    right, _ = blocks(c, [("Pratt Institute", ["200 Willoughby Avenue", "ISC Building, 2nd Floor", "Brooklyn, NY 11205"]),
        ("International Students", ["Specific programs are available to international students who meet the I-20 requirements of an F1 visa. For advisement, please email prostudy@pratt.edu."]),
        ("Follow us on", ["DESIGNTERRA©", "Facebook", "Instagram", "LinkedIn", "Twitter"])], W-M-c, top=t)
    h = t-M; ph = 1350*h/W; y0 = 505; print("photograph", round(h)); return picture(SRC.crop((0, y0, 1346, y0+round(ph))), 0, 0, W, h)+left+right
DATES = [("July", [("15", "Registration for fall 2019 opens")]), ("August", [("26", "Fall term begins")]), ("September", [("2", "Labor Day, all Institute closed")]),
    ("October", [("14", "Columbus Day, offices closed")]), ("November", [("3", "Daylight Savings Time ends"), ("18", "Registration for spring 2020 opens"), ("28", "Thanksgiving Holiday, all Institute closed")]),
    ("December", [("20", "End of fall 2019 term"), ("23–January 1", "Winter break, all Institute closed")]),
    ("January 2020", [("2", "Offices reopen"), ("20", "Martin Luther King birthday, all Institute closed"), ("21", "Spring 2020 term begins")])]
def dates():
    z = 38; s = y.head(M, M, ["IMPORTANT DATES", "FALL TERM"], z, 60); d, e, at = 124, 218, M+z*y.CAP+z*.98+40; pad = 9
    for m, D in DATES:
        s += f'<path stroke="{COL["blk"]}" stroke-width=".8" d="M{M} {f_(at)}H{W-M}"/>'; at += pad; s += lines(M, at, [m])
        for day, what in D: L = [what] if y.width(what, SM) <= W-M-e else [p+c for p, c in zip(what.split(", "), (",", ""))]; s += lines(d, at, [day], "org")+lines(e, at, L); at += len(L)*LEAD
        at += pad-LEAD+SM*y.CAP
    s += f'<path stroke="{COL["blk"]}" stroke-width=".8" d="M{M} {f_(at)}H{W-M}"/>'
    a, t = blocks(M, [("Online", ["pratt.edu/scps"]), ("In Person", ["Visit our Manhattan office", "Monday–Friday, 10 AM–5 PM"])], 200, foot=H-M); b, _ = blocks(e, [("By Phone", ["855.551.7727"]), ("Schedules and Tuition", ["Please visit our website"])], 250, top=t)
    print("dates end", round(at), "register starts", round(t)); return s+lines(M, t-2*LEAD, ["How to register"])+a+b
def make(): save("outside", (COL["yel"], back()), ("#fff", cover())); save("inside", ("#fff", general()), ("#fff", dates()))
if __name__ == "__main__":
    make()
    if "--type" in sys.argv: y.read_type(sys.argv[sys.argv.index("--type")+1]); make()
