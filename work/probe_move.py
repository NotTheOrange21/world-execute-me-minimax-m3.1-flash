import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/mv'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.3f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

times = [29.2, 30.0, 31.0, 32.0, 33.0, 34.2, 35.0, 36.0, 37.0, 37.4, 37.8, 38.2, 39.0, 40.0, 41.0, 42.0, 43.0, 44.0]
print('=== what moves in the maths verse (diff vs the previous sample) ===')
prev = None
for t in times:
    a = frame(t)
    if prev is not None:
        d = np.abs(a - prev)
        blocks = d.reshape(6, 180, 10, 192).mean(axis=(1, 3))
        thr = max(6.0, blocks.max() * 0.45)
        hot = np.argwhere(blocks > thr)
        locs = []
        for (r, c) in hot:
            locs.append('x' + str(c * 192) + '-' + str((c + 1) * 192) + ',y' + str(r * 180) + '-' + str((r + 1) * 180))
        print('  t=%5.1f  diff mean=%5.2f  max=%5.1f  moving: %s' % (t, d.mean(), d.max(), ' '.join(locs) if locs else '-'))
    prev = a
