import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/num2'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.3f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.4f' % t, '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

ATTACKS = [158.007, 158.477, 158.941, 159.418, 159.835, 160.340]
print('=== the numerals against the measured vocal attacks ===')
for k, at in enumerate(ATTACKS):
    x = 120 + 280 * k
    row = []
    for dt in [-0.06, -0.03, -0.01, 0.0, 0.02, 0.05]:
        a = frame(at + dt)
        row.append('%+.2f:%3.0f' % (dt, a[330:460, x:x + 240].max()))
    print('  numeral %d (attack %.3f):  %s' % (k + 1, at, '  '.join(row)))

print('')
print('=== the running counter: the current number is the bright one ===')
for k, at in enumerate(ATTACKS):
    a = frame(at + 0.12)
    vals = [a[330:460, 120 + 280 * j:360 + 280 * j].max() for j in range(6)]
    print('  just after attack %d:  %s' % (k + 1, ' '.join('%4.0f' % v for v in vals)))

print('')
print('=== the maths: the sheet is empty between the figures ===')
GAPS = [(30.90, 31.0, 'points -> axes'), (32.90, 33.0, 'axes -> circle'),
        (34.10, 34.2, 'circle -> circumference'), (36.90, 37.0, 'circumference -> sine'),
        (38.10, 38.2, 'sine -> tangents'), (39.90, 40.0, 'tangents -> curve')]
for t, nxt, name in GAPS:
    a = frame(t)
    b = frame((t + nxt) / 2)
    print('  %-22s at %.2f the plot area mean=%6.2f   (the figure is gone)' % (name, t, a[300:820, 600:1320].mean()))
