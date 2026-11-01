import subprocess, numpy as np, os, json
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/num'
os.makedirs(D, exist_ok=True)
bg = json.load(open(ROOT + '/beatgrid.json'))
BEATS = bg['beats']

def frame(t):
    out = os.path.join(D, 'f_%.3f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.4f' % t, '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

print('=== when does each numeral light up? (frame resolution) ===')
targets = [b for b in BEATS if 157.9 < b < 160.5]
print('the beats of the count:', ['%.3f' % b for b in targets])
for k, b in enumerate(targets):
    x = 120 + 280 * k
    row = []
    for dt in [-0.10, -0.05, -0.02, 0.0, 0.02, 0.05, 0.10, 0.20]:
        t = b + dt
        a = frame(t)
        v = a[330:460, x:x + 240].max()
        row.append('%+.2f:%3.0f' % (dt, v))
    print('  numeral %d (beat %.3f):  %s' % (k + 1, b, '  '.join(row)))

print('')
print('=== and the sung word in the caption slot? ===')
for k, b in enumerate(targets):
    x = 120 + 280 * k
    row = []
    for dt in [-0.05, 0.0, 0.05]:
        a = frame(b + dt)
        row.append('%+.2f:%3.0f' % (dt, a[460:530, x:x + 240].max()))
    print('  word %d (beat %.3f):  %s' % (k + 1, b, '  '.join(row)))
