import os, wave, numpy as np, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

w = wave.open(ROOT + '/work/audio_mono.wav', 'rb')
n = w.getnframes(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
hop = 256
win = 1024
T0 = 200.0
T1 = 211.0
seg = a[int(T0 * sr):int(T1 * sr)]
nf = (len(seg) - win) // hop
w_h = np.hanning(win)
spec = np.array([np.abs(np.fft.rfft(seg[i * hop:i * hop + win] * w_h)) for i in range(nf)])
freqs = np.fft.rfftfreq(win, 1.0 / sr)
hi = (freqs > 900) & (freqs < 4500)
flux = np.maximum(0, np.diff(spec[:, hi], axis=0)).sum(axis=1)
flux = np.convolve(flux, np.ones(3) / 3, mode='same')
t0 = T0 + win / 2.0 / sr
pk = []
for i in range(2, len(flux) - 2):
    if flux[i] > flux[i - 1] and flux[i] >= flux[i + 1] and flux[i] > flux.max() * 0.10:
        if not pk or (i - pk[-1]) > int(0.10 * sr / hop):
            pk.append(i)
        elif flux[i] > flux[pk[-1]]:
            pk[-1] = i
bg = json.load(open(ROOT + '/beatgrid.json'))
beats = bg['beats']
down = bg['downbeats']
print('vocal onsets in the final section:')
for i in pk:
    t = t0 + i * hop / sr
    near = min(beats, key=lambda b: abs(b - t))
    off = t - near
    bi = beats.index(near)
    dtag = 'DOWNBEAT' if near in down else ''
    tag = 'ON BEAT' if abs(off) < 0.06 else ''
    print('   t=%7.3f  beat#%d %7.3f  %+7.1f ms  barpos=%d/4  %-9s %s' % (t, bi, near, off * 1000, bi % 4 + 1, dtag, tag))
