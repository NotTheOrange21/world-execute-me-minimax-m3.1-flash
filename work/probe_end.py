import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fin5'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('=== the ending: the last light on the beat ===')
best = (0, 0)
for t in [207.9, 208.0, 208.1, 208.2, 208.225, 208.3, 208.4, 208.5, 208.6, 208.8]:
    lum = frame(t)
    m = float(lum.mean())
    if m > best[1]:
        best = (t, m)
    print('   t=%6.3f  mean=%6.2f' % (t, m))
print('   peak at %.3f s - the beat at 208.225' % best[0])

print('')
print('=== the maths: the sheet is empty between figures ===')
for t in [30.8, 32.8, 34.1, 36.9, 38.1, 39.9, 41.9, 43.7, 44.5]:
    a = frame(t)
    print('   t=%5.2f  the plot area (x 600..1320, y 300..820) mean=%6.2f' % (t, a[300:820, 600:1320].mean()))
