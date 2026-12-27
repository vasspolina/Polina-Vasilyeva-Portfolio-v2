"""Modular layout, pages 42 and 43 of the Haworth brand book: the grids and sample layouts drawn from
the grid's own measurements (points in portrait, pixels in landscape). Used by haworth_brief.py.
"""
DBLUE, BBLUE, BCREAM, PT, TI = "#004677", "#00A3E1", "#E7DCAF", "#363D4D", "#FFBFA0"
S, VENUE = "Sample layout", ["June, Thursday 6", "6–8 pm", "The Haworth Showroom", "Merchandise Mart | Suite 312"]


def WMK(x, y, w, c): return f'<svg x="{x}" y="{y}" width="{w}" height="{w * 49.51 / 409.6:.2f}" viewBox="0 0 409.6 49.51" fill="{c}"><use href="#hb-wm"/></svg>'
def R(x, y, w, h, c): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def I(f, x, y, w, h): return f'<image href="@GL@{f}.webp" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'


def T(f, size, lead, x, y, c, lines, end=0):
    f = {"fg": "rg"}.get(f, f)
    return (f'<text class="hb-f-{f}" font-size="{size}" fill="{c}"' + (' text-anchor="end"' if end else "") + ">"
            + "".join(f'<tspan x="{x}" y="{y + i * lead:.1f}">{t}</tspan>' for i, t in enumerate(lines)) + "</text>")


def bar(t, n): return T("md", 11, 0, 263.8, 37.8, PT, [t]) + T("md", 11, 0, 930, 37.8, PT, [n], 1)


# width, height, margin, gutter, then each drawing: caption, how the grid divides, artwork
F = {
    "p": (612, 792, 36, 12, [
      ["Half–half, with margins", "rows", R(36, 396, 540, 360, TI)],
      [S, "rows", WMK(36, 36, 102, PT) + T("xc", 40, 36, 36.6, 95.6, PT, ["Cabana Lounge"]) + T("pl", 9.65, 12, 312.4, 83.6, PT, ["The redesign organizes the floor area into three zones. A", "former porch, previously a setback space in front of the", "entrance, has been reclaimed to provide more interior square", "footage for displays but also to push the reception back,", "creating a new place for greeting visitors. A new makerspace", "highlights Haworth’s manufacturing capabilities, while an", "operational knitting machine spits out textiles used in the", "company’s furnishings. Finally, what used to be a temporary", "café is now permanent, reflecting the social-engagement", "trend in workplaces today."]) + T("md", 8, 10, 312.4, 341.9, PT, ["NeoCon 2019"]) + T("fg", 8, 10, 312.4, 351.9, PT, ["Cabana comprises a number of", "modular parts that can be pieced", "together to create a personalizable,", "cocoonlike working environment."]) + I("p52-6", 36, 396, 540, 360)],
      ["1 to 3, with margins", "rows", R(36, 216, 540, 540, TI)],
      [S, "rows", WMK(36, 36, 102, PT) + T("xc", 40, 36, 36.6, 95.6, PT, ["Active Components Upper Storage"]) + T("fg", 10, 12, 576, 47.6, PT, ["Workspaces"], 1) + I("lay-storage", 36, 216, 540, 540)],
      ["Half-half bleed color or image background", "half", R(0, 396, 612, 396, TI)],
      [S, "halves", R(0, 0, 612, 396, DBLUE) + R(0, 396, 612, 396, BBLUE) + WMK(36, 36, 131, BBLUE) + T("xc", 81.85, 73.7, 36.5, 140.4, BBLUE, ["Welcome to", "Social Spaces"]) + T("pl", 23.94, 28.7, 36.5, 302.5, BBLUE, ["Social spaces are flexible, communal,", "and inspiring, so people can pause,", "gather, connect, and refresh."]) + T("md", 23.94, 28.7, 36.5, 446.9, DBLUE, VENUE)],
      ["Full bleed color or image background", "cols", R(0, 0, 612, 792, TI)],
      [S, "cols", I("lay-chair", 0, 0, 612, 792) + WMK(36, 36, 131, BCREAM) + T("xc", 81.85, 73.7, 36.4, 140.4, BCREAM, ["Welcome to", "Social Spaces"]) + T("md", 23.94, 28.7, 36.4, 666, BCREAM, VENUE)],
      ["Modular fourths, with margins", "rows"],
      ["Modular half, full bleed", "half"],
    ]),
    "l": (960, 540, 30, 24, [
      ["1 to 3, with margins", "cols", R(261, 30, 669, 480, TI)],
      [S, "cols", WMK(30, 30, 84, PT) + bar("What’s Your Organizational Culture?", "P. 5") + T("md", 16, 20, 30, 126, PT, ["Engagement stands out", "as a top business driver for", "leaders to address."]) + I("lay-culture", 261, 60, 669, 450)],
      [S, "cols", WMK(30, 30, 84, PT) + bar("Out Is the New In", "P. 35") + I("lay-forest", 30, 119, 207, 272) + T("pl", 24, 30, 263.8, 130.3, PT, ["“Our bodies relax in pleasant, natural", "surroundings because they evolved there.", "Our senses are adapted to interpret", "information about plants and streams,", "not traffic and high-rises.”"]) + T("fg", 16, 20, 263.8, 285.5, PT, ["National Geographic"])],
      ["1 to 3, full bleed", "bleed", R(261, 0, 699, 540, TI)],
      [S, "bleed", R(0, 0, 261, 540, PT) + I("lay-cover", 261, 0, 699, 540) + WMK(30, 30, 84, BCREAM) + T("xc", 42, 38, 30, 138, BCREAM, ["What’s Your", "Organizational", "Culture?"]) + T("fg", 16, 20, 30, 510, BCREAM, ["Month 1, 2019"])],
      [S, "bleed", I("lay-elephant", 0, 0, 237, 540) + WMK(30, 30, 84, PT) + bar("What’s Your Organizational Culture?", "P. 36") + T("pl", 24, 30, 263.8, 130.8, PT, ["“We now regard keeping higher vertebrates in old-", "fashioned, barren cages as inhumane. We outlawed", "the old zoos and replaced them with exquisite", "reproductions of natural animal environments, but", "we keep humans in inhumane environments. We give", "them a computer with a nice screensaver and maybe", "a poster of a potted plant, and if (the building) is", "energy efficient, we call it ‘Gold’.”"]) + T("md", 16, 20, 263.8, 387.7, PT, ["Stephen Kellert"]) + T("fg", 16, 20, 263.8, 407.7, PT, ["Yale University"])],
    ]),
}


def _grid(w, h, m, g, kind):
    c, x1, y1, d, b = (w - 2 * m - 3 * g) / 4, w - m, h - m, [], []

    def box(y, y2):
        d.append(f"M{m} {y:g}H{x1}V{y2:g}H{m}z")
        for n in range(3):
            e = m if kind == "bleed" and n == 0 else 0
            for x in (m + (n + 1) * c + n * g, m + (n + 1) * (c + g)):
                d.append(f"M{x:g} {y - e:g}V{y2 + e:g}")
    if kind == "halves":
        box(m, h / 2 - m); box(h / 2 + m, y1)
    else:
        box(m, y1)
    if kind == "rows":
        d += [f"M{m} {m + n * (h - 2 * m) / 4:g}H{x1}" for n in (1, 2, 3)]
    if kind == "half":
        d.append(f"M0 {h / 2:g}H{w}")
    if w == 612:
        b = [f"M{m} {y}H{x1}" for y in range(m + 12, y1, 12)]
    return f'<path class="hb-lay-b" d="{"".join(b)}"/><path class="hb-lay-g" d="{"".join(d)}"/>'


TEXT = {
    "p": ("Portrait Format", "portrait", ["Four columns have a gutter of 12 pt (based on the 12 pt baseline grid)",
          "Horizontal guides are defined by dividing space inside the margins in fourths, and these guides sit on the baseline grid",
          "More expressive applications (color or images are full bleed), a half-half module is recommended",
          "For full bleed applications margins are adjusted inside both halves to maintain consistent internal margin of 36pt"]),
    "l": ("Digital Landscape Format", "landscape", ["Standard PowerPoint slide: the four columns have a gutter of 24px, in set margins of 30px",
          "Recommended modular layout is 1 to 3", "Same grid can be used with full bleed content (color or images)"]),
}


def html(gl):
    out = ""
    for k, (w, h, m, g, items) in F.items():
        name, pdf, rules = TEXT[k]
        figs = "".join(
            f'<figure><svg viewBox="0 0 {w} {h}" role="img" aria-label="{it[0]}">{R(0, 0, w, h, "#fff")}{it[2] if len(it) > 2 else ""}{_grid(w, h, m, g, it[1])}</svg><figcaption>{it[0]}</figcaption></figure>'
            for it in items)
        out += (f'<div class="hb-lay is-{pdf}"><div><h4 class="hb-h4">{name}</h4><ul class="hb-dash">' + "".join(f"<li>{x}</li>" for x in rules)
                + f'</ul><a class="hb-dl" href="{gl}haworth-modular-layout-{pdf}.pdf" download>Download PDF</a></div>'
                f'<div class="hb-rail-w"><div class="hb-rail" tabindex="0" role="group" aria-label="{name}">{figs}</div>'
                f'<div class="hb-rail-n"><button type="button" data-d="-1" aria-label="Previous, {name}" disabled></button><button type="button" data-d="1" aria-label="Next, {name}"></button></div></div></div>')
    return out.replace("@GL@", gl)
