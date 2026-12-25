"""Finished renders in _mockup/out to the page's webp sizes: python3 _mockup/aw/export.py [names]"""
import cv2, glob, os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "../../assets/alexander-wang/guide")
for f in sorted(glob.glob(os.path.join(H, "../out/aw-*.png"))):
    n = os.path.basename(f)[3:-4]
    if n.startswith("t-") or (sys.argv[1:] and n not in sys.argv[1:]): continue
    a = cv2.imread(f)
    a = cv2.fastNlMeansDenoisingColored(a, None, 2.2 if n in ("label", "care", "band", "briefs") else 3.2, 4, 5, 13)
    if n in ("carton", "box", "brick", "pouch", "rclassic", "rstripe", "rclear"):   # take the blue bounce out of the white packs
        a = (a * [.965, 1.0, 1.06]).clip(0, 255).astype("uint8")
    i = Image.fromarray(a[:, :, ::-1])
    for w in (700, 1200, i.width):
        i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(os.path.join(O, f"{n}-{w}.webp"), quality=86, method=5)
    print(n, i.size)
