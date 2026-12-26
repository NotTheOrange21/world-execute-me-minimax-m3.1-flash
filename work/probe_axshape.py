import os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

D = ROOT + '/work/axdiff'
RAMP = ' .,:;irsXA253hMHGS#9B&@'
a = np.asarray(Image.open(D + '/old_36.00.png').convert('L')).astype(np.float32)
b = np.asarray(Image.open(D + '/new_36.00.png').convert('L')).astype(np.float32)
d = np.clip(a - b, 0, 255)
print('what the old master had and the new one does not (t=36.0):')
g = np.asarray(Image.fromarray(d.astype(np.uint8)).resize((96, 30), Image.BILINEAR)).astype(np.float32) / 255.0
for row in g:
    print('|' + ''.join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.9))] for v in row) + '|')
ys, xs = np.where(d > 25)
print('')
print('bright diff pixels: %d' % len(xs))
if len(xs):
    print('  x range %d..%d   y range %d..%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    colcount = np.bincount(xs, minlength=1920)
    print('  the busiest columns: ' + ', '.join('%d(%d)' % (i, colcount[i]) for i in np.argsort(colcount)[::-1][:8]))
