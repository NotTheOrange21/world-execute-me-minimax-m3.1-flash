import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fix'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('RGB')).astype(np.float32)

print('=== 1. where is the white plotter point at the start of the maths verse? ===')
print('   (the point is white; the maths ink is cyan, so white = r ~= b)')
for t in [29.2, 29.6, 30.0, 31.4, 33.4, 37.4, 40.6]:
    a = frame(t)
    reg = a[250:850, 300:1650]
    lum = reg.mean(axis=2)
    whiteness = reg[:, :, 2] - reg[:, :, 0]
    mask = (lum > 170) & (whiteness < 40)
    if mask.sum() > 4:
        ys, xs = np.where(mask)
        print('   t=%5.2f  the white point at (%4d, %4d)  %d px' % (t, xs.mean() + 300, ys.mean() + 250, mask.sum()))
    else:
        print('   t=%5.2f  no white point on the sheet' % t)

print('')
print('=== 2. the counting numerals in the delivered master ===')
ATT = [157.091, 157.550, 158.009, 158.479, 158.943, 159.425]
for k, at in enumerate(ATT):
    x = 120 + 280 * k
    row = []
    for dt in [-0.05, -0.02, 0.0, 0.03, 0.06]:
        a = frame(at + dt)
        row.append('%+.2f:%3.0f' % (dt, a[330:460, x:x + 240].max()))
    print('   numeral %d (attack %.3f):  %s' % (k + 1, at, '  '.join(row)))

print('')
print('=== 3. the tabby cat: the core keeps its shape from 81 to 85 s ===')
for t in [79.0, 79.8, 80.5, 81.5, 82.5, 83.5, 84.5, 85.0, 85.8, 86.5, 87.5]:
    a = frame(t)
    lum = a.mean(axis=2)
    reg = lum[300:800, 600:1320]
    ys, xs = np.where(reg > 120)
    if len(xs) > 20:
        print('   t=%5.2f  the bright core spans x %4d..%4d  y %4d..%4d  (%d px)' %
              (t, xs.min() + 600, xs.max() + 600, ys.min() + 300, ys.max() + 300, len(xs)))
    else:
        print('   t=%5.2f  no bright core' % t)
