#!/usr/bin/env python3
"""Streets, buildings, piers, parks and trees round 245 10th Avenue, for the neighborhood map in compass_print.py. Writes compass_map.json.
   python3 compass_map.py <folder with the downloads>
Everything is New York City's own open data: BUILDING footprints (5zhs-2jue), street centerlines (inkn-q76z), forestry tree points (hn5i-inap),
and the 2016 planimetric survey: CURB, HYDRO_STRUCTURE, HYDROGRAPHY, PARK. Buildings finished after 2019 are left out, as the sheet is of 2018.
Map units are those of the sheet, 1354 by 2196; north is up and one unit is .93 metre."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, U = 1354, 2196, 2196 / 2040
X0, Y1, KX, KY = -925, 1000, math.cos(math.radians(40.748)) * 111320, 110950
pt = lambda c: (((c[0] + 74) * KX - X0) * U, (Y1 - (c[1] - 40.748) * KY) * U)
def rings(g): return [[pt(c) for c in r] for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]) for r in p]
def lines(g): return [[pt(c) for c in l] for l in (g["coordinates"] if g["type"][0] == "M" else [g["coordinates"]])]
def thin(P, e):
    """Douglas-Peucker: drops points that stand less than e off the line."""
    if len(P) < 3: return P
    (a, b), (c, d) = P[0], P[-1]; L = math.hypot(c - a, d - b)
    f = [abs((x - a) * (d - b) - (y - b) * (c - a)) / L if L else math.hypot(x - a, y - b) for x, y in P]; i = max(range(len(P)), key=f.__getitem__)
    return thin(P[:i + 1], e)[:-1] + thin(P[i:], e) if f[i] > e else [P[0], P[-1]]
def seen(P, m=30): return max(x for x, _ in P) > -m and min(x for x, _ in P) < W + m and max(y for _, y in P) > -m and min(y for _, y in P) < H + m
def d(Ps, e=.6, close=True):
    o = ""
    for P in Ps:
        if not seen(P): continue
        Q = thin(P, e); q = [(round(x, 1), round(y, 1)) for x, y in Q]
        o += f"M{q[0][0]:g} {q[0][1]:g}" + "".join(f"l{b[0] - a[0]:.1f} {b[1] - a[1]:.1f}" for a, b in zip(q, q[1:-1] if close else q[1:])).replace(".0", "") + ("z" if close else "")
    return o
def within(p, P):
    c = False
    for a, b in zip(P, P[1:] + P[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def area(P): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2
def mid(P):
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) * 3
    return [sum((a[i] + b[i]) * (a[0] * b[1] - b[0] * a[1]) for a, b in zip(P, P[1:] + P[:1])) / s for i in (0, 1)]
# the building each address of the list stands in, by the city's building number
HOMES = {"1": "1080370", "2": "1012607", "3": "1012355", "4": "1012799", "5": "1012541", "6": "1089239", "7": "1089968", "8": "1089411", "10": "1013043", "11": "1089695", "12": "1091859",
         "17": "1080359", "19": "1088519", "20": "1088996", "21": "1088961", "22": "1012384", "H": "1088748"}
def main(src):
    L = lambda n: json.load(open(os.path.join(src, n + ".json")))["features"]
    st = {}
    for f in L("streets"): st.setdefault(f["properties"].get("stname_label"), []).extend(lines(f["geometry"]))
    def node(a, b):
        P = {(round(x), round(y)) for l in st[a] for x, y in l}; Q = [q for l in st[b] for q in l if (round(q[0]), round(q[1])) in P]
        return [sum(v) / len(Q) for v in zip(*Q)] if Q else None
    cross = {f"{a} {n}": node(f"{a} AVE", f"W {n} ST") for a in (7, 8, 9, 10, 11, 12) for n in range(13, 42) if f"W {n} ST" in st}
    out = {"cross": {k: [round(v, 1) for v in p] for k, p in cross.items() if p}}
    homes, rest, places = {}, [], {}; back = {b: t for t, b in HOMES.items() if b}
    for f in L("buildings"):
        p = f["properties"]; R = rings(f["geometry"])
        if not seen(R[0]) or int(p.get("construction_year") or 0) > 2019: continue
        t = back.get(p["bin"])
        if t: homes[t] = homes.get(t, "") + d(R, .4); places[t] = [round(v, 1) for v in mid(max(R, key=area))] + [round(area(max(R, key=area)))]
        elif area(R[0]) > 25: rest += R
    out["homes"], out["places"], out["buildings"] = homes, places, d(rest)
    out["curbs"] = d([l for f in L("curb0") for l in lines(f["geometry"]) if sum(math.dist(a, b) for a, b in zip(l, l[1:])) > 45], .6, False)
    parks = {}
    for f in L("PARK_2016"): parks.setdefault(f["properties"]["PARK_NAME"], []).extend(rings(f["geometry"]))
    hl = parks.pop("The High Line"); out["highline"] = d(hl, .4)
    green = [r for k, v in parks.items() if "GREEN" not in k.upper() and "Ped" not in k for r in v]; out["parks"] = d(green)
    out["piers"] = d([r for f in L("HYDRO_STRUCTURE_2016") for r in rings(f["geometry"]) if area(r) > 60], .6); out["shore"] = d([r for r in rings(L("HYDROGRAPHY_2016")[0]["geometry"])], .6)
    T = [pt(t["location"]["coordinates"]) for t in json.load(open(os.path.join(src, "trees.json"))) if t.get("location") and t.get("tpstructure") == "Full"]
    kept = []
    for p in T:
        if 0 < p[0] < W and 0 < p[1] < H and all(math.dist(p, q) > 7 for q in kept): kept.append(p)
    out["trees"] = [[round(v) for v in p] for p in kept]; out["line"] = d(st["HIGH LINE"], .6, False)
    json.dump(out, open(os.path.join(HERE, "compass_map.json"), "w"), separators=(",", ":"))
    print({k: len(json.dumps(v)) // 1024 for k, v in out.items()}, "KB"); print(places); print(out["cross"])
if __name__ == "__main__": main(sys.argv[1])
