"""The launch email without the play triangle: the riders' clean still in the picture's place (assets/alexander-wang/sisters/email.webp)."""
import os
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/alexander-wang/sisters/")
e = Image.open(D + "email.webp").convert("RGB"); s = Image.open(D + "still-5.webp").convert("RGB")
white = np.asarray(e)[:, 200:900].min(axis=(1, 2)) > 244; y = int(np.flatnonzero(white)[-1]) + 1      # the picture begins under the last white row
h = e.height - y; w = round(s.height * e.width / h)
e.paste(s.crop((0, 0, w, s.height)).resize((e.width, h), Image.LANCZOS), (0, y)); print("picture from", y, "high", h, "crop", w, "of", s.width)
e.save(D + "email.webp", quality=90, method=6)
