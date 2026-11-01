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
print('frames:', sorted(files, key=lambda x: float(x)))

def at(t):
    for k in files:
        if abs(float(k) - t) < 0.01:
            return files[k]
    return None

print('')
print('=== the y-axis: the column profile across the figures ===')
for t in [30.0, 31.5, 32.2, 32.8, 33.2, 35.0, 37.5, 38.6, 41.0, 42.6, 44.0]:
    f = at(t)
    if not f:
        continue
    a = np.asarray(Image.open(f).convert('L')).astype(np.float32)
    prof = a[430:700, :].mean(axis=0)
    peak = int(np.argmax(prof[470:545])) + 470
    nb = np.median(np.concatenate([prof[430:470], prof[545:585]]))
    print('   t=%5.1f  brightest column in 470..544 = %4d (%5.2f)  neighbours %5.2f  excess %+6.2f' %
          (t, peak, prof[peak], nb, prof[peak] - nb))
