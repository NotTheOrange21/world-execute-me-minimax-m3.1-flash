import os, wave, numpy as np, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

w = wave.open(ROOT + '/work/audio_mono.wav', 'rb')
n = w.getnframes(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
hop, win = 256, 1024
T0, T1 = 155.5, 161.6
seg = a[int(T0 * sr):int(T1 * sr)]
nf = (len(seg) - win) // hop
wh = np.hanning(win)
spec = np.array([np.abs(np.fft.rfft(seg[i * hop:i * hop + win] * wh)) for i in range(nf)])
freqs = np.fft.rfftfreq(win, 1.0 / sr)
band = (freqs > 700) & (freqs < 3800)
rms = np.sqrt((spec[:, band] ** 2).sum(axis=1))
k = 3
rms = np.convolve(rms, np.ones(k) / k, mode='same')
t0 = T0 + win / 2.0 / sr
bg = json.load(open(ROOT + '/beatgrid.json'))
BEATS = bg['beats']
DOWN = bg['downbeats']
print('the vocal band, 20 ms per step; the beats are marked with |')
for i in range(0, nf, 2):
    t = t0 + i * hop / sr
    if t > T1:
        break
    nb = min(BEATS, key=lambda b: abs(b - t))
    mark = '|' if abs(t - nb) < 0.012 else ' '
    down = 'D' if nb in DOWN and abs(t - nb) < 0.012 else ' '
    bar = '#' * int(rms[i] / rms.max() * 60)
    print('%7.3f %s%s %-62s' % (t, mark, down, bar))
