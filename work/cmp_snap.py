import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'output.mp4')
D = os.path.join(ROOT, 'work', 'snapcmp')
pairs = [(33.5, 'frame-00-at-33.5s.png'), (82.0, 'frame-01-at-82s.png'),
         (158.95, 'frame-02-at-158.95s.png'), (205.0, 'frame-03-at-205s.png')]
print('the current build vs the delivered master:')
for t, name in pairs:
    shot = os.path.join(D, name)
    a = np.asarray(Image.open(shot).convert('L')).astype(np.float32)
    ref_p = os.path.join(D, 'ref_%.2f.png' % t)
    if not os.path.exists(ref_p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', ref_p], check=True)
    b = np.asarray(Image.open(ref_p).convert('L')).astype(np.float32)
    if a.shape != b.shape:
        print('   t=%7.2f  SIZE %s vs %s' % (t, a.shape, b.shape))
        continue
    d = np.abs(a - b)
    print('   t=%7.2f  mean |diff| %6.2f   max %5.0f   pixels > 12: %6d (%.2f%%)   corr %5.3f' %
          (t, d.mean(), d.max(), int((d > 12).sum()), (d > 12).mean() * 100,
           float(np.corrcoef(a.ravel()[::7], b.ravel()[::7])[0, 1])))
