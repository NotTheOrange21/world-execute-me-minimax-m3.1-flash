import subprocess, numpy as np, os, json
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fin3'
os.makedirs(D, exist_ok=True)
bg = json.load(open(ROOT + '/beatgrid.json'))
BEATS = bg['beats']

def frame(t):
    out = os.path.join(D, 'f_%.3f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('=== 1. the axes stay on the sheet (y-axis at x 496..512, vs its neighbours) ===')
for t in [28.0, 30.5, 31.6, 33.5, 35.0, 38.0, 41.0, 42.6, 43.5, 45.0, 46.8]:
    a = frame(t)
    band = a[430:700, 496:513].mean()
    nb = np.median(np.concatenate([a[430:700, 430:470].mean(axis=1), a[430:700, 530:570].mean(axis=1)]))
    print('   t=%5.2f  axis=%6.2f  bg=%6.2f  excess=%+6.2f  %s' % (t, band, nb, band - nb, 'AXES' if band - nb > 3 else '-'))

print('')
print('=== 2. the counting row ===')
SLOTS = [120 + 280 * k for k in range(6)]
for t in [157.5, 158.05, 158.5, 159.0, 159.5, 160.0, 160.4]:
    a = frame(t)
    vals = [a[395:555, x:x + 240].max() for x in SLOTS]
    print('   t=%6.2f  ' % t + ' '.join('%4.0f' % v for v in vals) + '   ' + ''.join('#' if v > 200 else ('+' if v > 120 else '.') for v in vals))

print('')
print('=== 3. the ending: the last light on the grid ===')
print('   beats after the halt:', ['%.3f' % b for b in BEATS if 205.9 < b < 210.0])
best = (0, 0)
for t in [207.9, 208.0, 208.1, 208.2, 208.225, 208.3, 208.4, 208.5, 208.6, 208.8]:
    lum = frame(t)
    m = float(lum.mean())
    if m > best[1]:
        best = (t, m)
    print('   t=%6.3f  mean=%6.2f  p99=%6.1f' % (t, m, np.percentile(lum, 99)))
print('   peak at %.3f s (the beat at 208.225)' % best[0])

print('')
print('=== 4. the final caption frame ===')
for t in [205.9, 206.05, 206.2]:
    a = frame(t)
    band = a[880:975, 200:1720]
    print('   t=%6.2f  caption band max=%5.0f  (the caption is on screen)' % (band.max(),))
