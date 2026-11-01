import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NEW = ROOT + '/output.mp4'
OLD = ROOT + '/work/prev_output.mp4'
D = ROOT + '/work/axdiff'
os.makedirs(D, exist_ok=True)

def frame(path, t, tag):
    out = os.path.join(D, tag + '_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', path, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('=== the axes: the old master (axes left on the sheet) against the new one ===')
for t in [32.2, 33.4, 34.6, 36.0, 38.6, 42.6]:
    a = frame(OLD, t, 'old')
    b = frame(NEW, t, 'new')
    d = np.abs(a - b)
    print('   t=%5.1f  mean|old-new| = %6.2f   pixels over 40: old=%6d new=%6d' %
          (t, d.mean(), (a > 40).sum(), (b > 40).sum()))
