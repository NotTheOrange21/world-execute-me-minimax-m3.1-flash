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

# the y-axis sits at x~500; the background lattice draws vertical lines every
# 120 px, so the axis is isolated as the excess over the neighbouring columns
print('=== the y-axis line (x 496..512), excess over the neighbouring columns ===')
for t in [28.0, 30.5, 31.6, 33.5, 35.0, 38.0, 41.0, 42.6, 43.5, 45.0, 47.0]:
    a = frame(t)
    band = a[430:700, 496:513].mean()
    nb = np.median(np.concatenate([a[430:700, 430:470].mean(axis=1), a[430:700, 530:570].mean(axis=1)]))
    print('   t=%5.2f  axis=%5.2f  neighbours=%5.2f  excess=%+6.2f' % (t, band, nb, band - nb))

print('')
print('=== the x-axis line (y 830..845), excess over the neighbouring rows ===')
for t in [28.0, 30.5, 31.6, 33.5, 35.0, 38.0, 41.0, 42.6, 43.5, 45.0, 47.0]:
    a = frame(t)
    band = a[828:848, 560:1280].mean()
    nb = np.median(np.concatenate([a[790:810, 560:1280].mean(axis=1), a[866:886, 560:1280].mean(axis=1)]))
    print('   t=%5.2f  axis=%5.2f  neighbours=%5.2f  excess=%+6.2f' % (t, band, nb, band - nb))
