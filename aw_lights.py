"""Where the light is in each Alexander Wang store photograph, for js/aw-flag.js.

A map per photo (guide/light-*.webp): red is where the screens and their reflections are, green is the wall of lit tubes
without its logo. LIGHT holds the hue the screens have in the photo, how far around it still counts as screen, and how far
the color travels, all in degrees.

    python3 aw_lights.py [folder with larger originals: s-b038.jpg, s-b043.jpg, s-b047.jpg, s-ns01.jpg]
"""
import glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/assets/alexander-wang/"
ALL = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
# name: (hue, half width, travel), screens, tubes, logo on the tubes
LIGHT = {
    "drop06": ((245, 42, 72), ALL, [(.047, .456), (.955, .456), (.955, .708), (.047, .708)], "letters"),
    "drop03": ((215, 42, 92), ALL, [(0, .205), (1, .452), (1, .706), (0, .664)], "map"),
    "b038": ((325, 46, -88), [[(.272, 0), (.53, 0), (.662, .07), (.662, .548), (.6, .565), (.53, .598), (.274, .618)], [(.875, .16), (.945, .2), (.965, .6), (.875, .605)], [(.87, .67), (.985, .635), (.985, 1), (.87, 1)]], None, None),
    "drop04": ((222, 42, 88), [[(.2, .2), (.8, .2), (.8, .6), (.2, .6)], [(.2, .8), (.82, .8), (.82, 1), (.2, 1)]], None, None),
    "b040-1": ((258, 48, 58), [[(0, .6), (1, .6), (1, 1), (0, 1)]], [(.085, .305), (.985, .295), (.985, .6), (.085, .6)], [(.25, .535), (.79, .535), (.79, .59), (.25, .59)]),
    "b040-2": ((248, 46, 58), ALL, None, None),
    "b041-1": ((226, 32, 78), ALL, None, None),
    "b041-2": ((230, 32, 78), [[(0, .38), (1, .38), (1, 1), (0, 1)]], None, None),
    "b043": ((214, 48, 84), ALL, None, None),
    "store-hongkong": ((318, 58, -84), [[(.225, .462), (.73, .398), (.892, .352), (.892, .925), (.225, .945)]], None, None),
    "b044-2": ((335, 26, -92), ALL, None, None),
    "b045-1": ((335, 26, -92), [[(.16, .5), (.81, .5), (.81, .88), (.16, .88)]], [(.128, 0), (.842, 0), (.842, .488), (.128, .488)], None),
    "store-sanya": ((335, 28, -92), [[(.19, .6), (.8, .56), (.8, .8), (.19, .8)]], [(.19, .503), (.66, .402), (.762, .428), (.762, .575), (.19, .611)], [(.212, .54), (.552, .503), (.552, .575), (.212, .605)]),
    "b047": ((203, 30, 74), ALL, None, None),
    "ny-avatar": ((352, 26, -64), [[(.582, .33), (.688, .33), (.688, .78), (.582, .78)]], None, None),
}

def biggest(n): return max(glob.glob(f"{D}{n}-*.webp"), key=lambda f: int(m.group(1)) if (m := re.search(rf"/{re.escape(n)}-(\d+)\.webp$", f)) else 0)

def photos(src):
    from PIL import Image
    def put(im, n, sizes):
        for w in sizes: im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f"{D}{n}-{w}.webp", quality=88, method=6)
    for n in ("b038", "b043", "b047"): put(Image.open(f"{src}/s-{n}.jpg").convert("RGB"), n, (1999,))
    put(Image.open(f"{src}/s-ns01.jpg").convert("RGB"), "store-hongkong", (600, 1200))
    a = Image.open(D + "b045-2-1404.webp").convert("RGB"); put(a.crop((0, 0, a.width, a.height - 42)), "store-sanya", (700, 1404))   # without the dots of the carousel it came from

def maps(only=None):
    import cv2, numpy as np
    from PIL import Image
    for n, (_, screens, tubes, logo) in LIGHT.items():
        if only and n != only: continue
        im = np.asarray(Image.open(biggest(n)).convert("L")); s = min(1, 1200 / im.shape[1])
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = im.shape
        fill = lambda ps, soft: cv2.GaussianBlur(cv2.fillPoly(np.zeros((h, w), np.uint8), [np.round(np.array(p) * [w, h]).astype(np.int32) for p in ps], 255), (0, 0), soft)
        R = fill(screens, 1.2) if screens is not ALL else np.full((h, w), 255, np.uint8); G = np.zeros((h, w), np.uint8)
        if tubes:
            G = fill([tubes], 1).astype(np.float32)
            if logo == "map": L = cv2.resize(np.asarray(Image.open(D + "guide/storefront-letters.webp").convert("RGB"))[..., 0], (w, h), interpolation=cv2.INTER_AREA)
            elif logo == "letters": L = cv2.morphologyEx((im > 205).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((6, 3), np.uint8))
            elif logo and n == "b040-1":   # its tubes run, so only the letters stay lit, not the box around them
                L = cv2.morphologyEx((im > 190).astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((9, 3), np.uint8)); L = cv2.dilate(L, np.ones((7, 7), np.uint8))
                L = cv2.GaussianBlur((L * (fill([logo], 1) > 128)).astype(np.uint8), (0, 0), 1.4)
            elif logo: L = fill([logo], 5)
            else: L = np.zeros((h, w), np.uint8)
            if logo in ("map", "letters"): L = cv2.GaussianBlur(cv2.dilate(L, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
            G = (G * (1 - L.astype(np.float32) / 255)).astype(np.uint8)
        Image.fromarray(np.dstack([R, G, np.zeros_like(R)])).save(f"{D}guide/light-{n}.webp", quality=80, method=6)
        print(n, w, h)

def data():
    """The same pictures as scripts, loaded only when the page is opened as a file, without a server."""
    import base64
    os.makedirs(D + "guide/light-data", exist_ok=True); uri = lambda f: "data:image/webp;base64," + base64.b64encode(open(f, "rb").read()).decode()
    for n in LIGHT:
        top = 2400 if n in ("drop06", "ny-avatar") else 1600
        w = max(k for f in glob.glob(f"{D}{n}-*.webp") if (m := re.search(rf"/{re.escape(n)}-(\d+)\.webp$", f)) and (k := int(m.group(1))) <= top)
        open(f"{D}guide/light-data/{n}.js", "w").write(f'(window.awLight = window.awLight || {{}})["{n}"] = ["{uri(f"{D}{n}-{w}.webp")}", "{uri(f"{D}guide/light-{n}.webp")}"];\n')

if __name__ == "__main__":
    if len(sys.argv) > 1: photos(sys.argv[1])
    maps(); data()
