import os, wave, numpy as np, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

w = wave.open(ROOT + '/work/audio_mono.wav', 'rb')
n = w.getnframes(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
hop = 512
win = 2048
T0 = 204.0
T1 = 211.0
seg = a[int(T0 * sr):int(T1 * sr)]
nf = (len(seg) - win) // hop
w_h = np.hanning(win)
spec = np.array([np.abs(np.fft.rfft(seg[i * hop:i * hop + win] * w_h)) for i in range(nf)])
freqs = np.fft.rfftfreq(win, 1.0 / sr)
band = (freqs > 700) & (freqs < 3800)
rms = np.sqrt((spec[:, band] ** 2).sum(axis=1))
t0 = T0 + win / 2.0 / sr
bg = json.load(open(ROOT + '/beatgrid.json'))
beats = bg['beats']
print('vocal-band RMS, %d-%d s:' % (T0, T1))
for i in range(0, nf, 3):
    t = t0 + i * hop / sr
    if t < 205.8:
        continue
    if t > T1:
        break
    near = min(beats, key=lambda b: abs(b - t))
    bi = beats.index(near)
    mark = ''
    if abs(t - near) < 0.12:
        mark = ' <- beat %d bar %d/4' % (bi, bi % 4 + 1)
    bar = '#' * int(rms[i] / rms.max() * 46)
    print('   t=%7.3f  rms=%6.4f %-46s%s' % (t, rms[i], bar, mark))
