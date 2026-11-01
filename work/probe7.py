import glob, re, os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

base = ROOT + '/mv/.hyperframes/artifacts/snapshots'
dirs = [x for x in os.listdir(base) if os.path.isdir(os.path.join(base, x))]
d = os.path.join(base, sorted(dirs, key=lambda x: os.path.getmtime(os.path.join(base, x)))[-1])
os.chdir(d)
files = sorted(glob.glob('frame-*.png'), key=lambda f: float(re.search(r'at-([\d.]+)s', f).group(1)))
for f in files:
    t = float(re.search(r'at-([\d.]+)s', f).group(1))
    a = np.asarray(Image.open(f).convert('L')).astype(np.float32)
    print('  t=%7.2f  mean=%6.2f  p99=%6.1f  cover28=%6.2f%%' % (t, a.mean(), np.percentile(a,99), 100*(a>28).mean()))
RAMP = ' .,:;irsXA253hMHGS#9B&@'
for want in ['29_4','30_7','33_4','36_6','39','43_6','208_8','209_3']:
    c = [x for x in files if ('at-%ss.png' % want) in x]
    if not c: continue
    im = Image.open(c[0]).convert('L')
    g = np.asarray(im.resize((92, 22), Image.BILINEAR)).astype(np.float32) / 255.0
    print('')
    print('#### t=' + want.replace('_', '.'))
    for row in g:
        print('|' + ''.join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.7))] for v in row) + '|')