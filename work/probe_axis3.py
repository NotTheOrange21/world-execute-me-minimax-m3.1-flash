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

def prof(t):
    a = np.asarray(Image.open(at(t)).convert('L')).astype(np.float32)
    return a[300:820, :].mean(axis=0)

# the axes are present in these frames; the reference frames have no axes
with_axes = [t for t in [31.4, 31.8, 32.2, 32.7] if at(t)]
without = [t for t in [33.4, 34.6, 35.4] if at(t)]
print('with axes:', with_axes, ' reference:', without)
if with_axes and without:
    A = np.min(np.stack([prof(t) for t in with_axes]), axis=0)
    B = np.min(np.stack([prof(t) for t in without]), axis=0)
    diff = A - B
    top = np.argsort(diff)[::-1][:16]
    print('')
    print('the columns that the axes add (x, extra brightness):')
    for x in sorted(int(c) for c in top):
        print('   x=%4d  +%6.2f' % (x, diff[x]))
    band = diff[470:520].mean()
    print('')
    print('   the band 470..520 gains %+6.2f  ->  %s' % (band, 'THE AXES ARE THERE' if band > 2.0 else 'the axes are gone'))
