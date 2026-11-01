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
RAMP = ' .,:;irsXA253hMHGS#9B&@'
for t in sorted(files, key=float):
    im = Image.open(files[t]).convert('L')
    g = np.asarray(im.resize((88, 30), Image.BILINEAR)).astype(np.float32) / 255.0
    print('')
    print('#### t=' + t)
    for row in g:
        print('|' + ''.join(RAMP[min(len(RAMP) - 1, int(v * (len(RAMP) - 1) * 1.8))] for v in row) + '|')
