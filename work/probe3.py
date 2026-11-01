import glob
import numpy as np
from PIL import Image
RAMP = " .,:;irsXA253hMHGS#9B&@"
files = glob.glob("frame-*.png")
def find(t):
    for x in files:
        if ("at-%ss.png" % t) in x: return x
for want, box in [("33", (700, 120, 1220, 420)), ("38", (700, 120, 1220, 420))]:
    f = find(want)
    if not f: continue
    im = Image.open(f).convert("L")
    c = im.crop(box)
    a = np.asarray(c).astype(np.float32)
    print("")
    print("#### t=%s crop: min=%.0f max=%.0f mean=%.1f  px>18: %.1f%%  px>8: %.1f%%" % (want, a.min(), a.max(), a.mean(), 100*(a>18).mean(), 100*(a>8).mean()))
    g = np.asarray(c.resize((76, 22), Image.BILINEAR)).astype(np.float32) / 255.0
    for row in g:
        print("  |" + "".join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.7))] for v in row) + "|")
