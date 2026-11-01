import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/cat'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('the core silhouette every 0.25 s from 78 to 92 s')
print('   t      x0    x1    y0    y1   w     h    area   aspect')
prev = None
for k in range(0, 57):
    t = 78.0 + k * 0.25
    a = frame(t)
    lum = a
    reg = lum[300:800, 560:1360]
    ys, xs = np.where(reg > 90)
    if len(xs) < 30:
        print('   %5.2f   (the core is dim)' % t)
        continue
    x0, x1, y0, y1 = xs.min() + 560, xs.max() + 560, ys.min() + 300, ys.max() + 300
    w, h = x1 - x0, y1 - y0
    print('   %5.2f  %4d  %4d  %4d  %4d  %4d  %4d  %5d  %5.2f' % (t, x0, x1, y0, y1, w, h, len(xs), w / max(1, h)))
