import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fix'

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('RGB')).astype(np.float32)

# the pen positions from the live probe (world), and where the old hard-coded
# sine curve would have put the point at the same moment
PEN = {29.2: (-0.84, 0.452), 29.6: (0.0, -0.42), 30.0: (0.42, 0.84)}
PL  = {29.2: 0.154, 29.6: 0.462, 30.0: 0.769}
print('=== the plotter point: on the figure, or on the old stand-in sine? ===')
for t, (x, y) in PEN.items():
    a = frame(t)
    nx, ny = 960 + x * 155.15, 540 - y * 155.13
    xx = -3.3 + PL[t] * 6.6
    yy = 0.34 + 0.66 * np.sin(xx * 1.75)
    ox, oy = 960 + xx * 155.15, 540 - yy * 155.13
    def box(cx, cy):
        r = a[int(cy) - 16:int(cy) + 16, int(cx) - 16:int(cx) + 16]
        lum = r.mean(axis=2)
        white = r[:, :, 2] - r[:, :, 0]
        return float(lum.max()), int(((lum > 150) & (white < 60)).sum())
    ln, wn = box(nx, ny)
    lo, wo = box(ox, oy)
    print('   t=%5.2f  the point on the figure at (%4d,%4d): lum %5.0f white %4d px' % (t, nx, ny, ln, wn))
    print('            the old stand-in sine at (%4d,%4d): lum %5.0f white %4d px   %s' %
          (ox, oy, lo, wo, 'the point is NOT on the sine any more' if wn > wo + 20 else 'CHECK'))
