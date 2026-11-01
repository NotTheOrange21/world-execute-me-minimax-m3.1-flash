import glob
import numpy as np
from PIL import Image

def find(t):
    for x in glob.glob("frame-*.png"):
        if ("at-%ss.png" % t) in x:
            return x

RAMP = " .:-=+*#%@"

def probe(t, box, label):
    f = find(t)
    if not f:
        print("missing", t); return
    im = Image.open(f).convert("RGB")
    a = np.asarray(im).astype(np.int32)
    crop = a[box[1]:box[3], box[0]:box[2]]
    lum = crop.mean(axis=2)
    mx = crop.max(axis=2); mn = crop.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    idx = np.unravel_index(np.argmax(np.where(lum > 90, sat, 0)), lum.shape)
    print("\n--- %s  t=%s  maxLum=%.0f  px>120=%d  brightestSatRGB=%s" % (
        label, t, lum.max(), int((lum > 120).sum()), crop[idx]))
    g = np.asarray(Image.fromarray(crop.astype(np.uint8)).convert("L")
                   .resize((72, 10), Image.BILINEAR)).astype(np.float32) / 255.0
    for row in g:
        print("    |" + "".join(RAMP[min(9, int(v * 9.999))] for v in row) + "|")

probe("129.3", (380, 280, 1520, 560), "CRASH CARD")
probe("62.6", (300, 830, 1620, 990), "WARM CAPTION")
probe("88.5", (60, 780, 1100, 930), "COLD CAPTION")
probe("31", (1150, 180, 1700, 300), "MATH LABEL")
probe("176", (300, 830, 1620, 990), "PEAK CAPTION")
