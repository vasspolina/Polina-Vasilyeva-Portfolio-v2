"""Stills for Choreographed Creation of a Font: Polina in the pose of each letter, one frame a letter from the letter clips, cropped to her and lit a little.

    python3 research_stills.py      # writes assets/research/pose-1..15.webp
Replaced by research_grade.py, which takes the same frames from the full film; this one reads the compressed clips.
"""
import os
import cv2, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/research/"); CW, CH = 390, 518
# frame, and how far the picture's middle lies right of her shoes
POSE = [(113, -8), (140, 18), (270, 20), (419, 6), (316, 22), (348, 0), (63, 6), (103, 4), (195, -4), (57, 2), (274, 4), (225, 8), (87, 2), (292, -2), (332, -6)]
def still(i, frame, dx):
    c = cv2.VideoCapture(f"{D}letter-{i}.mp4"); c.set(1, frame); f = c.read()[1][:, :700]; b, g, r = (f[380:, :, k].astype(int) for k in range(3))
    xs = np.where((r > 48) & (r > 2 * g) & (r > 1.7 * b))[1]; x0 = int(min(700 - CW, max(0, (np.percentile(xs, 5) + np.percentile(xs, 95)) / 2 + dx - CW / 2)))      # the red shoes say where she stands
    a = cv2.fastNlMeansDenoisingColored(f[:, x0:x0 + CW], None, 3, 5, 5, 15); a = cv2.resize(a, (CW * 2, CH * 2), interpolation=cv2.INTER_LANCZOS4).astype(float) / 255
    a = np.clip((a - .03) / .9, 0, 1) ** .68; a = a + .5 * (a - cv2.GaussianBlur(a, (0, 0), 2)); return Image.fromarray((a.clip(0, 1) * 255).astype("uint8")[:, :, ::-1])
if __name__ == "__main__":
    for i, p in enumerate(POSE, 1): still(i, *p).save(f"{D}pose-{i}.webp", quality=84, method=6)
