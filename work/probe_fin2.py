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
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('=== brightest columns at t=35 (looking for the vertical axis) ===')
a = frame(35.0)
cols = a[420:700, :].mean(axis=0)
order = sorted(int(c) for c in np.argsort(cols)[::-1][:12])
print('   columns:', order)

print('')
print('=== the axis column over time ===')
for t in [28.0, 30.5, 31.6, 33.5, 35.0, 38.0, 41.0, 42.6, 43.5, 45.0, 47.0]:
    print('   t=%5.2f  col=%5.2f' % (t, frame(t)[420:700, 500:508].mean()))

print('')
print('=== the final flash (the halt now lands on 206.007) ===')
for t in [206.0, 206.3, 207.0, 207.8, 208.2, 208.4, 208.8, 209.4, 210.5]:
    lum = frame(t)
    print('   t=%6.2f  mean=%6.2f  p99=%6.1f  max=%5.0f' % (t, lum.mean(), np.percentile(lum, 99), lum.max()))
