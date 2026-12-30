"""Verizon retail prints and digital pieces, live: the two sections between the Ultra campaign and the design guidelines.

Every sheet is drawn in the pixels of its original artwork (named beside it, in assets/verizon) and set in Verizon NHG, so type stays
sharp at any size. Words are the prints' own. White sheets lie on gray, black ones on white. Left out: the plan strip's
legal lines, too small to read at any size here, and the iPhone wall's, which belong to another offer (the Disney Bundle).
Prints that repeat another piece are not here: the Ultra walls are in verizon_ultra.py, the logo in verizon_guide.py.

    import verizon_print; verizon_print.html("../", VER); verizon_print.digital("../", VER)
"""
import html as _h, math, os
from verizon_type import kept
from fontTools.ttLib import TTFont
import verizon_guide as vg, verizon_front, verizon_gaming, verizon_lockers_axo
esc = _h.escape
HERE = os.path.dirname(os.path.abspath(__file__))
_f = {}
def fit(text, width, bold=False):
    """The size at which a line runs to the width measured on the artwork."""
    f = _f.setdefault(bold, TTFont(os.path.join(HERE, f"fonts/VerizonNHGDS-{'Bold' if bold else 'Regular'}.woff2")))
    cm, hm = f.getBestCmap(), f["hmtx"]
    return round(width * f["head"].unitsPerEm / sum(hm[cm[ord(c)]][0] for c in text), 1)

def T(x, y, size, lines, bold=False, lead=1.0, fill="", more=""):
    return "".join(f'<text x="{x}" y="{y + i*size*lead:.1f}" font-size="{size}"{" class=b" if bold else ""}{f" fill={chr(34)}{fill}{chr(34)}" if fill else ""} {more}>{esc(t)}</text>' for i, t in enumerate(lines.split("|")))
def rule(x0, x1, y, w=4): return f'<path d="M{x0} {y}H{x1}" stroke="currentColor" stroke-width="{w}"/>'
def sheet(w, h, label, inner, cls=""): return f'<svg class="vp-sheet {cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{inner}</svg>'
def logo(word="#fff", mark="#fff"):
    o = vg.OL["logo"]; W, H, s = o["w"] + 290.3, o["h"] + 49.8, 292 / 484
    return (f'<svg class="vp-logo" viewBox="0 0 {W} {H}" role="img" aria-label="Verizon"><path transform="translate(0 49.8)" fill="{word}" fill-rule="evenodd" d="{o["d"]}"/>'
            f'<path transform="translate({o["w"] - 1.7} 0) scale({s:.4f})" fill="{mark}" d="{vg.LCK}"/></svg>')
def fig(inner, cap, cls=""): return f'<figure class="vp-fig {cls}">{inner}<figcaption>{esc(cap)}</figcaption></figure>'
def slide(inner, label): return f'<div class="vp-slide" tabindex="0" role="group" aria-label="{esc(label)}, scroll sideways">{inner}</div>'

def price_sheet():  # i001, 2400 x 3106
    o = T(178, 331, 196, "Stretch your data, not|your budget.", True, .954)
    for y, p in ((1076, "$60"), (1492, "$80"), (1911, "$100")):
        o += rule(192, 2208, y) + T(183, y + 171, 196, p, True) + T(1227, y + 82, 70.5, "Per month.|Includes", True, .96)
    b = lambda t: f'<tspan class="b">{t}</tspan>'
    legal = ["Access to our high-speed 5G Ultra Wideband, with massive capacity and ultra low lag, giving you our ultimate in performance. Includes 5G Ultra Wideband mobile",
             "hotspot and 4K UHD streaming on capable devices. " + b("5G Ultra Wideband available only in parts of select cities;") + " requires a 5G Ultra Wideband-capable device inside the",
             "5G Ultra Wideband coverage area. Downloads over 5G Ultra Wideband. Depending on location, uploads over 5G Ultra Wideband or 4G LTE. " + b("5G Nationwide available in"),
             b("2,700+ cities. 5G Nationwide access requires a 5G Nationwide-capable device.") + " © 2021 Verizon. NRPP5GNN8X110121"]
    o += "".join(f'<text x="189" y="{2799 + i*37}" font-size="27">{t}</text>' for i, t in enumerate(legal))
    return sheet(2400, 3106, "Stretch your data, not your budget. $60, $80 and $100 per month.", o)

def plans_sheet(r):  # drop65, 3600 x 4582; its positions were read at 1600 wide, the lower half from the middle of the sheet
    k, low = 2.25, 2291
    X, E = [128, 464.500, 800, 1136], [439, 776, 1111, 1447]
    o = T(262, 567, 388, "Unlimited plans", True)
    names = [("5G Get|More", "Fully loaded,|plus music."), ("5G Play|More", "For all your|entertainment needs."), ("5G Do|More", "Staying mobile|around the world."), ("5G|Start", "Just the|basics.")]
    for i, (a, b) in enumerate(names):
        x = X[i] * k
        o += rule(x, E[i]*k, 850, 8) + T(x - 5, 1017, 158, a, True, .968) + T(x - 2, 1271, 66.6, b, lead=.98)
        o += rule(x, E[i]*k, low + 447*k, 8) + T(x - 3, low + 522*k, 157, ("$90", "$80", "$80", "$70")[i], True) + T(x - 2, low + 566*k, 66.6, "per line per mo.")
    def pill(a, b, y, text, base=0, h=44, fill="#e6e6e8", ink=""):
        x = (X[a] - 11.500) * k; n = text.count("|") + 1
        return (f'<rect x="{x:.0f}" y="{base + y*k:.0f}" width="{E[b]*k - x:.0f}" height="{h*k:.0f}" rx="{(22 if n == 1 else 17)*k:.0f}" fill="{fill}"/>'
                + T(round(X[a]*k - 2), base + (y + 32)*k, 66.6, text, lead=.98, fill=ink))
    o += T(286, 1492, 66.6, "Plan perks") + pill(0, 1, 673, "Disney+, Hulu, ESPN+") + pill(2, 3, 673, "Disney+ for 6 mos") + pill(0, 1, 728, "Apple Arcade or Google Play Pass") + pill(2, 3, 728, "Apple Arcade or Google Play Pass for 6 mos")
    o += pill(0, 0, 782, "Apple Music") + pill(1, 3, 782, "Apple Music for 6 mos")
    for c in (0, 2): o += pill(c, c, 836, "TravelPass") + pill(c, c, 890, "50% off|connected devices", h=76) + pill(c, c, 977, "600GB cloud storage")
    o += T(286, 1073*k, 66.6, "5G total access") + pill(0, 3, 66, "5G Nationwide", low) + pill(0, 2, 120, "5G Ultra Wideband", low, fill="url(#vp-uw)", ink="#fff")
    o += pill(0, 0, 174, "Unlimited premium|network access", low, 76) + pill(1, 2, 174, "50GB premium network access,|then unlimited data", low, 76) + pill(3, 3, 174, "Unlimited data", low)
    o += pill(0, 0, 261, "50GB hotspot data", low) + pill(1, 2, 261, "25GB hotspot data", low) + T(286, low + 348*k, 66.6, "Home internet") + pill(0, 3, 359, "50% off Verizon Home internet where available.", low, fill="#000", ink="#fff")
    o += f'<image href="{r}assets/verizon/print/label.webp" x="286" y="{low + 826*k:.0f}" width="704" height="140"/>'
    o += T(1799, low + 834*k, 27.3, "Unlimited 4G LTE: In times of congestion, your data may be temporarily slower than other traffic (only after 50 GB/mo on Play|More Unlimited, Do More Unlimited and Get More Unlimited plans). Domestic data roaming at 2G speeds. 5G Ultra Wideband|"
           "available only in parts of select cities. 5G Ultra Wideband access requires a 5G-capable device inside the 5G UW coverage area.|5G Nationwide available in 2,700+ cities. 5G Nationwide access requires a 5G Nationwide–capable device. Just Kids requires|"
           "1 line on Unlimited. Third-party entertainment availability varies by Unlimited plan. © 2021 Disney and its related entities. © 2021", lead=1.2)
    uw = '<defs><linearGradient id="vp-uw"><stop stop-color="#a02a80"/><stop offset=".16" stop-color="#d42c5e"/><stop offset=".38" stop-color="#f4283a"/><stop offset=".55" stop-color="#bd1e6e"/><stop offset=".7" stop-color="#dc2b2c"/><stop offset="1" stop-color="#f81c24"/></linearGradient></defs>'
    return sheet(3600, 4582, "Unlimited plans: 5G Get More $90, 5G Play More $80, 5G Do More $80, 5G Start $70 per line per month, with what each one includes", uw + o)

def iphone_wall(r):  # i011, 3600 x 1050; the phone and Apple's own lettering are the picture
    return sheet(3600, 1050, "Better gets better. New iPhone 13 Pro on Verizon 5G Ultra Wideband.",
        f'<image href="{r}assets/verizon/print/iphone.webp" x="2030" y="320" width="1570" height="560"/>' + T(71, 176, 132, "Better|gets better.", True, .97) + T(77, 510, 66.3, "New iPhone 13 Pro|on Verizon 5G Ultra Wideband.", True, .96), "is-wide")

def prepaid():  # drop01, 3600 x 285, as its two faces of 1800: the name, and the prices behind it
    o = T(53, 199, 196.500, "Verizon Prepaid", True) + T(26, 257, 10, "Most reliable based on rankings from the RootMetrics® U.S. National RootScore® Report 2H 2020 of 3 mobile networks. Results may vary. Award is not endorsement.", True)
    cols = [(2381, "5 GB|15 GB|Unlimited", ""), (2671, "$40|$50|$65", "/mo to start"), (2962, "$30|$40|$55", "/mo after 3 months"), (3252, "$25|$30|$40", "/mo after 9 months")]
    for x, v, s in cols:
        o += rule(x, x + 273, 45, 2) + "".join(f'<text class="b" x="{x - 1}" y="{y}" font-size="49">{t}{f"<tspan font-size={chr(34)}14.200{chr(34)} dx={chr(34)}2{chr(34)}>{s}</tspan>" if s else ""}</text>' for t, y in zip(v.split("|"), (95, 157, 221)))
    face = lambda x, label: sheet(1800, 285, label, o, "is-black").replace('viewBox="0 0', f'viewBox="{x} 0')
    return face(0, "Verizon Prepaid") + face(1800, "5 GB, 15 GB and Unlimited, priced to start, after 3 months and after 9 months")
def plans_head():  # drop02
    return sheet(3600, 285, "Unlimited plans. Our best premium Unlimited plans ever", T(46, 199, 196, "Unlimited plans", True) + T(2959, 91, 49, "Our best premium|Unlimited plans ever", True, .96), "is-black")
def plans_tiers():  # drop03
    na, home = "5G Nationwide|5G Ultra Wideband|Unlimited premium network access|", "|50% off 5G Home or LTE Home internet|    where available|"
    P = [(56, 348, 639, 893, "5G Get|More", "Fully loaded, plus music.", na + "50GB hotspot data" + home + "Disney+, Hulu, and ESPN+|Apple Arcade or Google Play Pass|Apple Music|Travel pass|50% off connected device plans", "$55"),
         (928, 1218, 1510, 1766, "5G Play|More", "For all your entertainment needs.", na + "25GB hotspot data" + home + "Disney+, Hulu, and ESPN+|Apple Arcade or Google Play Pass|Apple Music for 6 mos", "$45"),
         (1799, 2091, 2381, 2638, "5G Do|More", "Staying mobile around the world.", na + "25GB hotspot data" + home + "Disney+ for 6 mos|Apple Arcade or Google Play Pass|Apple Music|Travel pass|50% off connected device plans|600GB cloud storage", "$45"),
         (2672, 2962, 3252, 3543, "5G|Start", "Just the basics.", "5G Nationwide|Disney+ for 6 mos|Apple Arcade or|Google Play Pass|Apple Music for 6 mos", "$35")]
    o = ""
    for a, b, c, e, n, s, l, p in P:
        o += (rule(a, e, 45, 2) + T(a - 1, 94, 49.5, n, True, .95) + T(a, 171, 13.8, s, True) + T(c - 1, 94, 48.5, p, True) + T(c, 109, 7.2, "Per month per line w/ 4 lines. Plus taxes|and fees. When enrolled in Auto Pay.", lead=1.3)
              + "".join(f'<text x="{b + (20 if t.startswith(" ") else 0)}" y="{67 + i*13.1:.1f}" font-size="13.800">{esc(t.strip())}</text>' for i, t in enumerate(l.split("|"))))
    return sheet(3600, 285, "5G Get More $55, 5G Play More $45, 5G Do More $45, 5G Start $35 per month per line with 4 lines", o, "is-black")

@kept
def html(r, ver):
    pic = lambda f, w, h, alt: f'<img src="{r}assets/verizon/print/{f}.webp" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
    place = lambda f, w, h, alt: f'<img src="{r}assets/verizon/store/{f}.webp" srcset="{r}assets/verizon/store/{f}-s.webp 1200w, {r}assets/verizon/store/{f}.webp {w}w" sizes="92vw" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
    return f"""<section class="sec vg vp" aria-label="Retail banners and pricing">
<link rel="stylesheet" href="{r}css/verizon-print.css?v={ver}">
<h2 class="sec-h">Retail banners and pricing</h2>
<div class="vg-site">
<div class="vp-pair"><div class="vp-red"><p>Built<br>right<br>for<br>gamers</p>{logo()}</div>{verizon_gaming.svg(T, fit)}</div>
<div class="vg-band vp-ground"><div class="vp-two">{fig(price_sheet(), "The price sheet")}{fig(plans_sheet(r), "Unlimited plans, the pricing grid")}</div></div>
<div class="vg-band vp-ground is-next">{fig(slide(iphone_wall(r), "The iPhone 13 Pro wall"), "The iPhone 13 Pro wall", "is-wall")}</div>
<div class="vg-band"><div class="vp-strips">{fig(slide(plans_head() + plans_tiers(), "Unlimited plans strips"), "Unlimited plans, headline and plan tiers")}{fig(prepaid(), "The Prepaid price grid", "is-faces")}</div></div>
<div class="vg-band is-next">{verizon_lockers_axo.html(r, ver)}<div class="vp-lockers">{fig(pic("lockers", 1086, 1448, "Wood pickup lockers in the store, headed Express Pickup Lockers for online orders"), "Express Pickup Lockers, for online orders")}{fig(pic("pickup-day", 775, 966, "Wood and white pickup lockers at the store entrance"), "Express Pickup, ready when you are")}{fig(pic("pickup-night", 846, 966, "Black pickup lockers outside the store at night"), "Express Pickup, outside")}</div>
<div class="vp-places">{fig(verizon_front.svg(r, T, fit, vg), "The storefront")}{fig(place("lockers", 2400, 1350, "Express Pickup Lockers in the Business wall"), "Three types of wayfinding living together. Flush forward and set back signage creates a rhythmic experience.")}</div></div>
</div>
</section>"""

# ---------- digital ----------
def voice(state=""):
    """The voice symbol: six checkmarks standing in a circle, twelve strokes. Measured on drop08, radius 86."""
    if state == "error": return '<svg class="vp-voice" viewBox="-100 -100 200 200" aria-hidden="true"><path d="M-85 0H85"/></svg>'
    out, cut = "", {"listening": [62, 50, 70, 44, 72, 52, 60, 74, 48, 40, 74, 54]}
    for i in range(12):
        a = 90 - (i // 2) * 60; b = a + (16.500 if i % 2 == 0 else -16.500)
        p = lambda q, d: (q * math.cos(math.radians(d)), -q * math.sin(math.radians(d)))
        (x0, y0), (x1, y1) = p(27, a), p(cut[state][i] if state in cut else 86, b)
        if state == "done": x0, y0 = p(56, b)[0] * .97, p(56, b)[1] * .97
        out += f'<path style="--i:{i}" pathLength="1" d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}"/>'
    return f'<svg class="vp-voice is-{state or "idle"}" viewBox="-100 -100 200 200" aria-hidden="true">{out}</svg>'

def chat():  # drop07, at 900 wide
    s = lambda t, w, b=False: fit(t, w, b)
    keys = ('<path fill="#000" d="M570 91h3v4h-3zM575 89h3v6h-3zM580 86h3v9h-3zM585 83h3v12h-3z"/><g fill="none" stroke="#000" stroke-width="2.200"><path d="M593 87Q600 81 607 87M596 91Q600 87.500 604 91"/><rect x="614" y="84" width="21" height="11" rx="3.500" stroke-width="1.200"/></g><rect x="616" y="86" width="17" height="7" rx="2"/><circle cx="600" cy="94" r="1.600"/>')
    v = voice().replace('<svg class="vp-voice is-idle"', '<svg class="vp-voice is-idle" x="417" y="856" width="70" height="70" color="#b4b4b4"')
    return (f'<svg class="vp-chat" viewBox="243 66 418 904" role="img" aria-label="Chat on a phone. Hi Zara, how can I help? Can I use 5G on my phone? Yes! You can access our 5G Ultra Wideband network with your iPhone 12. Hold to Speak"><rect x="243" y="66" width="418" height="904" rx="52" fill="#fff"/>'
        + T(285, 95, 15.5, "9:41", True) + keys + T(264, 146, s("Chat", 45, True), "Chat", True) + '<path d="M611 126L638 153M638 126L611 153" stroke="#000" stroke-width="1.500"/><path d="M243 171H661" stroke="#b9b9b9"/>'
        + f'<path transform="translate(264 211) scale(.0968)" fill="#e00" d="{vg.NEW}"/>' + T(262, 344, s("Hi Zara, how", 316), "Hi Zara, how|can I help?", lead=1.23, fill="#333")
        + '<rect x="330" y="477" width="311" height="65" rx="6" fill="#f5f5f5"/>' + T(348, 519, s("Can I use 5G on my phone?", 274), "Can I use 5G on my phone?", fill="#333")
        + T(263, 607, s("Ultra Wideband network with", 292), "Yes! You can access our 5G|Ultra Wideband network with|your iPhone 12.", lead=1.32, fill="#333")
        + T(452, 822, s("Hold to Speak", 117, True), "Hold to Speak", True, fill="#b4b4b4", more='text-anchor="middle"') + '<circle cx="452" cy="891" r="44.500" fill="none" stroke="#b4b4b4" stroke-width="2"/>' + v + '</svg>')

def assistant():  # drop08, at 1600 wide: the foot of the phone
    v = voice().replace('<svg class="vp-voice is-idle"', '<svg class="vp-voice is-idle" x="781" y="223" width="37" height="37" color="#000"')
    keyb = "".join(f'<path d="M{906 + (1.5 if j else 0)} {236 + j*4}h{27 if not j else 24}" stroke-dasharray="2 2.200"/>' for j in range(2)) + '<path d="M911 245h18"/>'
    return ('<svg class="vp-foot" viewBox="536 0 527 390" role="img" aria-label="Voice assistant on a phone. Looks like you’re on the Unlimited Plan. Your bill cycle will end in 22 days.">'
        '<path fill="#fff" stroke="#000" stroke-width="22" d="M555 -40V282Q555 368 640 368H959Q1044 368 1044 282V-40"/><path fill="none" stroke="#8c8c8c" stroke-width="3" d="M541 -40V282Q541 382 640 382H959Q1058 382 1058 282V-40"/>'
        f'<path transform="translate(605 6) scale(.0335)" fill="#e00" d="{vg.NEW}"/>' + T(618, 61, fit("Looks like you’re on the Unlimited Plan. Your", 346), "Looks like you’re on the Unlimited Plan. Your|bill cycle will end in 22 days.", lead=1.22, fill="#333")
        + f'<g fill="none" stroke="#000" stroke-width="1.600"><path d="M668 233H690M668 241H690M668 249H690"/><rect x="901" y="230" width="38" height="22"/>{keyb}</g>{v}<path d="M722 343H881" stroke="#000" stroke-width="6" stroke-linecap="round"/></svg>')

def dashboard():  # drop67, the charcoal half
    # every card whole: the artwork ran off all four edges of its slide. One group a card, so js/verizon-print.js can run them one after another
    seen = []
    def card(x, y, h):
        seen.append(1); return f'{"</g>" if len(seen) > 1 else ""}<g class="d-card"><rect x="{x}" y="{y}" width="353" height="{h}" rx="5" fill="#1b1d1f"/>'
    t = lambda x, y, s, l, b=False, lead=1.1, more="": T(x, y, s, l, b, lead, "#fff", more)
    arc = lambda cx, cy, q, a, b: "M{:.1f} {:.1f}A{} {} 0 {} 1 {:.1f} {:.1f}".format(cx + q*math.cos(math.radians(a)), cy + q*math.sin(math.radians(a)), q, q, int(b - a > 180), cx + q*math.cos(math.radians(b)), cy + q*math.sin(math.radians(b)))
    bars = "".join(f'<rect class="d-up" style="--i:{i}" x="{233 + i*34.4:.1f}" y="{980 - h}" width="29" height="{h}" fill="{"#fff" if i == 6 else "#333436"}"/>' for i, h in enumerate((52, 83, 40, 114, 98, 11, 120, 52, 148)))
    red = "".join(f'<path class="d-up" style="--i:{i / 3:.1f}" stroke="#ee3124" stroke-width="3.500" d="M{614 + i*11.65:.1f} 1040V{1038 - h}"/>' for i, h in enumerate((2, 12, 9, 17, 36, 29, 30, 40, 29, 13, 17, 5, 4, 7, 3, 4, 2, 5, 4, 21, 104, 97, 85, 46, 35, 30)))
    o = '<rect x="166" y="-38" width="1585" height="1160" fill="#000"/>' + card(209, 5, 261) + t(232, 65, 18, "Devices", True) + t(231, 103, 29, "Manage your plan.") + '<rect x="232" y="157" width="51" height="84" rx="8" fill="#fff"/><rect x="239" y="168" width="37" height="54" fill="#1b1d1f"/><circle cx="257.500" cy="231" r="6" fill="#1b1d1f"/>'
    o += card(209, 290, 326) + t(232, 336, 18, "Bill", True) + t(232, 427, 28, "$", True) + t(253, 468, 88, "220", True, more="data-n") + t(232, 494, 18, "Current balance") + '<path d="M236 515H535" stroke="#333436" stroke-width="5" stroke-linecap="round"/><path class="d-line" pathLength="1" d="M236 515H359" stroke="#ee3124" stroke-width="5" stroke-linecap="round"/>' + t(232, 559, 28.5, "Your mobile bill is due|in 10 days.", lead=1.12)
    o += card(209, 662, 361) + t(232, 712, 18, "Data", True) + t(229, 793, 88, "56", more="data-n") + t(333, 749, 20, "%") + bars
    o += card(588, 5, 408) + t(611, 59, 18, "Data usage") + t(609, 140, 88, "89", True, more="data-n") + t(722, 101, 20, "%", True) + '<path class="d-line" pathLength="1" fill="none" stroke="#ee3124" stroke-width="5" stroke-linecap="round" d="M615 337C715 335 715 280 766 280S812 307 838 307C880 307 878 242 916 239"/><path class="d-line" pathLength="1" d="M612 388H916" stroke="#3c3e40"/>'
    o += card(588, 433, 288) + t(612, 475, 18, "Bill") + t(611, 528, 38, "Take a peek at|next month’s bill.") + '<path class="d-line" pathLength="1" d="M612 672H916" stroke="#333436"/>' + t(612, 702, 18, "Estimate", True) + t(907, 701, 18, "Feb 5 - Mar 4", more='text-anchor="end"')
    o += card(588, 744, 330) + t(611, 794, 18, "Data") + t(609, 875, 88, "96", more="data-n") + t(722, 836, 20, "%", True) + red
    o += card(972, 5, 315) + t(993, 124, 88, "3", True, more="data-n") + t(996, 160, 28.5, "Total Devices") + '<path class="d-line" pathLength="1" d="M996 212H1301" stroke="#333436"/><path class="d-line" pathLength="1" d="M996 264H1301" stroke="#333436"/>' + t(1027, 245, 18, "Phones") + t(1301, 245, 18, "2", True, more='text-anchor="end" data-n') + t(1027, 293, 18, "Other") + t(1301, 293, 18, "1", True, more='text-anchor="end" data-n')
    o += card(972, 345, 507) + t(996, 387, 18, "Home", True) + f'<g fill="none" stroke-width="6" stroke-linecap="round"><path d="{arc(1148, 598, 108, 146, 394)}" stroke="#2c2e30"/><path class="d-line" pathLength="1" d="{arc(1148, 598, 108, 147, 194)}" stroke="#ee3124"/></g>' + t(1146, 638, 116, "18", more='text-anchor="middle" data-n') + t(1148, 678, 18, "Done", more='text-anchor="middle"') + t(996, 795, 28.5, "Complete your|5G self-setup.", lead=1.12)
    o += card(972, 879, 200) + t(996, 917, 18, "Device", True) + t(994, 1040, 76, "03", True, more="data-n")
    o += card(1355, 5, 493) + f'<g fill="none" stroke-linecap="round"><circle cx="1532" cy="203" r="93" stroke="#27292b" stroke-width="35"/><path class="d-line" pathLength="1" d="{arc(1532, 203, 105.5, -115, 188)}" stroke="#ee3124" stroke-width="11"/></g>' + t(1500, 217, 45, "89", True, more="data-n") + t(1556, 203, 20, "%", True) + t(1380, 474, 28.5, "Apple Music")
    o += card(1355, 520, 332) + t(1382, 561, 18, "Data") + t(1381, 617, 42, "You’re good|on data.", lead=1.04) + '<path class="d-line" pathLength="1" fill="none" stroke="#77797b" stroke-width="3" d="M1384 774C1410 772 1424 797 1456 797C1500 797 1500 755 1536 755C1580 755 1590 792 1630 792C1652 792 1664 782 1684 776"/><circle class="d-dot" cx="1548" cy="756" r="7" fill="#fff"/>'
    o += card(1355, 875, 200) + t(1380, 923, 18, "Home", True) + t(1380, 995, 28.5, "Complete your|5G self-setup.", lead=1.12)
    return f'<svg class="vp-dash" viewBox="166 -38 1585 1160" role="img" aria-label="Dashboard cards on charcoal: devices, bill, data usage, home">{o}</g></svg>'

@kept
def digital(r, ver):
    states = "".join(f"<li>{voice(s.lower() if s != 'Idle' else '')}<b>{s}</b></li>" for s in ("Idle", "Waiting", "Listening", "Thinking", "Done", "Error"))
    card = lambda a, b: f'<div><h5>{a}</h5><p>{b}</p><span>Learn more</span></div>'
    note = ("Using soft grays on-screen can improve the user experience and help elevate the overall design. In the case of verizon.com, we’re able to group elements together for easier navigation and soften text that’s typically stark black and white. "
            "The grays are subtle and are not meant to register as color, rather they are tonal elements to improve the overall experience.")
    return f"""<section class="sec vg vp" aria-label="Digital">
<h2 class="sec-h">Digital</h2>
<div class="vg-site">
<div class="vp-talk"><figure class="is-k">{chat()}<figcaption>Chat assistant on mobile</figcaption></figure>
<figure class="is-g">{assistant()}<ul class="vp-states">{states}</ul><figcaption>Voice assistant states, idle to error</figcaption></figure></div>
<div class="vg-band"><header class="vg-head"><h3 class="vg-h"><span class="vg-red">Gray as a subtle accent</span><span>On-screen</span></h3><i class="vg-rule"></i><div class="vg-intro"><p>{note}</p></div></header>
<div class="vp-gray"><div class="is-cool"><p><b>Cool Gray 1</b>#F6F6F6</p><div>{card("5G Nationwide", "Power workforce mobility, connectivity and collaboration in and away from the office.")}{card("5G Ultra Wideband", "Enable transformative business use cases from autonomous machines to augmented and virtual reality experiences to massive IoT.")}</div></div>
<div class="is-char"><p><b>Charcoal</b>#1B1D1F</p>{dashboard()}</div></div></div>
</div>
<script src="{r}js/verizon-print.js?v={ver}" defer></script></section>"""
