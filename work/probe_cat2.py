import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/cat2'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('the core silhouette every 0.25 s from 74 to 90 s')
print('   t      x0    x1    y0    y1   w     h    aspect')
rows = []
for k in range(0, 65):
    t = 74.0 + k * 0.25
    a = frame(t)
    reg = a[300:800, 560:1360]
    ys, xs = np.where(reg > 90)
    if len(xs) < 30:
        print('   %5.2f   (dim)' % t)
        continue
    x0, x1, y0, y1 = xs.min() + 560, xs.max() + 560, ys.min() + 300, ys.max() + 300
    w, h = x1 - x0, y1 - y0
    rows.append((t, w, h))
    print('   %5.2f  %4d  %4d  %4d  %4d  %4d  %4d  %5.2f' % (t, x0, x1, y0, y1, w, h, w / max(1, h)))

def stats(a, b, label):
    sel = [r for r in rows if a <= r[0] <= b]
    if not sel:
        print('   %s: no data' % label)
        return
    ws = [r[1] for r in sel]; hs = [r[2] for r in sel]
    print('   %-22s width %3d..%3d   height %3d..%3d' % (label, min(ws), max(ws), min(hs), max(hs)))

print('')
print('=== the shape in each stretch ===')
stats(74.5, 76.9, 'the eggplant')
stats(77.3, 80.9, 'the tomato')
stats(81.0, 84.9, 'the tabby cat')
stats(85.1, 87.9, 'the only god')
