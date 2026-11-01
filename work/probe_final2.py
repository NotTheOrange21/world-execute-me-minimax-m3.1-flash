import subprocess, numpy as np, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT = ROOT + '/output.mp4'
D = ROOT + '/work/fin3'
os.makedirs(D, exist_ok=True)

def frame(t):
    out = os.path.join(D, 'f_%.3f.png' % t)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', OUT, '-frames:v', '1', out], check=True)
    return np.asarray(Image.open(out).convert('L')).astype(np.float32)

# the axes are static in screen space while the lattice pulses with the beat, so
# the minimum over time isolates them
times = [33.5, 34.0, 34.6, 35.2, 36.0, 38.0, 38.6, 39.4, 41.0, 41.6, 42.6, 45.0]
stack = np.stack([frame(t)[430:700, :] for t in times])
prof = stack.min(axis=0).mean(axis=0)
print('=== the y-axis, isolated as the darkest-frame profile ===')
for x in range(470, 545, 3):
    tag = ' <== the axis' if 495 <= x <= 510 else ''
    print('   x=%4d  %6.2f%s' % (x, prof[x], tag))
axis = prof[496:513].mean()
near = np.median(np.concatenate([prof[430:470], prof[530:570]]))
print('   axis band %.2f  vs neighbours %.2f  -> %s' % (axis, near, 'THE AXES ARE ON THE SHEET' if axis > near * 1.25 else 'not detected'))

print('')
print('=== the final caption band ===')
for t in [205.9, 206.02, 206.1, 206.3]:
    a = frame(t)
    print('   t=%6.2f  caption band max=%5.0f' % (t, a[880:975, 200:1720].max()))
