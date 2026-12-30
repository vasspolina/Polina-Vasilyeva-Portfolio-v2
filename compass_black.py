"""The Compass page is black from top to bottom, so its drawings stand straight on it in white: no sheet, no panel, no frame.

A printed thing keeps its paper: the ads, the By the Numbers sheets, the ads on the building and the bus. Run after any generator that writes these files; running it twice
changes nothing.

    python3 compass_black.py
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/compass")

def edit(f, fn):
    p = os.path.join(D, f); a = open(p).read(); b = fn(a)
    if a != b: open(p, "w").write(b)
    print(f, "flipped" if a != b else "as it was")
def logos(s):
    s = re.sub(r'<rect x="\d+" y="\d+" width="\d+" height="\d+" fill="#231f20"/>', "", s, count=1)  # the panel under the white logo
    return s.replace("#231f20", "#fff")

def main():
    for f in ("axo-billboard", "axo-bus"): edit(f"guide/{f}.svg", lambda s: s.replace("#111", "#fff"))
    edit("print/gernandt.svg", logos)
if __name__ == "__main__": main()
