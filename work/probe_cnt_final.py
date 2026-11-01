import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/cnt'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.3f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

ATT = [158.943, 159.425, 159.837, 160.342, 160.783, 161.265]
print('=== the six numbers in the delivered master (each on its own attack) ===')
for k, at in enumerate(ATT):
    x = 120 + 280 * k
    row = []
    for dt in [-0.05, -0.02, 0.0, 0.03, 0.06]:
        a = frame(at + dt)
        row.append('%+.2f:%3.0f' % (dt, a[330:460, x:x + 240].max()))
    print('   number %d (attack %.3f):  %s' % (k + 1, at, '  '.join(row)))

print('')
print('=== the running counter: the number being counted is the bright one ===')
for k, at in enumerate(ATT):
    a = frame(at + 0.12)
    vals = [a[330:460, 120 + 280 * j:360 + 280 * j].max() for j in range(6)]
    print('   just after number %d:  %s' % (k + 1, ' '.join('%4.0f' % v for v in vals)))

print('')
print('=== nothing is left from the old position (157.1 - 159.4) ===')
for t in [157.10, 157.55, 158.01, 158.48, 158.94]:
    a = frame(t)
    strip = a[330:460, 120:1740]
    print('   t=%7.3f  the count row max %3.0f  (nothing until the word is sung)' % (t, strip.max()))
