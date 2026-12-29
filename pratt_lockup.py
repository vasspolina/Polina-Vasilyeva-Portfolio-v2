"""PRATT SHOWS 2018 behind the window on the website prototype, as clean vectors with every letter whole.

    python3 pratt_lockup.py            # writes prototypes/pratt/img/lockup.svg and lockup-mobile.svg

Letters come from identity_shapes.json and stand where the original artwork has them (1716 x 1442); SIZE is the
size against that artwork, taken from the middle of the window. The black line keeps its weight at any size.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(os.path.join(HERE, "identity_shapes.json")))["pratt"]
SIZE = .82
CAP = 330
ROWS = [(213.5, zip("PRATT", (168, 461, 748, 1046, 1349))), (691.5, zip("SHOWS", (37, 327, 650, 1005, 1464))), (1168.5, zip("2018", (353, 633, 942, 1148)))]
ROWS = [(y, list(r)) for y, r in ROWS]

def lockup(w, h, k, cx, cy, line, yellow, mid=(858, 721), gap=0):
    """k: page units to a unit of the artwork; mid of the artwork lands on cx, cy; gap: extra space between the lines"""
    o = ""
    for n, (y, row) in enumerate(ROWS):
        y += (n - 1)*gap
        for ch, x in row:
            _, d, e, *dy = P["abc"][ch]; s = k*CAP/700; e = e*s
            at = f'<path transform="translate({cx + (x - mid[0])*k + e/2:.2f} {cy + (y - mid[1])*k + (dy[0]*s if dy else 0):.2f}) scale({s:.5f})" d="{d}"'
            o += f'{at} stroke="#000" stroke-width="{(e + line)/s:.2f}"/>' + (f'{at} stroke="{yellow}" stroke-width="{(e - line)/s:.2f}"/>' if e else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="none"><path fill="#fff" d="M0 0H{w}V{h}H0z"/>'
            f'<g fill="{yellow}" fill-rule="evenodd">{o}</g></svg>\n')

def main(size=SIZE, out=os.path.join(HERE, "prototypes/pratt/img")):
    open(os.path.join(out, "lockup.svg"), "w").write(lockup(1716, 1442, size, 858, 721, 4.5, "#fffd38"))
    open(os.path.join(out, "lockup-mobile.svg"), "w").write(lockup(553, 829, size*.315, 277, 439, 2, "#ff0", mid=(858, 856), gap=92))

if __name__ == "__main__": main()
