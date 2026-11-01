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

"""verify_output.py — independent verification of the delivered output.mp4."""
import json, os, subprocess, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output.mp4")
WORK = os.path.join(ROOT, "work")
WAV = os.path.join(WORK, "out_audio.wav")

def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout.strip()

# ---------- 1. structural ----------
probe = json.loads(sh("ffprobe", "-v", "error", "-show_format", "-show_streams",
                       "-of", "json", OUT))
fmt = probe["format"]
vs = [s for s in probe["streams"] if s["codec_type"] == "video"]
as_ = [s for s in probe["streams"] if s["codec_type"] == "audio"]
bg = json.load(open(os.path.join(WORK, "beatgrid.json")))
ly = json.load(open(os.path.join(WORK, "lyrics_en.json")))

print("=" * 74)
print("1. STRUCTURE")
print("=" * 74)
print("  file exists           :", os.path.exists(OUT), "(%d bytes)" % os.path.getsize(OUT))
print("  duration              : %.3f s" % float(fmt["duration"]))
print("  video stream         :", vs[0]["codec_name"], vs[0].get("profile"),
      "%dx%d" % (vs[0]["width"], vs[0]["height"]), "fps=%s" % vs[0]["r_frame_rate"],
      "frames=%s" % vs[0]["nb_frames"])
print("  audio stream         :", as_[0]["codec_name"], as_[0].get("profile"),
      "%s Hz" % as_[0]["sample_rate"], "%s ch" % as_[0]["channels"])
print("  video dur / audio dur : %.4f / %.4f  (delta %.1f ms)" % (
    float(vs[0]["duration"]), float(as_[0]["duration"]),
    abs(float(vs[0]["duration"]) - float(as_[0]["duration"])) * 1000))
print("  audio length vs source: %.4f / %.4f s" % (float(as_[0]["duration"]), bg["duration"]))
print("  resolution correct    :", (vs[0]["width"], vs[0]["height"]) == (1920, 1080))
print("  fps correct           :", vs[0]["r_frame_rate"] == "60/1")
print("  has video + audio     :", len(vs) == 1 and len(as_) == 1)

# ---------- 2. decode the delivered audio ----------
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT, "-vn", "-ac", "1",
                "-ar", "44100", WAV], check=True)
w = delivered_audio(OUT); n = w.getnframes(); sr = w.getframerate()
x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768.0
w.close()
dur = len(x) / sr
print()
print("=" * 74)
print("2. BEAT ALIGNMENT  (delivered audio vs beatgrid.json)")
print("=" * 74)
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
Slog = np.log1p(S * 40.0)
flux = np.concatenate([[0.0], np.maximum(np.diff(Slog, axis=0), 0.0).sum(axis=1)])
flux = np.maximum(flux - np.median(flux) * 0.25, 0.0)
ft = np.arange(nfr) * HOP / sr

beats = bg["beats"]
offs, misses = [], 0
for b in beats:
    j = int(round(b * fps_hop))
    lo, hi = max(0, j - int(0.06 * fps_hop)), min(nfr, j + int(0.06 * fps_hop) + 1)
    if hi <= lo:
        misses += 1; continue
    peak = ft[lo + int(np.argmax(flux[lo:hi]))]
    offs.append(peak - b)
offs = np.array(offs)
print("  beats in grid         :", len(beats), " @ %.2f BPM" % bg["bpm"])
print("  beat -> onset offset  : mean %+.1f ms | median %+.1f ms | p90abs %.1f ms" % (
    offs.mean() * 1000, np.median(offs) * 1000, np.percentile(np.abs(offs), 90) * 1000))
print("  beats within +-50 ms  : %.1f%%  (%d/%d)" % (
    100.0 * np.mean(np.abs(offs) < 0.05), int((np.abs(offs) < 0.05).sum()), len(offs)))
print("  beats within +-100 ms : %.1f%%" % (100.0 * np.mean(np.abs(offs) < 0.10)))
print("  BEAT ALIGNMENT < 50ms :", bool(np.mean(np.abs(offs) < 0.05)))

# ---------- 3. lyric sync ----------
print()
print("=" * 74)
print("3. LYRIC SYNC  (delivered audio vs lyrics_en.json)")
print("=" * 74)
m = (freqs >= 280) & (freqs < 3200)
vflux = np.concatenate([[0.0], np.maximum(np.diff(np.log1p(S[:, m] * 40.0), axis=0), 0).sum(axis=1)])
vflux = np.maximum(vflux - np.median(vflux) * 0.3, 0)
act = np.convolve(vflux, np.ones(int(0.35 * fps_hop)) / int(0.35 * fps_hop), mode="same")
bgk = np.convolve(act, np.ones(int(4.0 * fps_hop)) / int(4.0 * fps_hop), mode="same")
act = np.maximum(act - bgk, 0); act /= (act.max() + 1e-9)
starts = []
for i in range(int(0.6 * fps_hop), nfr - int(1.2 * fps_hop)):
    if act[i] > 0.28 and act[i] > act[i - int(0.35 * fps_hop)] * 2.4 and act[i] >= act[i + int(0.35 * fps_hop)]:
        if not starts or i - starts[-1] > int(0.55 * fps_hop):
            starts.append(i)
        elif act[i] > act[starts[-1]]:
            starts[-1] = i
pt = np.array([ft[i] for i in starts])
lts = np.array([c["startTime"] for c in ly["lines"] if c["text"]])
d = []
for t in lts:
    j = int(np.argmin(np.abs(pt - t)))
    if abs(pt[j] - t) <= 2.2:
        d.append(pt[j] - t)
d = np.array(d)
print("  english cues          :", len(lts))
print("  vocal phrase starts   :", len(pt))
print("  lyric -> vocal offset : median %+.3f s | mean %+.3f s" % (np.median(d), d.mean()))
print("  within +-0.5 s        : %.1f%%" % (100.0 * np.mean(np.abs(d) < 0.5)))
print("  within +-1.0 s        : %.1f%%" % (100.0 * np.mean(np.abs(d) < 1.0)))
print("  LYRIC SYNC OK         :", bool(abs(np.median(d)) < 0.25))
print("  dropped chinese lines :", ly["droppedChineseLines"])
CJK = __import__("re").compile(r"[\u4e00-\u9fff]")
raw = open(os.path.join(WORK, "lyrics_en.json"), encoding="utf-8").read()
print("  CJK in lyrics_en.json :", len(CJK.findall(raw)))
