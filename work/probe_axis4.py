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

def prof(t, y0, y1):
    a = np.asarray(Image.open(at(t)).convert('L')).astype(np.float32)
    return a[y0:y1, :].mean(axis=0)

with_axes = [t for t in [31.4, 31.8, 32.2, 32.7] if at(t)]
without = [t for t in [33.4, 34.6, 35.4] if at(t)]
A = np.min(np.stack([prof(t, 300, 820) for t in with_axes]), axis=0)
B = np.min(np.stack([prof(t, 300, 820) for t in without]), axis=0)
diff = A - B
print('the extra brightness across the width (x > 300):')
for x in range(300, 1800, 20):
    v = diff[x]
    print('   x=%4d  +%6.2f  %s' % (x, v, '#' * int(max(0, v) * 3)))
