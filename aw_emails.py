"""The Alexander Wang emails, set live: the wordmark as an outline, the copy as type, the photographs cropped out of the flat pictures.

Copy is only what the pictures show. The crystal bag's line is cut off in its picture, so that email ends on the photograph.
Run this file to cut the photographs again. Styles: css/aw-emails.css.
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/"
# picture it came from, share of the row, [photo: name, crop box, alt], lines of copy, link
EMAILS = {
    50: ("Email design, with the marketing team", [
        ("b049-1-1071", .6329, [("boot", (0, 60, 1071, 1473), "Heel of a black leather boot, alexanderwang on the sole")], ["always put your best foot forward"], "shop shoes"),
        ("drop05-1500", .6865, [("lanyard", (0, 100, 1500, 1880), "Three pouches on a logo lanyard: crystal, black and pink")], ["the elite pouch lanyard: good things come in threes"], "shop bags"),
        ("email-nightswim-580", .7494, [("nightswim", (5, 33, 573, 540), "A woman in a blue shirt and top holds a long brush across her shoulders"), ("nightswim-2", (5, 675, 573, 774), "A woman with wet hair and round earrings")],
         ["july 2021 active stretch tailoring:", "power suit meets wetsuit"], "shop night swim")]),
    76: ("More emails, summer 2021", [
        ("email-crystal-580", .7494, [("crystal", (5, 33, 573, 743), "Crystal bag on a black leather car seat")], [], ""),
        ("email-jessie-580", .7494, [("jessie", (5, 33, 573, 706), "Pink car hood airbrushed with the Jessie sandal")], ["the jessie velour crystal logo sandal: no test drive required"], "shop shoes"),
        ("email-sale-580", .7494, [("sale", (5, 33, 573, 739), "SALE in chrome digital-clock lettering")], ["if you don’t know, now you know:"], "")]),
}

def cut():
    from PIL import Image
    for _, ems in EMAILS.values():
        for src, _, pics, _, _ in ems:
            im = Image.open(f"{HERE}/{D}{src}.webp").convert("RGB")
            for n, box, _ in pics: im.crop(box).save(f"{HERE}/{D}mail-{n}.webp", quality=92, method=6)

def row(k):
    def html(r, ver):
        cap, ems = EMAILS[k]; out = ""
        mark = re.sub(r"^<svg ", '<svg class="em-mark" role="img" aria-label="alexanderwang" ', open(f"{HERE}/{D}guide/wordmark-black.svg").read())
        for _, share, pics, copy, link in ems:
            ph = [f'<img src="{r}{D}mail-{n}.webp?v={ver}" width="{b[2] - b[0]}" height="{b[3] - b[1]}" alt="{alt}" loading="lazy" decoding="async">' for n, b, alt in pics]
            text = (f'<p>{"<br>".join(copy)}</p>' if copy else "") + (f'<p class="em-go">{link}</p>' if link else "")
            out += f'<article class="em" style="--f:{share}">{mark}{ph[0]}{f"<div class=em-txt>{text}</div>" if text else ""}{"".join(ph[1:])}</article>'
        css = f'<link rel="stylesheet" href="{r}css/aw-emails.css?v={ver}">' if k == 50 else ""
        return f'<div class="stack-row stack-full is-group" style="--ar:{sum(e[1] for e in ems):.3f}">{css}<figure class="stack-item"><div class="em-row">{out}</div><figcaption>{cap}</figcaption></figure></div>'
    return html

if __name__ == "__main__": cut()
