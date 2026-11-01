import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fin'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('RGB')).astype(np.float32)

print('=== 1. the axes stay on the sheet (vertical axis column x=600..608, y 430..700) ===')
base = frame(30.50)[430:700, 600:608].mean()
print('   baseline before the axes are drawn (30.50): %5.2f' % base)
for t in [31.60, 35.00, 38.00, 41.00, 42.60, 43.50]:
    v = frame(t)[430:700, 600:608].mean()
    print('   t=%5.2f  axis column %5.2f   %s' % (t, v, 'AXES PRESENT' if v > base * 1.6 else 'gone'))

print('')
print('=== 2. the counting row: six numeral slots ===')
SLOTS = [120, 400, 680, 960, 1240, 1520]
for t in [157.6, 158.2, 159.0, 159.6, 160.4, 161.0]:
    a = frame(t)
    vals = [a[400:540, x:x + 240].max() for x in SLOTS]
    print('   t=%6.2f  ' % t + ' '.join('%4.0f' % v for v in vals))

print('')
print('=== 3. the final word and the halt ===')
for t in [204.0, 205.5, 206.05, 206.5, 207.0, 208.0, 209.3, 211.0]:
    a = frame(t)
    lum = a.mean(axis=2)
    print('   t=%6.2f  mean=%6.2f  p99=%6.1f  max=%5.0f' % (t, lum.mean(), np.percentile(lum, 99), lum.max()))
