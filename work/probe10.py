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

SLOTS = [350, 590, 830, 1070, 1310, 1550]
print('brightness in each numeral slot (x slot..slot+220, y 390..560)')
print('  t       slot0 slot1 slot2 slot3 slot4 slot5   caption')
for t in ['158.3', '158.8', '159.2', '159.9', '160.6']:
    if t not in files:
        continue
    a = np.asarray(Image.open(files[t]).convert('L')).astype(np.float32)
    vals = []
    for x in SLOTS:
        vals.append(a[390:560, x:x + 220].max())
    cap = a[880:970, 200:1720].max()
    print('  %-6s ' % t + ' '.join('%5.0f' % v for v in vals) + '   %5.0f' % cap)
