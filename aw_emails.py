"""The Alexander Wang emails, set live: the wordmark as an outline, the copy as type, the photographs cropped out of the flat pictures.

Copy is only what the emails say. Sources: the flat pictures in assets/alexander-wang, the private sale layout
(270521_PRIVATE_SALE_email_updated) and the SISTERS mailing. A photograph takes the width its own shape asks for, so all
photographs in a row share one height uncropped.
Run this file with a folder of the two outside pictures (src-sale.png, src-sisters.png) to cut the photographs again.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/"
# (picture it came from, photo name, crop box, alt, lines of copy, link)
EMAILS = {
    50: ("Email design, with the marketing team", [
        ("b049-1-1071", "boot", (0, 60, 1071, 1473), "Heel of a black leather boot, alexanderwang on the sole", ["always put your best foot forward"], "shop shoes"),
        ("drop05-1500", "lanyard", (0, 100, 1500, 1880), "Three pouches on a logo lanyard: crystal, black and pink", ["the elite pouch lanyard: good things come in threes"], "shop bags"),
        ("src-sale", "sale", (0, 0, 1500, 1866), "SALE in chrome digital-clock lettering", ["the email that actually finds you well.", "up to 30% off starts today."], "shop private sale")]),
    76: ("More emails, summer 2021", [
        ("src-sisters", "sisters", (0, 0, 1500, 2586), "SISTERS film poster: three faces over the title in red on black, excellence runs in the family", ["sisters: an alexanderwang film written and directed", "by pavel brenner", "", "now playing on IGTV, Youtube and alexanderwang.com"], "watch now"),
        ("email-nightswim-580", "nightswim", (42, 34, 572, 539), "A woman in a blue shirt and top holds a long brush across her shoulders", ["july 2021 active stretch tailoring:", "power suit meets wetsuit"], "shop night swim"),
        ("email-jessie-580", "jessie", (6, 34, 572, 705), "Pink car hood airbrushed with the Jessie sandal", ["the jessie velour crystal logo sandal: no test drive required"], "shop shoes")]),
}
def size(b):
    w, h = b[2] - b[0], b[3] - b[1]; k = 2 if w < 700 else 1   # the two small pictures are enlarged once, well, instead of by the browser
    return w * k, h * k

def cut(src):
    from PIL import Image
    import cv2, numpy as np
    for _, ems in EMAILS.values():
        for f, n, box, *_ in ems:
            p = f"{src}/{f}.png" if f.startswith("src-") else f"{HERE}/{D}{f}.webp"
            im = Image.open(p).convert("RGB").crop(box)
            if im.width < 700:
                a = cv2.fastNlMeansDenoisingColored(np.asarray(im)[:, :, ::-1].copy(), None, 2, 4, 5, 15)
                a = cv2.resize(a, size(box), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
                a += .7 * (a - cv2.GaussianBlur(a, (0, 0), 1.6)) + .25 * (a - cv2.GaussianBlur(a, (0, 0), 5))
                a += cv2.GaussianBlur(np.random.default_rng(3).normal(0, 5, a.shape[:2]).astype(np.float32), (0, 0), .7)[..., None]
                im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[:, :, ::-1])
            im.save(f"{HERE}/{D}mail-{n}.webp", quality=92, method=6)

def row(k):
    def html(r, ver):
        cap, ems = EMAILS[k]; out = ""; ar = 0
        mark = re.sub(r"^<svg ", '<svg class="em-mark" role="img" aria-label="alexanderwang" ', open(f"{HERE}/{D}guide/wordmark-black.svg").read())
        for _, n, box, alt, copy, link in ems:
            w, h = size(box); ar += w / h
            out += (f'<article class="em" style="--f:{w / h:.4f}">{mark}<img src="{r}{D}mail-{n}.webp?v={ver}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
                    f'<div class="em-txt"><p>{"<br>".join(copy)}</p><p class="em-go">{link}</p></div></article>')
        css = f'<link rel="stylesheet" href="{r}css/aw-emails.css?v={ver}">' if k == 50 else ""
        return f'<div class="stack-row stack-full is-group" style="--ar:{ar:.3f}">{css}<figure class="stack-item"><div class="em-row">{out}</div><figcaption>{cap}</figcaption></figure></div>'
    return html

if __name__ == "__main__": cut(sys.argv[1])
