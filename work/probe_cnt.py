import subprocess, numpy as np, os, re
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/cnt'
os.makedirs(D, exist_ok=True)
RAMP = ' .,:;irsXA253hMHGS#9B&@'

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return Image.open(out).convert('L')

print('the lower-left caption band (x 90..700, y 840..940) at the counting beats')
for t in [157.9, 158.10, 158.30, 158.40, 158.50, 158.60, 158.95, 159.10, 159.45, 159.60, 160.00, 160.35, 160.55, 160.90]:
    im = frame(t)
    crop = im.crop((90, 845, 700, 935)).resize((61, 9), Image.BILINEAR)
    g = np.asarray(crop).astype(np.float32) / 255.0
    print('t=%.2f' % t)
    for row in g:
        print('   |' + ''.join(RAMP[min(len(RAMP)-1, int(v*(len(RAMP)-1)*1.6))] for v in row) + '|')
