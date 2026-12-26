import os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAMP = ' .,:;irsXA253hMHGS#9B&@'
for t in ['20','39','129_3','161','178']:
    im = Image.open(ROOT + '/work/chk_%s.png' % t).convert('L')
    g = np.asarray(im.resize((100, 26), Image.BILINEAR)).astype(np.float32) / 255.0
    print('')
    print('#### t=' + t)
    for row in g:
        print('|' + ''.join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.75))] for v in row) + '|')