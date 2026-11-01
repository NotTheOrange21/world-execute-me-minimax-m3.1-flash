import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fin2'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.2f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('=== the counting row: six numeral slots, x = 120+280*k, y 400..560 ===')
SLOTS = [120 + 280 * k for k in range(6)]
for t in [157.5, 158.05, 158.5, 159.0, 159.5, 160.0, 160.4, 161.0]:
    a = frame(t)
    vals = [a[395:555, x:x + 240].max() for x in SLOTS]
    bars = ''.join('#' if v > 200 else ('+' if v > 120 else '.') for v in vals)
    print('   t=%6.2f  ' % t + ' '.join('%4.0f' % v for v in vals) + '   ' + bars)

print('')
print('=== the same row in a frame with no count (control) ===')
for t in [154.0, 162.5, 165.0]:
    a = frame(t)
    vals = [a[395:555, x:x + 240].max() for x in SLOTS]
    print('   t=%6.2f  ' % t + ' '.join('%4.0f' % v for v in vals))
