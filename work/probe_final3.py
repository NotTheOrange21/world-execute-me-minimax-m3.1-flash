import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/chk2'
os.makedirs(D, exist_ok=True)
RAMP = ' .,:;irsXA253hMHGS#9B&@'

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return Image.open(out).convert('L')

box = (520, 300, 1400, 840)
for t in [29.30, 29.60, 30.20, 30.60, 30.95]:
    a = np.asarray(frame(t).crop(box)).astype(np.float32)
    print('t=%5.2f  plot area: mean=%5.2f  p95=%5.1f  px>40=%5.2f%%  px>80=%5.2f%%' % (t, a.mean(), np.percentile(a, 95), 100 * (a > 40).mean(), 100 * (a > 80).mean()))

print('')
for t in [29.60, 30.60]:
    im = frame(t)
    g = np.asarray(im.crop(box).resize((88, 17), Image.BILINEAR)).astype(np.float32) / 255.0
    print('#### t=%.2f  (plot area)' % t)
    for row in g:
        print('|' + ''.join(RAMP[min(len(RAMP) - 1, int(v * (len(RAMP) - 1) * 1.45))] for v in row) + '|')
