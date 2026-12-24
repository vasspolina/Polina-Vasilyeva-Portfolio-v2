"""The Haworth infographics (brand book page 59) as live charts: HTML and SVG shapes, real text.

The figures, titles and sources are the book's own. Where the book draws the same data twice, one
drawing is kept. Colors come from CSS variables, so the charts sit on a dark or a light ground.

    import haworth_infographics as ig; ig.figures()            # all seven
    ig.figures(["building", "culture"], light=True)            # a selection, on a light ground
"""
import math


def _fig(key, title, source, body, wide=False, label=""):
    src = f'<p class="ig-src">{source}</p>' if source else ""
    return (f'<figure class="ig-f ig-{key}{" is-wide" if wide else ""}" role="group" aria-label="{label or title}">'
            f'<figcaption><h3 class="ig-h">{title}</h3>{src}</figcaption>{body}</figure>')


def _num(v, l, c=""):
    return f'<div class="ig-k"{f" style=--c:var({c})" if c else ""}><b>{v}</b><span>{l}</span></div>'


def _sector(cx, cy, r, a0, a1):
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    return f"M{cx} {cy}L{x0:.2f} {y0:.2f}A{r} {r} 0 {int(abs(a1 - a0) > 180)} {int(a1 < a0)} {x1:.2f} {y1:.2f}Z"


def building():
    cols = [("5%", "Facilities", 88, "--ig-red"), ("3%", "Operations", 82, "--ig-red"), ("10%", "Technology", 136, "--ig-red"), ("82%", "People", 484, "--ig-main")]
    bars = "".join(f'<div class="ig-col" style="--w:{w};--c:var({c})"><i>{"<u></u>" if n == 0 else ""}</i>{_num(v, l, c)}</div>' for n, (v, l, w, c) in enumerate(cols))
    top = _num("0.05%", "Design as part of facilities", "--ig-orange")
    return _fig("building", "The Average Cost of a Building", "When we create buildings, the costs that get squeezed the most are design and facilities, accounting for a total of five percent.",
                f'<div class="ig-top">{top}</div><div class="ig-cols">{bars}</div>', True)


def trillion():
    edge = [(0, 50), (6, 41), (14, 45), (25, 36), (36, 45), (55, 51), (66, 50), (76, 46.500), (90, 50), (100, 58)]
    line = " ".join(f"{x},{y}" for x, y in edge)
    return _fig("trillion", "Estimated Work Disengagement Cost", "",
                f'<div class="ig-area"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="{line} 100,100 0,100"/></svg>'
                '<p><b>$1,000,000,000,000</b><span>One trillion dollars per year</span></p></div>')


def culture():
    # a half circle: 16, 51 and 33 percent of 180 degrees, each part with its own radius, as drawn
    a1, a2 = 180 - .16 * 180, 180 - .67 * 180
    paths = [(_sector(0, 0, 307, 180, a1), "--ig-soft"), (_sector(0, 0, 374, a1, a2), "--ig-blue"), (_sector(0, 0, 442, a2, 0), "--ig-deep")]
    svg = "".join(f'<path d="{d}" style="fill:var({c})"/>' for d, c in paths)
    keys = _num("16%", "Actively Disengaged", "--ig-soft-t") + _num("51%", "Disengaged", "--ig-blue") + _num("33%", "Engaged", "--ig-deep")
    return _fig("culture", "Nearly 70% of employees are disengaged at work.", "Gallup, 2016",
                f'<svg class="ig-fan" viewBox="-362 -382 804 382" aria-hidden="true">{svg}</svg><div class="ig-keys">{keys}</div>')


def benefits():
    d = [(21, "Greater Profitability"), (17, "Higher Productivity"), (-28, "Less Shrinkage"), (-41, "Less Absenteeism"), (-59, "Less Turnover"), (-70, "Fewer Safety Incidents")]
    li = "".join(f'<li class="{"is-up" if v > 0 else "is-down"}" style="--v:{abs(v)}"><i></i>{_num(("+" if v > 0 else "–") + str(abs(v)) + "%", l, "--ig-orange")}</li>' for v, l in d)
    return _fig("benefits", "Engaged teams provide significant benefits to a business.", "Gallup, 2016", f"<ul>{li}</ul>")


def costs():
    d = [(26, "Furniture, Fixtures &amp; Equipment (FFE)", "--ig-blue"), (6, "Technology Network", "--ig-blue2"), (2, "Fees", "--ig-blue3"), (1, "Move Cost", "--ig-main"),
         (5, "Design and Construction Administration (Soft Costs)", "--ig-orange"), (60, "Construction (Hard Costs)", "--ig-soft")]
    seg = "".join(f'<i style="--v:{v};background:var({c})"></i>' for v, _, c in d)
    at, lines, turn = 0, "", [50, 50, 80, 62, 44, 24]
    for n, (v, _, _) in enumerate(d):
        y0, y1 = at + v / 2, (n + .5) / 6 * 100
        lines += f'<path d="M0 {y0:.2f}H{turn[n]}V{y1:.2f}H100"/>'
        at += v
    keys = "".join(_num(f"{v}%", l) for v, l, _ in d)
    return _fig("costs", "Office Costs by Category", "Source: CBRE, North America Fit-Out Cost Guide, 2017–18",
                f'<div class="ig-stack"><div class="ig-bar">{seg}</div><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{lines}</svg><div class="ig-list">{keys}</div></div>')


def time():
    # every slice is drawn from the center; --x and --y point outwards, and the stylesheet moves the one that stands out
    d = [(7.6, "Outdoor", "--ig-green"), (1.8, "Bar/Restaurant", "--ig-m1"), (5.4, "Office/Factory", "--ig-m2"), (5.5, "Vehicle", "--ig-m3"), (11, "Other indoor location", "--ig-m4"), (68.7, "In residence", "--ig-main")]
    a, svg = 90, ""
    for n, (v, _, c) in enumerate(d):
        b = a - v * 3.6
        m = math.radians((a + b) / 2)
        svg += (f'<path{" class=is-out" if n == 0 else ""} data-i="{n}" data-v="{v}" d="{_sector(0, 0, 100, a, b)}" '
                f'style="fill:var({c});--x:{math.cos(m):.3f};--y:{-math.sin(m):.3f}"/>')
        a = b
    key = lambda i, v, l, c="": _num(v, l, c).replace('class="ig-k"', f'class="ig-k" data-i="{i}"', 1)
    keys = "".join(key(n, f"{v:g}%", l, c) for n, (v, l, c) in enumerate(d) if n)
    return _fig("time", "Time Spent Indoors VS Outdoor", "Source: National Human Activity Pattern Survey",
                f'<div class="ig-pie"><div>{key(0, "7.6%", "Outdoor", "--ig-green")}<svg viewBox="-102 -112 204 214" aria-hidden="true">{svg}</svg></div>'
                f'<div class="ig-list">{key("in", "92.4%", "Indoor")}{keys}</div></div>')


def experience():
    d = [(80, "rated employee experience as very important or important"), (22, "reported that their companies were excellent at building a differentiated employee experience"),
         (59, "said they were not ready or only somewhat ready to address the challenge")]
    li = "".join(f'<li><div><svg viewBox="-52 -52 104 104" aria-hidden="true"><circle r="48.500"/><circle class="is-v" r="48.500" pathLength="100" style="--v:{v}" transform="rotate(-90)"/></svg><b>{v}%</b></div><p>{t}</p></li>' for v, t in d)
    return _fig("experience", "Employee Experience Based on Executive’s Interviews", "Source: Deloitte, 2017 Global Human Capital Trends", f"<ul>{li}</ul>")


ALL = {"building": building, "trillion": trillion, "benefits": benefits, "culture": culture, "time": time, "costs": costs, "experience": experience}


def figures(keys=None, light=False):
    out = [ALL[k]() for k in (keys or ALL)]
    return f'<div class="ig{" is-light" if light else ""}">' + "\n".join(out) + "</div>"
