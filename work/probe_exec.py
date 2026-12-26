import os, wave, numpy as np, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

w = wave.open(ROOT + '/work/audio_mono.wav', 'rb')
n = w.getnframes(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
hop, win = 256, 1024
T0, T1 = 146.0, 166.0
seg = a[int(T0 * sr):int(T1 * sr)]
nf = (len(seg) - win) // hop
wh = np.hanning(win)
spec = np.array([np.abs(np.fft.rfft(seg[i * hop:i * hop + win] * wh)) for i in range(nf)])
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
BEATS = bg['beats']
print('the vocal onsets from 146 to 166 s (with the beat grid):')
prev = None
for i in pk:
    t = t0 + i * hop / sr
    bi = min(range(len(BEATS)), key=lambda k: abs(BEATS[k] - t))
    gap = (t - prev) if prev else 0
    print('   t=%7.3f  beat %7.3f (%+6.1f ms)  bar %d/4   gap %5.3f %s' %
          (t, BEATS[bi], (t - BEATS[bi]) * 1000, bi % 4 + 1, gap,
           '<< 2 beats' if abs(gap - 0.923) < 0.08 else ''))
    prev = t
