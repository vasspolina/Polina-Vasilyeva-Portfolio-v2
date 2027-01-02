"""The fifteen gestures of Choreographed Creation of a Font as two-ink figures, one for each letter.

Joints are read off stills of the film (one still a letter), in the pixels of the 1400 x 518 clips; the floor is y 398.
    svg(i, letter_svg)  figure i as an svg group; WIDTHS gives the room each one needs
"""
RED, INK, BG = "var(--rs-red)", "#fff", "#000"
# head: x, y, where the face points (1 side, .5 half, 0 back), tilt | torso, skirt: polygons | arms: shoulder, elbow, wrist, hand, behind the body or not | legs | shoes: x, y, tilt, f = from the front
P = [
 dict(head=(170,92,.5,0), torso="143,126 198,126 192,198 137,196", skirt="136,198 192,200 205,275 120,272", arms=["142,132 95,126 58,130 42,130", "197,130 222,170 240,210 246,223"], legs=["151,268 152,320 152,374", "178,268 178,320 177,374"], shoes=["151,388,0,f", "178,388,0,f"]),
 dict(head=(168,90,1,-8), torso="150,126 196,126 206,196 152,194", skirt="151,197 207,198 213,270 135,270", arms=["154,130 126,88 132,46 136,28", "200,134 221,185 223,226 226,239"], legs=["180,265 181,320 169,374", "166,265 168,320 162,374"], shoes=["168,388,0"]),
 dict(head=(253,153,1,5), torso="226,172 260,192 216,242 174,222", skirt="172,224 216,246 246,300 143,298", arms=["222,180 180,206 158,234 151,247 b", "246,192 305,200 353,184 370,178"], legs=["205,285 240,312 202,372"], shoes=["205,388,0"]),
 dict(head=(280,202,0,42), torso="160,186 238,166 252,206 182,214", skirt="150,196 186,206 213,280 104,268", arms=["222,174 176,168 146,188 138,196 b", "242,192 238,262 231,326 230,346"], legs=["138,262 124,312 121,374", "192,268 226,306 233,374"], shoes=["128,388,0", "243,390,0"]),
 dict(head=(184,104,1,-6), torso="162,130 200,132 182,202 138,194", skirt="136,197 180,206 166,281 103,268", arms=["160,140 124,180 112,214 108,227 b", "194,138 235,132 274,130 291,132"], legs=["148,268 147,320 143,372", "133,266 137,320 138,372"], shoes=["149,387,0"]),
 dict(head=(182,98,0,4), torso="128,128 192,130 178,197 121,196", skirt="118,199 180,199 179,278 110,278", arms=["132,128 80,119 38,115 20,117", "188,130 236,122 274,103 292,93"], legs=["133,272 130,320 128,372", "158,272 155,320 153,372"], shoes=["131,388,0", "163,388,0"]),
 dict(head=(171,118,0,-4), torso="144,148 200,144 170,222 116,218", skirt="113,221 171,225 226,300 90,296", arms=["146,154 114,200 97,246 94,262", "198,148 222,98 206,62 200,49"], legs=["106,288 86,330 61,374", "206,288 226,314 203,374"], shoes=["54,390,0", "204,390,0"]),
 dict(head=(262,212,0,50), torso="136,182 222,166 238,206 172,224", skirt="126,184 168,226 172,283 84,256", arms=["212,174 158,168 124,178 110,181 b", "228,196 266,240 304,276 317,287"], legs=["152,272 166,322 159,374"], shoes=["166,390,0"]),
 dict(head=(175,82,0,-4), torso="150,120 200,120 212,180 158,198", skirt="156,203 218,180 248,266 158,276", arms=["194,124 208,62 219,18 223,2", "154,128 142,164 158,196 -"], legs=["184,266 185,320 184,374", "212,266 211,320 210,374"], shoes=["184,388,0,f", "211,388,0,f"]),
 dict(head=(172,86,.5,0), torso="150,120 206,120 206,190 156,188", skirt="155,191 208,191 213,278 133,275", arms=["150,128 97,131 54,108 38,99", "202,126 226,174 260,207 274,214"], legs=["182,270 181,320 173,374", "166,270 168,320 164,374"], shoes=["172,389,0"]),
 dict(head=(222,98,1,-10), torso="194,132 234,134 212,198 166,192", skirt="165,194 212,201 240,222 222,254 168,246", arms=["200,140 168,182 157,222 150,238"], legs=["206,244 211,295 191,372", "205,230 242,236 168,246"], shoes=["195,387,5", "142,250,118"]),
 dict(head=(226,74,1,-16), torso="208,102 246,104 242,176 198,176", skirt="196,179 244,179 238,268 170,262", arms=["236,108 282,64 312,22 322,8"], legs=["218,262 222,320 215,374", "204,262 208,320 207,374"], shoes=["212,388,12"]),
 dict(head=(253,66,1,-4), torso="216,98 266,98 270,156 220,156", skirt="218,159 273,159 276,246 206,246", arms=["260,108 272,150 268,190 266,204 b", "220,102 172,68 138,40 123,28"], legs=["250,240 256,300 246,350", "236,240 242,300 238,348"], shoes=["244,366,34"]),
 dict(head=(208,86,1,0), torso="180,118 222,120 232,190 180,188", skirt="178,191 236,191 246,280 171,280", arms=["182,122 166,62 162,18 160,2", "220,126 240,178 241,223 244,237"], legs=["212,274 213,320 203,374", "196,274 198,320 196,374"], shoes=["204,389,0"]),
 dict(head=(105,89,.5,0), torso="76,120 126,122 131,190 82,188", skirt="80,191 133,191 140,278 61,278", arms=["78,128 20,127 -28,119 -45,116", "122,128 143,180 150,222 153,236"], legs=["108,272 109,320 101,374", "90,272 92,320 91,374"], shoes=["99,389,0"]),
]
def pts(s): return [tuple(float(v) for v in p.split(",")) for p in s.split() if "," in p]
def curve(p):
    """A soft line through the joints."""
    d = f"M{p[0][0]:g} {p[0][1]:g}"
    for i in range(len(p) - 1):
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; k = .17
        d += f"C{b[0] + (c[0] - a[0]) * k:.1f} {b[1] + (c[1] - a[1]) * k:.1f} {c[0] - (e[0] - b[0]) * k:.1f} {c[1] - (e[1] - b[1]) * k:.1f} {c[0]:g} {c[1]:g}"
    return d
def line(d, c, w, cap="round"): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w:g}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
def poly(s, c, r): return f'<path d="M{"L".join(f"{x:g} {y:g}" for x, y in pts(s))}Z" fill="{c}" stroke="{c}" stroke-width="{r:g}" stroke-linejoin="round"/>'

def hand(w, h):
    import math
    a = math.degrees(math.atan2(h[1] - w[1], h[0] - w[0]))
    return (f'<g transform="translate({h[0]:g} {h[1]:g}) rotate({a:.0f})"><path d="M-9-5.5C-4-8.5 5-8 12-5.5C16-4 16 0 12.500 .6C15 2.500 12 6.500 6 6.500C0 7.500-6 7-9 5.500Z" fill="{INK}"/>'
            f'<path d="M-2-6C0-11 4-13.500 7-12.500C9-11.500 7-8.500 5-6Z" fill="{INK}"/></g>')
def arm(s):
    p = pts(s); e = p[:3]; (x0, y0), (x1, y1) = p[1], p[2]; out = line(curve(e), BG, 26, "butt") + line(curve(e[:3]), INK, 19)
    if len(p) > 3:
        import math
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        out += line(f"M{x1 + ux * 2 - uy * 11:.1f} {y1 + uy * 2 + ux * 11:.1f}L{x1 + ux * 2 + uy * 11:.1f} {y1 + uy * 2 - ux * 11:.1f}", RED, 7, "butt") + hand(p[2], p[3])
    return out
def leg(s): d = curve(pts(s)); return line(d, INK, 21, "butt") + line(d, BG, 15, "butt")
def shoe(s):
    q = s.split(","); x, y, t = map(float, q[:3])
    if len(q) > 3: return f'<g transform="translate({x:g} {y:g})"><path d="M-11 6C-12-4-10-16 0-16C10-16 12-4 11 6Z" fill="{RED}"/><path d="M-12 5H12V8.500C12 10-12 10-12 8.500Z" fill="{INK}"/></g>'
    return (f'<g transform="translate({x:g} {y:g}) rotate({t:g})"><path d="M-19 5C-21-4-19-13-15-16C-10-14-3-14 3-17C7-10 16-6 27-3C33-1 35 2 35 5Z" fill="{RED}"/>'
            f'<path d="M-20 4H35.500C37 7 35 9.500 31 9.500H-15C-19 9.500-20 7-20 4Z" fill="{INK}"/></g>')
def head(x, y, f, t):
    if f == 0:      # from behind: the bob, with its strands
        b = (f'<path d="M-27 22C-29-4-22-27 0-27C22-27 29-4 27 22C18 27-18 27-27 22Z" fill="{RED}"/>' + line("M-13 24C-14 8-12-6-7-15M0 25V4M12 24C13 10 11-4 7-13", BG, 2.5))
    elif f == 1:    # profile
        b = (f'<path d="M-6-10L19-14C21-6 21-2 21 0L26 7C26 9 24 9 22 9.500C23 12 22 13 21.500 14.500C21 19 17 21 10 20L8 32H-12Z" fill="{INK}"/>'
             f'<path d="M21-13C16-26 4-29-6-27C-24-24-28-4-28 24C-20 29-6 28 3 23C1 12 3 2 7-8C12-8 17-10 21-13Z" fill="{RED}"/>' + line("M14-1V3", BG, 3) + line("M-18 20C-19 6-16-6-11-14M-8 22C-9 10-7 0-4-7", BG, 2.5))
    else:           # half turned
        b = (f'<path d="M-15-12H21V6C21 18 13 24 4 24C-6 24-15 16-15 6ZM-4 20H13V34H-4Z" fill="{INK}"/>'
             f'<path d="M-28 25C-30-6-22-28 1-28C22-28 29-8 27 22C25 25 21 25 19 24C21 12 21 2 19-8C10-5-4-5-13-8C-14 4-13 14-10 25C-15 28-23 28-28 25Z" fill="{RED}"/>'
             + line("M0 2V6M13 2V6", BG, 3) + line("M3 14C6 16 10 16 12 13.500", BG, 2) + line("M-20 20C-21 8-20-4-16-12", BG, 2.5))
    return f'<g transform="translate({x:g} {y:g}) rotate({t:g})">{b}</g>'

def figure(i):
    q = P[i]; back = [a for a in q["arms"] if a.endswith(" b")]; front = [a for a in q["arms"] if not a.endswith(" b")]
    return ("".join(map(arm, back)) + "".join(map(leg, q["legs"])) + "".join(map(shoe, q["shoes"])) + poly(q["torso"], BG, 16) + poly(q["skirt"], RED, 4)
            + poly(q["torso"], INK, 12) + "".join(map(arm, front)) + head(*q["head"]))
def extent(i):
    q = P[i]; xs = [x for s in q["arms"] + q["legs"] + [q["skirt"], q["torso"]] for x, _ in pts(s)] + [q["head"][0] - 28, q["head"][0] + 28] + [float(s.split(",")[0]) + d for s in q["shoes"] for d in (-20, 34)]
    return min(xs) - 14, max(xs) + 14

if __name__ == "__main__":
    import sys, fitz
    o, x = "", 0
    for i in range(15):
        a, b = extent(i); c, r = i % 8, i // 8
        if c == 0: x = 0
        o += f'<g transform="translate({x - a:.0f} {r * 440 + 30})">{figure(i)}</g>'; x += b - a + 20
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="2300" height="880"><rect width="2300" height="880"/>{o}</svg>'.replace("var(--rs-red)", "#ff3b2f")
    fitz.open(stream=s.encode(), filetype="svg")[0].get_pixmap().save(sys.argv[1])
