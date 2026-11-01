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

print('')
print('=== the counting row in the delivered master (numerals y 330..460, words y 460..530) ===')
for t in [157.5, 158.05, 158.5, 159.0, 159.5, 160.0, 160.4, 161.0]:
    a = frame(t)
    num = [a[330:460, 120 + 280 * k:360 + 280 * k].max() for k in range(6)]
    word = [a[460:530, 120 + 280 * k:360 + 280 * k].max() for k in range(6)]
    print('  t=%6.2f  numerals ' % t + ' '.join('%4.0f' % v for v in num))
    print('             words    ' + ' '.join('%4.0f' % v for v in word))
