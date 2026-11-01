import os, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else "output.mp4")
W, H = 96, 54
raw = subprocess.run(["ffmpeg","-v","error","-i",OUT,"-vf","fps=20,scale=%d:%d"%(W,H),
    "-f","rawvideo","-pix_fmt","gray","-"], capture_output=True).stdout
n = len(raw)//(W*H)
a = np.frombuffer(raw[:n*W*H], dtype=np.uint8).reshape(n,H,W).astype(np.float32).reshape(n,-1)
fps = 20.0
d = np.abs(np.diff(a, axis=0)).mean(axis=1)
ds = np.convolve(d, np.ones(5)/5, mode="same")
# structural change: how different is the frame from 1 second later?
s1 = int(fps)
struct = np.abs(a[s1:] - a[:-s1]).mean(axis=1)
struct = np.convolve(struct, np.ones(5)/5, mode="same")
print("file: %s  (%d frames @ %gfps)" % (os.path.basename(OUT), n, fps))
print("motion: mean|d| = %.3f   mean structural change (1 s apart) = %.3f" % (d.mean(), struct.mean()))
print()
print("  window      |d|      struct(1s)   events/sec   bar")
total_ev = 0
for s in range(0, 210, 15):
    e = min(212, s+15)
    dm = ds[int(s*fps):int(e*fps)]
    sm = struct[int(s*fps):int(e*fps)]
    thr = ds.mean() + 0.9*ds.std()
    cnt = int((sm > thr).sum())
    total_ev += cnt
    print("  %3d-%3ds   %6.2f   %8.2f      %6.2f    %s" % (s, e, dm.mean(), sm.mean(), cnt/15.0, "#"*cnt))
print()
print("  total discrete events (structural):", total_ev)
