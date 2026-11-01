import glob, re
import numpy as np
from PIL import Image
RAMP = " .:-=+*#%@"
files = sorted(glob.glob("frame-*.png"), key=lambda f: float(re.search(r"at-([\d.]+)s", f).group(1)))
print("%-8s %6s %7s %6s %6s %6s" % ("t","mean","cover%","warm%","cyan%","white%"))
for f in files:
    t = float(re.search(r"at-([\d.]+)s", f).group(1))
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32); lum = a.mean(axis=2)
    r,g,b = a[...,0],a[...,1],a[...,2]
    mx=a.max(axis=2); mn=a.min(axis=2); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1),0)
    warm=(r>b+18)&(sat>0.12); cyan=(b>90)&(g>60)&(r<b*0.82)&(sat>0.10); white=(sat<0.16)&(lum>120)
    print("%-8.1f %6.1f %7.2f %6.2f %6.2f %6.2f" % (t, lum.mean(), (lum>28).mean()*100,
          warm.mean()*100, cyan.mean()*100, white.mean()*100))
for want in ["30.5","76","111","159","178"]:
    cand = [x for x in files if ("at-%ss.png" % want) in x]
    if not cand: continue
    im = Image.open(cand[0]).convert("RGB")
    a = np.asarray(im).astype(np.float32); lum = a.mean(axis=2)
    COLS, ROWS = 78, 21
    ls = np.asarray(im.convert("L").resize((COLS, ROWS), Image.BILINEAR)).astype(np.float32)/255.0
    print("\n#### t=%s mean=%.1f" % (want, lum.mean()))
    for row in ls:
        print("|%-78s|" % "".join(RAMP[min(9, int(v*9.999))] for v in row))
