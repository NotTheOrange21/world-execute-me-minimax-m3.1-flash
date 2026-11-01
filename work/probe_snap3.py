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

print('=== the counting row: the numerals and the words under them ===')
for t in ['158.1', '158.6', '159.1', '159.7', '160.4', '161.0']:
    if t not in files:
        continue
    a = np.asarray(Image.open(files[t]).convert('L')).astype(np.float32)
    num = [a[330:460, 120 + 280 * k:360 + 280 * k].max() for k in range(6)]
    word = [a[460:530, 120 + 280 * k:360 + 280 * k].max() for k in range(6)]
    print('  t=%6s  numerals ' % t + ' '.join('%4.0f' % v for v in num))
    print('             words    ' + ' '.join('%4.0f' % v for v in word))

print('')
print('=== the word row at t=160.4 (the whole count, left to right) ===')
im = Image.open(files['160.4']).convert('L')
crop = im.crop((100, 455, 1780, 535)).resize((84, 4), Image.BILINEAR)
g = np.asarray(crop).astype(np.float32) / 255.0
for row in g:
    print('  |' + ''.join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.7))] for v in row) + '|')

print('')
print('=== the maths: is the y-axis still there? ===')
for t in ['30.0', '32.0', '33.2', '36.0', '37.5', '38.6', '41.0', '42.6']:
    if t not in files:
        continue
    a = np.asarray(Image.open(files[t]).convert('L')).astype(np.float32)
    band = a[430:700, 496:513].mean()
    nb = np.median(np.concatenate([a[430:700, 430:470].mean(axis=1), a[430:700, 530:570].mean(axis=1)]))
    print('  t=%6s  the y-axis column %6.2f vs its neighbours %6.2f  excess %+6.2f' % (t, band, nb, band - nb))
