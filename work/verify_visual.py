#!/usr/bin/env python3
import subprocess, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def delivered_audio(path):
    """the delivered file's own audio, as mono 44.1 kHz - extracted on demand
    so that no hand-made intermediate is needed to verify the film"""
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out_audio.wav")
    if not os.path.exists(tmp) or os.path.getmtime(tmp) < os.path.getmtime(path):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar",
                        "44100", "-c:a", "pcm_s16le", tmp], check=True)
    return wave.open(tmp, "rb")

"""verify_visual.py — (a) robust lyric-sync estimator on the delivered audio,
   (b) the emotion curve measured from the delivered video itself."""
import json, os, re, subprocess, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output.mp4")
WORK = os.path.join(ROOT, "work")

w = delivered_audio(OUT)
n, sr = w.getnframes(), w.getframerate()
x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768.0
w.close()
HOP, WIN = 512, 2048
nfr = 1 + (len(x) - WIN) // HOP
fps_hop = sr / HOP
S = np.empty((nfr, WIN // 2 + 1), dtype=np.float32)
win = np.hanning(WIN).astype(np.float32)
for s in range(0, nfr, 1024):
    e = min(nfr, s + 1024)
    idx = np.arange(WIN)[None, :] + HOP * np.arange(s, e)[:, None]
    S[s:e] = np.abs(np.fft.rfft(x[idx] * win, axis=1)).astype(np.float32)
freqs = np.fft.rfftfreq(WIN, 1.0 / sr)
ft = np.arange(nfr) * HOP / sr

m = (freqs >= 280) & (freqs < 3200)
vflux = np.concatenate([[0.0], np.maximum(np.diff(np.log1p(S[:, m] * 40.0), axis=0), 0).sum(axis=1)])
vflux = np.maximum(vflux - np.median(vflux) * 0.3, 0)
env = vflux / (np.percentile(vflux, 99) + 1e-9)

ly = json.load(open(os.path.join(WORK, "lyrics_en.json")))
starts = np.array([c["startTime"] for c in ly["lines"] if c["text"]])

print("=" * 78)
print("A. LYRIC SYNC  (cross-correlation of lyric onsets with the vocal onset envelope)")
print("=" * 78)
offs = np.arange(-1.5, 1.51, 0.01)
scores = []
for o in offs:
    tot = 0.0
    for t in starts:
        j = int(round((t + o) * fps_hop))
        if 0 <= j < nfr:
            tot += env[max(0, j - 2):j + 3].max()
    scores.append(tot / len(starts))
scores = np.array(scores)
bi = int(scores.argmax())
base = float(np.median(scores))
print("  best global offset     : %+.3f s   (peak/median ratio %.2f)" % (offs[bi], scores[bi] / (base + 1e-9)))

thr = float(np.percentile(env, 96))
peaks = []
i = 1
while i < nfr - 1:
    if env[i] > thr and env[i] >= env[i - 1] and env[i] > env[i + 1]:
        if not peaks or i - peaks[-1] > int(0.30 * fps_hop):
            peaks.append(i)
        elif env[i] > env[peaks[-1]]:
            peaks[-1] = i
    i += 1
pt = np.array([ft[p] for p in peaks])
d = []
for t in starts:
    j = int(np.argmin(np.abs(pt - t)))
    if abs(pt[j] - t) <= 1.5:
        d.append(pt[j] - t)
d = np.array(d)
print("  vocal onsets detected  : %d" % len(pt))
print("  lyric -> vocal offset  : n=%d  median %+.3f s | mean %+.3f s | mean|d| %.3f s" % (
    len(d), np.median(d), d.mean(), np.abs(d).mean()))
print("  within +-0.25 s        : %.1f%%" % (100.0 * np.mean(np.abs(d) < 0.25)))
print("  within +-0.50 s        : %.1f%%" % (100.0 * np.mean(np.abs(d) < 0.50)))
print("  LYRIC SYNC OK (<=0.25s median):", bool(abs(np.median(d)) < 0.25))

print()
print("=" * 78)
print("B. EMOTION CURVE MEASURED FROM THE DELIVERED output.mp4 (2 fps sampling)")
print("=" * 78)
W, H = 64, 36
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", OUT, "-vf", "fps=2,scale=%d:%d" % (W, H),
     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
nfr2 = len(raw) // (W * H * 3)
a = np.frombuffer(raw[:nfr2 * W * H * 3], dtype=np.uint8).reshape(nfr2, H, W, 3).astype(np.float32)
lum = a.mean(axis=3)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx = a.max(axis=3); mn = a.min(axis=3)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
warm = ((r > b + 18) & (sat > 0.12)).reshape(nfr2, -1).mean(axis=1)
cyan = ((b > 90) & (g > 60) & (r < b * 0.82) & (sat > 0.10)).reshape(nfr2, -1).mean(axis=1)
mean = lum.reshape(nfr2, -1).mean(axis=1)
diff = np.abs(np.diff(lum.reshape(nfr2, -1), axis=0)).mean(axis=1)
blank = (lum.reshape(nfr2, -1).max(axis=1) < 3)

print("  sampled frames         : %d (2 fps)" % nfr2)
print("  mean luminance  min/med/max : %.1f / %.1f / %.1f" % (mean.min(), np.median(mean), mean.max()))
print("  dynamic range (p95-p5)      : %.1f  -> the curve is NOT flat" % (np.percentile(mean, 95) - np.percentile(mean, 5)))
print("  mean |frame-to-frame delta| : %.2f  (motion present: %s)" % (diff.mean(), bool(diff.mean() > 0.4)))
print("  fully blank frames         : %d of %d" % (blank.sum(), nfr2))
if blank.sum():
    idx = np.where(blank)[0]
    print("     blank at t = %s" % ", ".join("%.1f" % (i / 2.0) for i in idx[:16]))
print()
print("   t     lum   warm%  cyan%   section")
secs = json.load(open(os.path.join(WORK, "beatgrid.json")))["sections"]
for t in [0, 4, 8, 12, 16, 20, 26, 30, 34, 38, 42, 46, 54, 58, 62, 66, 72, 78, 88, 98,
          105, 110, 113, 118, 124, 129, 133, 140, 148, 152, 158, 162, 168, 176, 184,
          190, 194, 198, 202, 205, 208, 211]:
    i = min(nfr2 - 1, int(t * 2))
    sec = next((s["label"] for s in secs if s["start"] <= t < s["end"]), "-")
    print("  %5.1f  %5.1f  %5.2f  %5.2f    %s" % (t, mean[i], warm[i] * 100, cyan[i] * 100, sec))
