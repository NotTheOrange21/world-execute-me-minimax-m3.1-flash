import glob, re, os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

base = ROOT + '/mv/.hyperframes/artifacts/snapshots'
dirs = [x for x in os.listdir(base) if os.path.isdir(os.path.join(base, x))]
d = os.path.join(base, sorted(dirs, key=lambda x: os.path.getmtime(os.path.join(base, x)))[-1])
os.chdir(d)
files = sorted(glob.glob('frame-*.png'), key=lambda f: float(re.search(r'at-([\d.]+)s', f).group(1)))
print('   t       inkPlot%   inkAll%   frameMean   maxLum')
for f in files:
    t = float(re.search(r'at-([\d.]+)s', f).group(1))
    im = Image.open(f).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2)
    crop = lum[330:810, 560:1360]
    ink = 100*(crop > 55).mean()
    inkw = 100*(lum > 55).mean()
    print('  %7.2f  %8.2f  %8.2f  %9.2f  %8.0f' % (t, ink, inkw, lum.mean(), lum.max()))