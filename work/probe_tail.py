import os, wave, numpy as np, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

w = wave.open(ROOT + '/work/audio_mono.wav', 'rb')
n = w.getnframes(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
hop, win = 256, 1024
T0, T1 = 161.0, 180.0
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
    if flux[i] > flux[i - 1] and flux[i] >= flux[i + 1] and flux[i] > flux.max() * 0.08:
        if not pk or (i - pk[-1]) > int(0.12 * sr / hop):
            pk.append(i)
        elif flux[i] > flux[pk[-1]]:
            pk[-1] = i
bg = json.load(open(ROOT + '/beatgrid.json'))
BEATS = bg['beats']
LRC = [161.0, 162.0, 163.0, 166.0, 167.0, 169.0, 171.0, 173.0, 175.0, 177.0, 178.0]
print('the vocal onsets from 161 to 180 s, with the LRC line starts:')
for i in pk:
    t = t0 + i * hop / sr
    bi = min(range(len(BEATS)), key=lambda k: abs(BEATS[k] - t))
    near = [x for x in LRC if abs(x - t) < 0.9]
    tag = ''
    if near:
        d = t - near[0]
        tag = '  <-- LRC line %6.2f  (%+6.3f s)' % (near[0], d)
    print('   t=%7.3f  beat %7.3f (%+6.1f ms)%s' % (t, BEATS[bi], (t - BEATS[bi]) * 1000, tag))
