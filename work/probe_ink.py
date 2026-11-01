import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/ink'
os.makedirs(D, exist_ok=True)

groups = [
    ('g0 points', 29.0, 30.30, 30.98),
    ('g1 dimension', 31.0, 32.30, 32.98),
    ('g2 circle', 33.0, 33.70, 34.18),
    ('g3 circumference', 34.2, 35.90, 36.98),
    ('g4 sine', 37.0, 37.70, 38.18),
    ('g5 tangents', 38.2, 39.30, 39.98),
    ('g6 infinity', 40.0, 41.20, 41.98),
    ('g7 limit', 42.0, 42.90, 43.78),
]

def frame(t):
    out = os.path.join(D, 'k_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('RGB')).astype(np.float32)

def ink(a, thr):
    lum = a.mean(axis=2)[300:840, 520:1400]
    r = a[..., 0][300:840, 520:1400]
    g = a[..., 1][300:840, 520:1400]
    b = a[..., 2][300:840, 520:1400]
    cy = (b > thr * 0.7) & (g > thr * 0.45) & (b > r * 1.15)
    return 100 * cy.mean()

base = ink(frame(30.90), 70)
print('baseline (nothing on the sheet) ink%% = %.3f' % base)
print('')
print('  figure               peak t   ink@peak   gone t    ink@gone    delta')
for name, d0, d1, d2 in groups:
    tp = (d0 + d1) / 2.0
    ip = ink(frame(tp), 70)
    ig = ink(frame(d2), 70)
    print('  %-18s %7.2f   %8.3f   %7.2f   %8.3f   %+7.3f' % (name, tp, ip, d2, ig, ip - ig))
