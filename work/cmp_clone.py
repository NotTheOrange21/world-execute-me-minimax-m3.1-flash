import subprocess, numpy as np, os
from PIL import Image
A = '/Users/chenzhiming/world.execute (me)-v2/output.mp4'          # the delivered master
B = '/tmp/mvclone/repo/output.mp4'                                  # rebuilt from a fresh clone
D = '/tmp/mvclone/repo/work/cmp'
os.makedirs(D, exist_ok=True)
def grab(src, t, name):
    p = os.path.join(D, name)
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', p], check=True)
    return np.asarray(Image.open(p).convert('L')).astype(np.float32)
print('the delivered master vs the film rebuilt from a fresh clone:')
for t in [12.0, 33.5, 45.0, 72.0, 82.0, 96.0, 129.5, 158.95, 178.0, 205.9]:
    a = grab(A, t, 'a_%.2f.png' % t)
    b = grab(B, t, 'b_%.2f.png' % t)
    if a.shape != b.shape:
        print('   t=%7.2f  the sizes differ %s vs %s' % (t, a.shape, b.shape)); continue
    d = np.abs(a - b)
    corr = float(np.corrcoef(a.ravel()[::11], b.ravel()[::11])[0, 1])
    print('   t=%7.2f  mean |diff| %5.2f   pixels > 24: %6d (%5.2f%%)   correlation %6.4f' %
          (t, d.mean(), int((d > 24).sum()), (d > 24).mean() * 100, corr))
