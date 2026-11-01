import glob, re, os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

base = ROOT + '/mv/.hyperframes/artifacts/snapshots'
dirs = [x for x in os.listdir(base) if os.path.isdir(os.path.join(base, x))]
d = os.path.join(base, sorted(dirs, key=lambda x: os.path.getmtime(os.path.join(base, x)))[-1])
os.chdir(d)
files = {}
for f in glob.glob('frame-*.png'):
    files[re.search(r'at-([\d.]+)s', f).group(1)] = f

def at(t):
    for k in files:
        if abs(float(k) - t) < 0.01:
            return files[k]
    return None

a = np.asarray(Image.open(at(33.4)).convert('L')).astype(np.float32)
band = a[430:700, :].max(axis=0)
cols = [x for x in range(300, 1700) if band[x] > 90]
print('columns with ink in the circle band:', len(cols))
if cols:
    lo, hi = min(cols), max(cols)
    scale = (hi - lo) / 2.0 / 1.02
    print('the circle spans x %d..%d -> %.1f px per world unit' % (lo, hi, scale))
    print('the y-axis (world x=-2.3) is at screen x = %d' % (960 - 2.3 * scale))
    print('the x-axis (world y=-1.62) is at screen y = %d' % (540 + 1.62 * scale))
    print('the first 40 ink columns: ' + ' '.join(str(x) for x in cols[:40]))
