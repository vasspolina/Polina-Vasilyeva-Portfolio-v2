"""Verizon packaging, straight on: each pack face redrawn as vector with live type.

Measured off the photographs in the design guidelines (the overhead shot of the family and the two
shelf shots, rectified). Every face is 900 units high; the products are cut out of the same photographs
(assets/verizon/guide/p-*.webp), except the phone and the charging pads, which are drawn.
Two labels on the Screen Protector pack cannot be read at the size they were supplied, so they are left out.
"""
import html as _h, os
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))
F = {w: TTFont(os.path.join(HERE, f"fonts/VerizonNHGDS-{n}.woff2")) for w, n in ((700, "Bold"), (400, "Regular"))}
CK = "M0 283H88L176 472 396 0H484L220 567H132Z"
TR = -.022  # tracking, em
def adv(t, w=700):
    f = F[w]; c, h, u = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(h[c[ord(x)]][0] / u + TR for x in t)
def txt(x, y, s, lines, lead=1.03, fill="#000", w=700):
    return "".join(f'<text x="{x:g}" y="{y+i*s*lead:.1f}" font-size="{s:.1f}" font-weight="{w}" fill="{fill}">{_h.escape(t)}</text>' for i, t in enumerate(lines))
def up(x, y, length, lines, lead=1.0):
    """Vertical type, read from the bottom up; the first line is set to the length measured."""
    s = length / adv(lines[0])
    return f'<g transform="translate({x} {y}) rotate(-90)">' + txt(0, 0, s, lines, lead) + "</g>"
def check(x, y, h): return f'<path transform="translate({x} {y}) scale({h/567:.4f})" d="{CK}" fill="#e00"/>'
def notes(x, s, items, lead=1.06):
    """Callouts: a hairline from the label to a dot on the product."""
    o = ""
    for lx, ly, first, lines in items:
        o += f'<path d="M{x} {ly}H{lx}" stroke="#b3b6b8" stroke-width="{s*.085:.1f}"/><circle cx="{lx}" cy="{ly}" r="{s*.19:.1f}" fill="#c9cccd"/>' + txt(x, first, s, lines, lead, "#a4a8aa")
    return o

def make(g, sz):
    def pic(k, x, y, scale):
        w, h = sz[k]
        return f'<image href="{g}{k}.webp" x="{x}" y="{y}" width="{w/scale:.1f}" height="{h/scale:.1f}"/>'
    # name: width, hang tab, artwork
    P = {}
    P["tab"] = (541, 0, check(12, 14, 66) + txt(271, 25, 170/adv("Screen Protector Bundle"), ["Folio Case & Bluelight", "Screen Protector Bundle", "Galaxy Tab S7 5G"])
        + pic("p-tab", 180, 190, 1.5) + up(49, 888, 685, ["Case and Screen Protector"])
        + notes(90, 12.6, [(296, 261, 275, ["Built-in", "antimicrobial", "screen protection"]), (296, 451, 465, ["Form-fitting", "cover with soft", "microfiber", "interior"]), (204, 577, 590, ["filters", "high energy", "blue light"])]))
    P["watch"] = (481, 0, check(33, 45, 98) + txt(240, 68, 187/adv("Accessory Kit"), ["Accessory Kit", "Series 4"]) + pic("p-watch", 296, 220, 1.4)
        + up(91, 865, 495, ["Apple Watch"])
        + notes(148, 28, [(381, 284, 322, ["Screen", "protector"]), (316, 453, 491, ["Bumper"]), (391, 626, 664, ["Charging cable", "5V/1A output"])]))
    P["dual"] = (481, 1, check(35, 43, 98) + txt(243, 67, 205/adv("Dual USB Ports"), ["Dual USB Ports"]) + pic("p-dual", 236, 150, 1.5)
        + up(91, 865, 503, ["Wall Charger"])
        + notes(150, 28, [(414, 193, 230, ["Folding", "AC prongs"]), (360, 453, 490, ["Fast", "charge"]), (423, 731, 769, ["Two", "USB 2.0", "ports"])]))
    P["usbc"] = (895, 0, check(33, 42, 98) + txt(446, 67, 300/adv("USB-C Fast Charge"), ["USB-C Fast Charge"]) + pic("p-usbc", 440, 200, 1.5)
        + up(98, 865, 505, ["Wall Charger"])
        + notes(221, 28, [(667, 271, 309, ["Folding AC prongs"]), (713, 453, 491, ["Fast", "Charge"]), (484, 680, 718, ["6ft detachable", "USB charge cable"])]))
    def pad(x, y, end, i):
        return (f'<path d="M{x} {y+100}V{end}" stroke="#2b2d30" stroke-width="11"/><rect x="{x-12}" y="{y+128}" width="24" height="62" rx="5" fill="#2b2d30"/>'
                f'<circle cx="{x}" cy="{y}" r="137" fill="#26272a"/><circle cx="{x}" cy="{y}" r="131" fill="url(#vp-weave)"/><circle cx="{x}" cy="{y}" r="136" fill="none" stroke="#3b3d41" stroke-width="2"/>')
    P["pads"] = (895, 1, check(33, 42, 98) + txt(446, 67, 330/adv("Wireless charging pad"), ["Wireless charging pad", "2 pack"])
        + pad(704, 372, 900, 0) + pad(448, 580, 900, 1) + up(98, 865, 520, ["Charging Pads"])
        + notes(200, 28, [(704, 340, 378, ["Fast", "Charge"]), (448, 790, 828, ["5ft cable (2)"])]))
    P["case"] = (471, 1, check(18, 22, 71) + txt(235, 34, 190/adv("Samsung Galaxy A71"), ["Samsung Galaxy A71", "5G UW"]) + pic("p-case", 232, 110, 1.5)
        + up(73, 880, 398, ["Phone Case"])
        + notes(118, 15, [(243, 226, 244, ["Shock", "absorbent"]), (239, 452, 470, ["Sustainable", "materials"]), (354, 564, 582, ["Antimicrobial"]), (293, 788, 806, ["Waterproof"])]))
    P["sp"] = (396, 1, check(14, 22, 66) + txt(168, 44, 88/adv("iPhone 12 Pro"), ["iPhone 12", "iPhone 12 Pro"], 1.15) + pic("p-sp", 150, 116, 1)
        + up(46, 888, 594, ["Screen Protector"]))
    defs = ('<defs><pattern id="vp-weave" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-32)"><rect width="9" height="9" fill="#26272a"/><path d="M0 2H9" stroke="#33353a" stroke-width="2.4"/></pattern>'
            '<filter id="vp-sh" x="-20%" y="-10%" width="140%" height="130%"><feDropShadow dx="0" dy="1" stdDeviation="1.6" flood-color="#1c2226" flood-opacity=".3"/><feDropShadow dx="0" dy="8" stdDeviation="11" flood-color="#1c2226" flood-opacity=".2"/></filter></defs>')
    def put(k, x, base, h):
        w, tab, art = P[k]; s = h / 900
        hang = ""
        if tab:
            t = 150 if w < 600 else 210
            hang = (f'<path fill="#f7f8f8" fill-rule="evenodd" d="M{w/2-t/2} 4V-62Q{w/2-t/2} -76 {w/2-t/2+14} -76H{w/2+t/2-14}Q{w/2+t/2} -76 {w/2+t/2} -62V4Z'
                    f'M{w/2-t*.3} -22H{w/2+t*.3}Q{w/2+t*.36} -28 {w/2+t*.28} -34L{w/2+6} -54Q{w/2} -58 {w/2-6} -54L{w/2-t*.28} -34Q{w/2-t*.36} -28 {w/2-t*.3} -22Z"/>')
        return (f'<g transform="translate({x:.1f} {base-h}) scale({s:.4f})"><g filter="url(#vp-sh)">{hang}<path d="M0 0H{w}V900H0Z" fill="#fff"/></g><svg width="{w}" height="900" overflow="hidden">{art}</svg></g>', w*s)
    def scene(vw, vh, label, inner): return f'<svg class="vg-packs" viewBox="0 0 {vw} {vh}" role="img" aria-label="{label}">{defs}{inner}</svg>'

    def family():
        """The range on one line, at one scale."""
        row = [("case", 349), ("sp", 330), ("tab", 490), ("usbc", 188), ("pads", 188), ("dual", 188), ("watch", 188)]
        gap = 24; tot = sum(P[k][0]*h/900 for k, h in row) + gap*(len(row)-1); vw = 1560; x = (vw-tot)/2; o = ""
        for k, h in row: s, w = put(k, x, 634, h); o += s; x += w + gap
        return scene(vw, 778, "Accessories packaging, seen straight on: Phone Case, Screen Protector, Case and Screen Protector, two Wall Chargers, Charging Pads and Apple Watch", o)
    def group():
        a, b, h, gap = 588, 724, 226, 16
        o = [put("tab", 52, b, a)]; x = 52 + o[0][1] + gap
        o += [put("watch", x, b, h), put("dual", x + 481*h/900 + gap, b, h)]
        top = (2*481*h/900 + gap) * 900/895
        o.append(put("pads", x, b - h - gap - 24, top))
        return scene(737, 861, "White accessories boxes with small red checkmarks, seen straight on", "".join(i[0] for i in o).replace("vp-", "vq-")).replace('id="vp-', 'id="vq-')
    def phone():
        """The iPhone 12 Pro pack, its tray and its card."""
        W, H = 510, 900
        d = ('<defs><filter id="vr-sh" x="-20%" y="-10%" width="140%" height="125%"><feDropShadow dx="0" dy="1.5" stdDeviation="2.2" flood-color="#1c2226" flood-opacity=".3"/><feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#1c2226" flood-opacity=".2"/></filter>'
             + "".join(f'<linearGradient id="vr-{i}" x1="{x1}" y1="0" x2="{x2}" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in st) + '</linearGradient>' for i, x1, x2, st in (
                ("a", .3, .6, ((0, "#f7a07c"), (.25, "#ef6a55"), (.7, "#a3123c"), (1, "#7a0c2c"))), ("b", .4, .6, ((0, "#ffb08a"), (.3, "#fb7a5c"), (.72, "#d02a52"), (1, "#c22163"))),
                ("c", .75, .3, ((0, "#e0559f"), (.35, "#e2455f"), (.68, "#f2603c"), (1, "#fcb552"))), ("d", .3, .6, ((0, "#ee5b50"), (.5, "#dc3234"), (1, "#e04a35")))))
             + '<clipPath id="vr-scr"><rect x="277" y="143" width="336" height="720" rx="42"/></clipPath></defs>')
        ico = ('<g fill="none" stroke="#111" stroke-width="2.6"><rect x="41" y="112" width="32" height="27"/><circle cx="59" cy="126" r="7.5"/><rect x="41" y="169" width="21" height="37" rx="3"/><path d="M41 175H62M41 199H62"/>'
               '<circle cx="54" cy="248" r="14"/><ellipse cx="54" cy="248" rx="6" ry="14"/><path d="M40 248H68"/></g><circle cx="47" cy="118" r="2"/>')
        s = 70/adv("2MP front")
        pack = ('<rect width="510" height="900" fill="#fff"/>' + ico + txt(90, 124, s, ["5MP rear", "2MP front"]) + txt(90, 183, s, ["5.4”", "display"]) + txt(90, 246, s, ["World", "device"])
                + '<svg x="314" y="38" width="184" height="41.3" viewBox="0 0 2081 467">@LOGO@</svg>'
                + '<rect x="262" y="128" width="366" height="750" rx="56" fill="#c8323a"/><rect x="266" y="132" width="358" height="742" rx="53" fill="#0b0909"/>'
                + '<g clip-path="url(#vr-scr)"><rect x="277" y="143" width="336" height="720" fill="url(#vr-a)"/><circle cx="410" cy="506" r="316" fill="url(#vr-b)"/><circle cx="357" cy="503" r="217" fill="url(#vr-c)"/><circle cx="443" cy="505" r="116" fill="url(#vr-d)"/></g>'
                + '<path d="M338 140H552V152Q552 176 528 176H362Q338 176 338 152Z" fill="#0b0909"/>' + up(84, 876, 387, ["iPhone 12", "Pro"], .94))
        sh = 'filter="url(#vr-sh)"'
        A = (f'<g {sh}><path fill="#1d1d1e" fill-rule="evenodd" d="M165 4V-66Q165 -84 183 -84H327Q345 -84 345 -66V4ZM198 -24H312Q325 -30 311 -38L262 -60Q255 -63 248 -60L199 -38Q185 -30 198 -24Z"/><path d="M0 0H510V900H0Z" fill="#fff"/></g><svg width="510" height="900" overflow="hidden">{pack}</svg>')
        B = (f'<g {sh}><rect width="522" height="912" fill="#fbfbfb"/></g><rect x="9" y="9" width="504" height="894" fill="#f3f3f3" stroke="#c9c9c8" stroke-width="1.6"/><rect x="164" y="24" width="194" height="13" fill="#dcdcdb" stroke="#bdbdbb" stroke-width="1"/>'
             f'<path d="M513 758A40 40 0 0 0 513 838Z" fill="#dededd" stroke="#bdbdbb" stroke-width="1.4"/>' + up(92, 872, 700, ["Let’s get started"]))
        C = (f'<g {sh}><rect width="430" height="704" fill="#fbfbfb"/></g>' + check(352, 34, 52) + up(76, 676, 372, ["iPhone 12", "Pro"], .94))
        k = .62; xs = (1560 - (510 + 522 + 430)*k - 2*92)/2; base = 690
        o = f'<g transform="translate({xs:.1f} {base-900*k:.1f}) scale({k})">{A}</g><g transform="translate({xs+510*k+92:.1f} {base-912*k:.1f}) scale({k})">{B}</g><g transform="translate({xs+1032*k+184:.1f} {base-704*k:.1f}) scale({k})">{C}</g>'
        return f'<svg class="vg-packs" viewBox="0 0 1560 778" role="img" aria-label="iPhone 12 Pro packaging, seen straight on: the pack, the tray that says Let’s get started, and the card">{d}{o}</svg>'
    return family, group, phone
