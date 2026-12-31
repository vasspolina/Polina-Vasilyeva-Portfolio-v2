"""The six examples under "New color ratios with more red", drawn instead of cut out of the slides, where they are 850 to 1165 pixels wide.

All in one frame of 1306 x 877, so the rows line up. The two web pages and the phones are live type over vectors; the bottle, the Beyond
poster and the store wall are vector files. Measures are those of the slide's pictures. The photographs the slide only has small stand in
as close ones from verizon.com (color-sky, plan-get, plan-do.webp); plan-play.webp is the slide's own silhouette.

    python3 verizon_color.py [VerizonNHGDS-BoldItalic.otf]     # writes bottle.svg (with the font), beyond.svg and love.svg
"""
import html as _h, math, os, sys
from verizon_packs import adv
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/verizon/guide")
W, H, RED = 1306, 877, "#e00"
CK = "M0 283H88L176 472 396 0H484L220 567H132Z"
n = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
def ck(x, y, h, c=RED): return f'<path transform="translate({n(x)} {n(y)}) scale({h/567:.4f})" fill="{c}" d="{CK}"/>'
def t(x, y, w, s, c="#000", b=400, a="", ref=None):
    """A line of type set to the width it has on the slide (ref: the words that width was measured on)."""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{w/adv(ref or s.replace("|", ""), b):.2f}" font-weight="{b}" fill="{c}"{a}>{s if "<" in s else _h.escape(s)}</text>'
def frame(label, body, bg): return f'<svg class="vg-live" viewBox="0 0 {W} {H}" role="img" aria-label="{_h.escape(label)}"><rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>'
def pic(src, x, y, w, h, x_=""): return f'<image href="{src}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" preserveAspectRatio="xMidYMid slice"{x_}/>'

def dark(g, ver):
    k = 1306/1218; X = lambda x: (x-43)*k; Y = lambda y: (y-42)*k; up = lambda y: (y-70)*k
    nav = "".join(t(X(x), Y(88), w*k, s, "#fff", b) for x, w, s, b in ((565, 34, "Shop", 700), (613.5, 80, "Why Verizon", 700), (708, 53, "Support", 700), (1127, 42, "Sign In", 400)))
    ico = (f'<g fill="none" stroke="#fff" stroke-width="1.4"><circle cx="{n(X(1197.5))}" cy="{n(Y(79))}" r="6.6"/><path d="M{n(X(1202))} {n(Y(84))}L{n(X(1207))} {n(Y(89))}M{n(X(1232.5))} {n(Y(77.5))}H{n(X(1244.5))}V{n(Y(89))}H{n(X(1232.5))}ZM{n(X(1235.5))} {n(Y(77.5))}V{n(Y(75))}a3.2 3.2 0 0 1 6.4 0V{n(Y(77.5))}"/></g>')
    big = 959*k/adv("It’s here. 5G Nationwide,", 700)
    hd = f'<text font-weight="700" font-size="{big:.2f}" fill="#fff"><tspan x="{n(X(137))}" y="{n(up(645))}" fill="{RED}">It’s here.</tspan> 5G Nationwide,<tspan x="{n(X(137))}" y="{n(up(733))}">in 1,800+ cities.</tspan></text>'
    sm = 777*k/adv("Phasellus at felis condim entum, cursus urna sit amet, vestib ulum lectus. Nullam ut", 400)
    p = "".join(f'<text x="{n(X(133))}" y="{n(up(806+i*28.4))}" font-size="{sm:.2f}" fill="#fff">{s}</text>' for i, s in enumerate(("Phasellus at felis condim entum, cursus urna sit amet, vestib ulum lectus. Nullam ut", "dolor vitae neque tincidunt ultricies ut a metus. Etiam sit amet placerat ligula.", "Aliquam non finibus eros, at aliquam leo. Mae cenas at lectus sagittis.")))
    return frame("Dark web page: It’s here. 5G Nationwide, in 1,800+ cities, under a black and white photograph of two people on a ferry before the skyline", ck(X(61), Y(64), 36*k)+nav+ico+pic(f"{g}color-sky.webp?v={ver}", 0, Y(119), W, 341*k)+hd+p, "#000")

def light(g, ver):
    k = 1306/1658; X = lambda x: (x-25)*k; Y = lambda y: (y-22)*k; D = lambda y: (y+30)*k
    o = ck(X(61), Y(57), 54*k)+f'<path d="M{n(X(1613))} {n(Y(70))}H{n(X(1648))}M{n(X(1613))} {n(Y(83))}H{n(X(1648))}M{n(X(1613))} {n(Y(96))}H{n(X(1648))}" stroke="#000" stroke-width="1.6"/>'
    q = 392*k/adv("What kind of plan are you", 400)
    o += f'<text font-size="{q:.2f}"><tspan x="{n(X(1104))}" y="{n(D(187))}">What kind of </tspan><tspan fill="{RED}">plan</tspan> are you<tspan x="{n(X(1104))}" y="{n(D(228))}">looking for?</tspan></text>'
    z = 198*k/adv("Unlimited", 400); wd, ht = 482*k, 650*k
    for i, (f, a, x, dy) in enumerate((("plan-get", "Get More", 121.5, 0), ("plan-do", "Do More", 612.5, 0), ("plan-play", "Play More", 1103.5, -89))):
        cut = ""
        if i == 2:
            o += f'<clipPath id="vg-cut"><path d="M{n(X(x))} {n(D(280))}h{n(wd)}V{n(D(768))}L{n(X(1506))} {n(D(930))}H{n(X(x))}Z"/></clipPath>'; cut = ' clip-path="url(#vg-cut)"'
        o += pic(f"{g}{f}.webp?v={ver}", X(x), D(280), wd, ht, cut)
        o += "".join(f'<text x="{n(X(x+53))}" y="{n(D(y+dy))}" font-size="{z:.2f}" fill="#fff">{s}</text>' for s, y in ((a, 815), ("Unlimited", 867)))
    m = 88*k/adv("$45", 400); o += f'<text x="{n(X(1440))}" y="{n(D(726))}" font-size="{m:.2f}" fill="#fff">$45<tspan font-size="{m*.3:.2f}" dy="{-m*.42:.2f}">/mo</tspan></text>'
    o += f'<rect x="{n(X(1156))}" y="{n(D(819))}" width="{n(147*k)}" height="{n(38*k)}" rx="{n(19*k)}" fill="none" stroke="#fff"/>'+t(X(1229.5), D(843), 43*k, "Select", "#fff", 700, ' text-anchor="middle"')
    return frame("White web page: What kind of plan are you looking for? Two black and white portraits and a silhouette on red with a sliced corner", o+f'<path d="M.5 .5H{W-.5}V{H-.5}H.5Z" fill="none" stroke="#e6e7e7"/>', "#fff")

def phones():
    def bar(x, c="#000", o=1): return (f'<g fill="{c}" opacity="{o}">'+t(x+37, 88, 27, "9:41", c, 700)+f'<path d="M{x+283} 88v-3h2.500v3zM{x+287} 88v-5h2.500v5zM{x+291} 88v-7h2.500v7zM{x+295} 88v-9h2.500v9z"/>'
        f'<path d="M{x+303} 81.500q7-6 14 0l-1.800 2q-5.200-4.400-10.400 0zM{x+306.500} 85q3.500-3 7 0l-3.500 3.600z"/><rect x="{x+322}" y="79" width="17" height="9" rx="2.500"/><rect x="{x+340}" y="82" width="1.500" height="3" rx=".7"/></g>')
    def star(x, c):
        r = "".join(f'<path transform="rotate({a})" d="M-7.500 -24L0 -8L7.500 -24"/>' for a in range(0, 360, 60))
        return f'<g transform="translate({x} 778)" fill="none" stroke="{c}"><circle r="38.500" stroke-width="1.500"/><g stroke-width="3.400">{r}</g></g>'
    cl = lambda i, x, w, h: f'<clipPath id="vg-p{i}"><rect x="{x}" y="63" width="{w}" height="{h}" rx="42"/></clipPath>'
    hi = lambda x, c: "".join(t(x, y, 272, s, c, 400, ref="Hi Zara, how") for y, s in ((304, "Hi Zara, how"), (367, "can I help?")))
    one = (f'<rect x="31" y="63" width="368" height="797" fill="#fff"/>'+bar(31, "#777")+t(49, 134, 87, "My Verizon", "#444", 700)+t(323, 133, 24, "Chat", "#888", 700)+'<path d="M358 135l1-5 11-11 4 4-11 11z" fill="#555"/><path d="M356 138.500h18" stroke="#e00" stroke-width="2"/>'
           +t(77, 190, 74, "iPhone 12", "#555", 700)+'<circle cx="343" cy="184" r="14" fill="none" stroke="#ddd"/><path d="M338 186l5-5 5 5" fill="none" stroke="#777" stroke-width="1.500"/>'
           +t(77, 245, 78, "Customize Plan", "#555", 700)+ck(161, 235, 11, "#f58")+t(314, 245, 40, "View all", "#555", 700)+'<path fill="#f3dede" d="M31 286h20v222H31zM379 286h20v222h-20z"/><rect x="70" y="286" width="290" height="222" rx="8" fill="#f77f7f"/>'
           +t(86, 311, 59, "Get More", "#fff", 700)+t(86, 325, 59, "Unlimited", "#fff", 700)+t(263, 318, 62, "Current Plan", "#fff", 700)+t(85, 489, 116, "$65", "#fff", 700)+t(209, 487, 43, "/month", "#fff")
           +"".join(t(77, y, 277, s, "#6a6a6a", 700, ref="for Movie Buffs and") for y, s in ((558, "The perfect plan"), (589, "for Movie Buffs and"), (620, "Gamers like you.")))
           +"".join(f'<circle cx="80" cy="{y-5}" r="2" fill="#6a6a6a"/>'+t(89, y, 129, s, "#6a6a6a", 700, ref="5G Total Access") for y, s in ((694, "5G Total Access"), (721, "Premium Network"), (747, "5G Ultra Wideband"), (774, "Free TV Streaming")))
           +f'<circle cx="336" cy="791" r="140" fill="{RED}"/>'+ck(321, 775, 32, "#fff"))
    two = f'<rect x="467" y="63" width="362" height="783" fill="#fff"/>'+bar(467, "#888")+t(485, 133, 84, "My Verizon", "#bbb", 700)+f'<circle cx="766" cy="838" r="700" fill="{RED}"/>'
    three = f'<rect x="891" y="63" width="361" height="783" fill="{RED}"/>'+bar(891, "#fff")+ck(908, 188, 48, "#fff")+hi(908, "#fff")+t(1071.5, 717, 88, "Hold to speak", "#a00", 400, ' text-anchor="middle"')+star(1071.5, "#a00")
    four = (f'<rect x="1315" y="63" width="361" height="783" fill="#fff"/>'+bar(1315)+t(1332, 133, 39, "Chat", "#000", 700)+'<path d="M1634 117l21 21M1655 117l-21 21" stroke="#000" stroke-width="1.500"/><path d="M1315 154H1676" stroke="#e4e4e4"/>'+ck(1333, 188, 48)+hi(1332, "#222")
            +'<rect x="1391" y="424" width="265" height="50" rx="8" fill="#f1f1f1"/>'+t(1404, 456, 237, "Can I use 5G on my phone?", "#222")+"".join(t(1332, y, 252, s, "#222", 400, ref="Ultra Wideband network with") for y, s in ((532, "Yes! You can access our 5G"), (559, "Ultra Wideband network with"), (587, "your iPhone 12.")))
            +t(1495, 717, 100, "Hold to speak", "#888", 400, ' text-anchor="middle"')+star(1495, "#999"))
    k = .728; body = cl(1, 31, 368, 797)+cl(2, 467, 362, 783)+cl(3, 891, 361, 783)+cl(4, 1315, 361, 783)+"".join(f'<g clip-path="url(#vg-p{i})">{s}</g>' for i, s in enumerate((one, two, three, four), 1))
    return frame("Four phone screens: a red circle grows from the checkmark until the screen is red, then turns into a chat, Hi Zara, how can I help?", f'<g transform="translate({n(W/2-853.5*k)} {n(H/2-461.5*k)}) scale({k})">{body}</g>', "#000")

# ---------- files ----------
def outline(ft, text, base_len):
    """Letters of an italic as one path, as long as measured; returns it with its size."""
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    gs, cm = ft.getGlyphSet(), ft.getBestCmap(); L, track = [], base_len[1]
    def draw(pen, k=1, x=0):
        for c in text: gs[cm[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, 0))); x += (gs[cm[ord(c)]].width+track)*k
    b = BoundsPen(gs); draw(b); k = base_len[0]/(b.bounds[2]-b.bounds[0]); p = SVGPathPen(gs, n); draw(p, k, -b.bounds[0]*k); return p.getCommands(), k*(b.bounds[3]-b.bounds[1])
def save(name, vb, body): open(os.path.join(OUT, name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>'); print(name)

def bottle(font):
    from fontTools.ttLib import TTFont
    ft = TTFont(font); a, h1 = outline(ft, "LEAD", (292, 62)); b, h2 = outline(ft, "FORWARD", (533, 40)); print("heights", h1, h2, "measured 75 and 78")
    side = "M530 268C530 274 527 278 518 283C468 306 420 330 420 392V1150Q420 1172 442 1174Q596 1180 751 1174Q773 1172 773 1150V392C773 330 725 306 675 283C667 278 665 274 665 268Z"
    neck = "M517 191.5H677L676 206Q668 214 668 228V268H527V228Q527 214 519 206Z"
    cap = "M519 180L540 66Q542 56 553 55.500Q596 54 640 55.500Q651 56 653 66L673 180Z"
    grad = lambda i, s: f'<linearGradient id="{i}">'+"".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in s)+'</linearGradient>'
    body = ('<defs>'+grad("a", ((0, "#0a0a0a"), (.03, "#2b2b2b"), (.1, "#474747"), (.2, "#2e2e2e"), (.27, "#050505"), (.7, "#000"), (.8, "#2a2a2a"), (.88, "#454545"), (.95, "#2c2c2c"), (1, "#0a0a0a")))+grad("c", ((0, "#0a0a0a"), (.14, "#3a3a3a"), (.3, "#080808"), (.75, "#050505"), (.88, "#383838"), (1, "#0a0a0a")))+grad("r", ((0, "#7d1c10"), (.15, "#d4461a"), (.85, "#d4461a"), (1, "#7d1c10")))
            +'<linearGradient id="v" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".07" stop-color="#000" stop-opacity=".85"/><stop offset=".2" stop-color="#000" stop-opacity="0"/></linearGradient><radialGradient id="s"><stop offset="0" stop-opacity=".32"/><stop offset="1" stop-opacity="0"/></radialGradient></defs>'
            +'<ellipse cx="596" cy="1174" rx="222" ry="8" fill="url(#s)"/>'+f'<path fill="url(#a)" d="{side}"/><path fill="url(#v)" d="{side}"/><path fill="url(#c)" d="{neck}"/><path d="M518 203Q597 209 676 203" fill="none" stroke="#4a4a4a" stroke-width="1.500"/>'
            +f'<path fill="url(#r)" d="M519 178H673V192H519Z"/><path fill="url(#c)" fill-rule="evenodd" d="{cap}M553 116.500a43 39 0 1 0 86 0a43 39 0 1 0 -86 0Z"/><path d="M553 116.500a43 39 0 1 0 86 0a43 39 0 1 0 -86 0Z" fill="none" stroke="#3c3c3c" stroke-width="1.500"/>'
            +f'<g transform="translate(628 1155) rotate(-90)"><path fill="#fff" d="{a}"/></g><g transform="translate(629 868) rotate(-90)"><path fill="{RED}" d="{b}"/></g>')
    h = 1270; w = h*W/H; save("bottle.svg", f"{596.5-w/2:.1f} -20 {w:.1f} {h}", body)

def beyond():
    from verizon_tee import words
    u, X, Y, K = 23.5, 155, 281, "#000"; o = {}
    c = lambda i: (i+.5)*u                                   # the middle of band i
    def ring(horizontal, flip, cx, cy, far, rows, mid):      # nested bands that turn round one end, and the bar in their middle
        d = ""
        for i in rows:
            r = (mid-i)*u
            if horizontal: d += f"M{n(far)} {n(cy-r)}H{n(cx)}A{n(r)} {n(r)} 0 0 {0 if flip else 1} {n(cx)} {n(cy+r)}H{n(far)}"
            else: d += f"M{n(cx-r)} {n(far)}V{n(cy)}A{n(r)} {n(r)} 0 0 {0 if flip else 1} {n(cx+r)} {n(cy)}V{n(far)}"
        e = f"M{n(far)} {n(cy)}H{n(cx)}" if horizontal else f"M{n(cx)} {n(far)}V{n(cy)}"
        return d+e, f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(u/2)}"/>'
    def put(col, x, y, bars, *rings):
        s = bars+"".join(r[0] for r in rings); e = "".join(r[1] for r in rings); T = f'transform="translate({n(X+x*u)} {n(Y+y*u)})"'
        return f'<g {T} fill="none" stroke="{col}" stroke-width="{u}"><path d="{s}"/>'+(f'<g fill="{col}" stroke="none">{e}</g>' if e else "")+"</g>"
    S = 17*u; stem = lambda x: f"M{n(x)} 0V{n(S)}"; flat = lambda y: f"M0 {n(y)}H{n(S)}"
    white = lambda x, y, d: f'<path transform="translate({n(X+x*u)} {n(Y+y*u)})" fill="#fff" d="{d}"/>'
    cxB = 12.5*u
    B = put(K, 0, 0, stem(c(0)), ring(1, 0, cxB, c(4), u, (0, 2), 4), ring(1, 0, cxB, c(12), u, (8, 10), 12))
    E = put(RED, 16, 0, stem(c(16)), ring(1, 1, S-cxB, c(4), 16*u, (0, 2), 4), ring(1, 1, S-cxB, c(12), 16*u, (8, 10), 12))
    Yy = (put(RED, 0, 16, "".join(f"M{n(c(i))} {n(10.5*u)}V{n(S)}" for i in (4, 6, 8, 10, 12))) + white(0, 16, f"M0 0H{n(S)}V{n(4.5*u)}A{n(8.5*u)} {n(8.5*u)} 0 0 1 0 {n(4.5*u)}Z") + put(RED, 0, 16, flat(c(0)), ring(0, 1, c(8), 4.5*u, 0, (0, 2, 4, 6), 8)))
    O = f'<g transform="translate({n(X+24.5*u)} {n(Y+24.5*u)})"><circle r="{n(8.5*u)}" fill="#fff"/><g fill="none" stroke="#000" stroke-width="{u}">'+"".join(f'<circle r="{n(r*u)}"/>' for r in (8, 6, 4, 2))+f'</g><circle r="{n(u/2)}"/></g>'
    Dd = white(16, 32, f"M0 0H{n(8.5*u)}A{n(8.5*u)} {n(8.5*u)} 0 0 1 {n(8.5*u)} {n(S)}H0Z") + put(RED, 16, 32, stem(c(0)), ring(1, 0, 8.5*u, c(8), u, (0, 2, 4, 6), 8))
    N = white(0, 32, f"M0 {n(S)}V{n(8.5*u)}A{n(8.5*u)} {n(8.5*u)} 0 0 1 {n(S)} {n(8.5*u)}V{n(S)}Z") + put(K, 0, 32, flat(c(16)), ring(0, 0, c(8), 8.5*u, 16*u, (0, 2, 4, 6), 8))
    blk = lambda *a: words(*a).replace("#fff", "#000")
    tx = blk("Verizon", X, 1491, 116)+blk("Beyond Award", X, 1522, 224)+blk("2021", X, 1553, 78)+blk("Presented to", 555, 1491, 199)+blk("Chris Guerrero", 555, 1522, 229)
    fr = ('<defs><linearGradient id="f" x2="0" y2="1"><stop offset="0" stop-color="#fbfbfb"/><stop offset="1" stop-color="#fff"/></linearGradient><filter id="b" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="16"/></filter></defs>'
          '<rect x="-900" y="-400" width="3000" height="2600" fill="#fff"/><path d="M-900 1677H2000" stroke="#dcdcdc" stroke-width="2.500"/><path d="M200 1690L60 2100M543 1690V2100M886 1690L1026 2100M-160 1690L-460 2100M1246 1690L1546 2100" stroke="#e4e4e4" stroke-width="2"/>'
          '<rect x="34" y="176" width="1030" height="1520" fill="#000" opacity=".26" filter="url(#b)"/><rect x="25" y="156" width="1036" height="1538" fill="#6b6d70"/><path d="M25 156H1061L1025 192H61Z" fill="#7b7d80"/><path d="M25 1694H1061L1025 1658H61Z" fill="#5c5e61"/><rect x="61" y="192" width="964" height="1466" fill="#fff"/><path d="M61 192H1025V200H69V1658H61Z" fill="#000" opacity=".12"/>')
    s = 877/1869*1; w = 1306/s; save("beyond.svg", f"{543-w/2:.1f} 0 {w:.1f} 1869", fr+Yy+B+E+O+Dd+N+tx)

def love():
    """The wall straight on, so that nothing is foreshortened."""
    U, T, B, R = 240, 190, 622, 1256; L = 473; xs = [R-U, R-2*U, R-2*U-L, R-3*U-L, R-4*U-L]
    phone = lambda cx, cy, h: (f'<g transform="translate({n(cx-h*.245)} {n(cy-h/2)}) scale({h/200:.4f})"><rect width="98" height="200" rx="15" fill="#8f1420"/><rect x="1.500" y="1.500" width="95" height="197" rx="14" fill="#150507"/><g clip-path="url(#p)"><rect x="5" y="5" width="88" height="190" fill="url(#w)"/><circle cx="34" cy="92" r="66" fill="#f0625a" opacity=".75"/><circle cx="40" cy="98" r="46" fill="#d8328a" opacity=".6"/><circle cx="52" cy="104" r="27" fill="#ff8a5c" opacity=".85"/></g><path d="M27 4H71V9Q71 14 65 14H33Q27 14 27 9Z" fill="#150507"/></g>')
    def heart(cx):
        w, y = 166, 402; r = 42.5; X0, X1, top = cx-w/2+r, cx+w/2-r, 318+r; q = 27; yb = 318+176-q
        def tan(ax, s):                                      # where the straight side leaves the lobe and meets the round foot
            dx, dy = cx-ax, yb-top; d = math.hypot(dx, dy); a = math.atan2(dy, dx)+s*math.acos((r-q)/d); return ax+r*math.cos(a), top+r*math.sin(a), cx+q*math.cos(a), yb+q*math.sin(a)
        l, k = tan(X0, 1), tan(X1, -1)
        from verizon_tee import words
        return (f'<path fill="#fff" d="M{n(l[0])} {n(l[1])}A{r} {r} 0 1 1 {n(cx)} {n(top-math.sqrt(max(0, r*r-(cx-X0)**2)))}A{r} {r} 0 1 1 {n(k[0])} {n(k[1])}L{n(k[2])} {n(k[3])}A{q} {q} 0 0 1 {n(l[2])} {n(l[3])}Z"/>'
                + phone(cx, y, 104) + words("iPhone 12", cx-18, 468, 36).replace("#fff", RED))
    x0 = xs[2]; f = L/420; lx = lambda v: x0+(v-703)*f; a, b = 362, 450
    letters = (f'M{n(lx(735))} {a}V{b-6}H{n(lx(790))}', f'M{n(lx(1085))} {a+6}H{n(lx(1027))}V{b-6}H{n(lx(1085))}M{n(lx(1027))} {(a+b)/2}H{n(lx(1082))}')
    ox, oy = lx(847), (a+b)/2; mk = f'translate({n(lx(924))} {a}) scale({88/567:.4f})'
    cloud = (f'<g fill="#fff" stroke="#fff" stroke-linejoin="round" stroke-linecap="round"><path d="M{n(lx(735))} {a}V{b}H{n(lx(790))}M{n(lx(1027))} {a}H{n(lx(1085))}V{b}H{n(lx(1027))}Z" stroke-width="66"/><circle cx="{n(ox)}" cy="{oy}" r="42" stroke-width="60"/><path transform="{mk}" d="{CK}" stroke-width="{60*567/88:.0f}"/></g>')
    red = f'<g fill="none" stroke="{RED}" stroke-width="12"><path d="{"".join(letters)}"/><circle cx="{n(ox)}" cy="{oy}" r="39"/></g><path transform="{mk}" fill="{RED}" d="{CK}"/>'
    wall = (f'<rect width="{W}" height="{H}" fill="#eceae8"/><rect width="{W}" height="96" fill="#f6f4f2"/><path d="M0 96H{W}V104H0Z" fill="#fff"/><path d="M0 104H{W}V110H0Z" fill="#d3d0cd"/>'
            f'<rect x="-20" y="152" width="1316" height="520" fill="#cfd0d1"/><rect x="-20" y="168" width="1296" height="474" fill="#fff"/><rect x="-20" y="{T}" width="{R+20}" height="{B-T}" fill="{RED}"/>'
            f'<path d="{"".join(f"M{x} {T}V{B}" for x in xs[:4])}" stroke="#a80000" stroke-width="1.500"/>')
    floor = (f'<rect y="672" width="{W}" height="205" fill="url(#fl)"/><rect y="672" width="{R}" height="150" fill="url(#rf)"/>')
    wood = lambda x, y, w, h, c="#cdb591": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
    table = (wood(232, 560, 786, 12, "#e2cfb0")+wood(232, 572, 786, 40)+wood(232, 612, 34, 190, "#bfa57f")+wood(984, 612, 34, 190, "#bfa57f")
             +"".join(f'<path d="M{x} 552h62l4 8h-70z" fill="#d9dadb"/><rect x="{x+8}" y="547" width="20" height="5" rx="1.500" fill="#222"/><rect x="{x+34}" y="547" width="20" height="5" rx="1.500" fill="#8f1420"/>' for x in range(256, 960, 98))+'<ellipse cx="625" cy="806" rx="420" ry="7" fill="#000" opacity=".12"/>')
    defs = ('<defs><clipPath id="p"><rect x="5" y="5" width="88" height="190" rx="11"/></clipPath><linearGradient id="w" x2=".4" y2="1"><stop offset="0" stop-color="#ff9a6b"/><stop offset=".5" stop-color="#e23a5e"/><stop offset="1" stop-color="#a5122f"/></linearGradient>'
            '<linearGradient id="fl" x2="0" y2="1"><stop offset="0" stop-color="#a9a9ab"/><stop offset="1" stop-color="#8b8b8e"/></linearGradient><linearGradient id="rf" x2="0" y2="1"><stop offset="0" stop-color="#e00" stop-opacity=".42"/><stop offset="1" stop-color="#e00" stop-opacity="0"/></linearGradient></defs>')
    save("love.svg", f"0 0 {W} {H}", defs+wall+"".join(heart(x+U/2) for i, x in enumerate(xs) if i != 2)+cloud+red+floor+table)

if __name__ == "__main__":
    if len(sys.argv) > 1: bottle(sys.argv[1])
    beyond(); love()
