#!/usr/bin/env python3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

"""measure_motion.py — count discrete animation events per window in output.mp4."""
import os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else "output.mp4")

W, H = 96, 54
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", OUT, "-vf", "fps=20,scale=%d:%d" % (W, H),
     "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
n = len(raw) // (W * H)
a = np.frombuffer(raw[:n * W * H], dtype=np.uint8).reshape(n, H, W).astype(np.float32)
lum = a.reshape(n, -1)
fps = 20.0

d = np.abs(np.diff(lum, axis=0)).mean(axis=1)          # frame-to-frame change
d = np.convolve(d, np.ones(5) / 5, mode="same")          # smooth 0.25 s
thr = d.mean() + 0.9 * d.std()
peaks = []
i = 1
while i < len(d) - 1:
    if d[i] > thr and d[i] >= d[i - 1] and d[i] > d[i + 1]:
        if not peaks or (i - peaks[-1]) > fps * 0.55:
            peaks.append(i)
        elif d[i] > d[peaks[-1]]:
            peaks[-1] = i
    i += 1
pt = np.array(peaks) / fps
print("file: %s   sampled %d frames @ %gfps" % (os.path.basename(OUT), n, fps))
print("mean |frame delta| = %.3f   peak threshold = %.3f" % (d.mean(), thr))
print()
print("  window      events   mean|delta|   max|delta|")
for s in range(0, 210, 15):
    e = min(212, s + 15)
    m = (pt >= s) & (pt < e)
    dm = d[int(s * fps):int(e * fps)]
    bar = "#" * int(m.sum())
    print("  %3d-%3ds   %6d   %9.2f   %9.2f   %s" % (s, e, m.sum(), dm.mean(), dm.max(), bar))
print()
tot = len(pt)
first = ((pt >= 0) & (pt < 30)).sum()
rest = ((pt >= 30)).sum()
print("TOTAL events: %d | opening 0-30s: %d (%.2f / 10s) | 30s-end: %d (%.2f / 10s)" % (
    tot, first, first / 3.0, rest, rest / (len(pt) and (pt[-1] - 30) / 10.0 or 1)))
