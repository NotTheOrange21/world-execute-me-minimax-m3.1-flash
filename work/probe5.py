import glob, re
import numpy as np
from PIL import Image
RAMP = ' .,:;irsXA253hMHGS#9B&@'
files = sorted(glob.glob('frame-*.png'), key=lambda f: float(re.search(r'at-([\d.]+)s', f).group(1)))
for f in files:
    t = float(re.search(r'at-([\d.]+)s', f).group(1))
    a = np.asarray(Image.open(f).convert('L')).astype(np.float32)
    print('  t=%6.1f mean=%6.2f p90=%5.1f p99=%6.1f cover28=%5.2f%% cover8=%5.1f%%' % (t, a.mean(), np.percentile(a,90), np.percentile(a,99), 100*(a>28).mean(), 100*(a>8).mean()))
for want in ['33', '132.6', '133.4']:
    c = [x for x in files if ('at-%ss.png' % want) in x]
    if not c: continue
    im = Image.open(c[0]).convert('L')
    box = (700, 120, 1220, 420) if want == '33' else (0, 200, 960, 560)
    cr = im.crop(box)
    g = np.asarray(cr.resize((76, 18), Image.BILINEAR)).astype(np.float32) / 255.0
    print('')
    print('#### t=%s crop' % want)
    for row in g:
        print('  |' + ''.join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.9))] for v in row) + '|')