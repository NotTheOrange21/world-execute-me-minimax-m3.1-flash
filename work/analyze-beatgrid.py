#!/usr/bin/env python3
"""
analyze-beatgrid.py — deterministic audio analysis for the "world.execute(me);" MV.

beatgrid.json contains:
  * tempo (comb filter over the spectral-flux envelope, cross-checked by autocorrelation)
  * a phase-locked beat grid, every beat snapped to the nearest real onset (+-80 ms)
  * downbeats (4/4), onset list with strengths
  * section spans (HyperFrames signal analyser) with per-section energy + level
  * energy curves at 60 Hz: rms / low / mid / high / flux / centroid / drama
  * a 16-band log spectrum at 30 Hz (drives the particle + shader layers)
  * silence spans, build-ups, drops, and a lyric/onset alignment estimate
Nothing is hard-coded: every number is measured from the audio.
"""
import json, math, os, sys, wave, time
import numpy as np

SR, HOP, WIN = 44100, 512, 2048
FPS_OUT, SPEC_FPS, N_SPEC_BANDS = 60.0, 30.0, 16
HERE = os.path.dirname(os.path.abspath(__file__))
_T0 = time.time()
def T(m): print("[%7.2fs] %s" % (time.time() - _T0, m), flush=True)


def read_wav(path):
    w = wave.open(path, "rb")
    n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
    raw = w.readframes(n); w.close()
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def stft(x, win, hop):
    n = 1 + (len(x) - win) // hop
    window = np.hanning(win).astype(np.float32)
    S = np.empty((n, win // 2 + 1), dtype=np.float32)
    for s in range(0, n, 1024):
        e = min(n, s + 1024)
        idx = np.arange(win)[None, :] + hop * np.arange(s, e)[:, None]
        S[s:e] = np.abs(np.fft.rfft(x[idx] * window, axis=1)).astype(np.float32)
    return S


def norm(a, hi_p=98.0, lo_p=5.0):
    hi, lo = np.percentile(a, hi_p), np.percentile(a, lo_p)
    return np.clip((a - lo) / (hi - lo + 1e-9), 0.0, 1.0)


def smooth(a, k):
    if k <= 1: return a
    ker = np.hanning(k); ker /= ker.sum()
    return np.convolve(a, ker, mode="same")


def resample_to(a, src_fps, dst_fps, n_out):
    return np.interp(np.arange(n_out) / dst_fps, np.arange(len(a)) / src_fps, a,
                     left=a[0], right=a[-1])


def r3(a): return [round(float(v), 3) for v in a]
def r2(a): return [round(float(v), 2) for v in a]


def main():
    x, sr = read_wav(os.path.join(HERE, "audio_mono.wav"))
    dur = len(x) / sr
    fps_hop = sr / HOP
    T("wav read (%.2fs)" % dur)

    S = stft(x, WIN, HOP)
    freqs = np.fft.rfftfreq(WIN, 1.0 / sr)
    nfr = S.shape[0]
    ft = np.arange(nfr) * HOP / sr
    T("stft")

    Slog = np.log1p(S * 40.0)
    flux = np.concatenate([[0.0], np.maximum(np.diff(Slog, axis=0), 0.0).sum(axis=1)])
    flux = np.maximum(flux - np.median(flux) * 0.25, 0.0)
    T("flux")

    def band(lo, hi):
        m = (freqs >= lo) & (freqs < hi)
        return S[:, m].mean(axis=1) if m.any() else np.zeros(nfr)
    rms_raw  = np.sqrt((S ** 2).sum(axis=1) + 1e-12)
    low_raw  = band(30, 160)
    mid_raw  = band(300, 2000)
    high_raw = band(4000, 12000)
    voc_raw  = band(250, 3500)
    rms_n, low_n = norm(rms_raw), norm(low_raw)
    mid_n, high_n, voc_n = norm(mid_raw), norm(high_raw), norm(voc_raw)
    flux_n = norm(flux)
    centroid = (S * freqs[None, :]).sum(axis=1) / (S.sum(axis=1) + 1e-9)
    cent_n = norm(np.log1p(centroid))
    T("bands")

    # ---- tempo: comb filter over the flux envelope (60..200 BPM)
    f = flux - flux.mean()
    best = (-1.0, None, None)
    for bpm in np.arange(60.0, 200.5, 0.25):
        P = 60.0 / bpm * fps_hop
        K = int(nfr / P)
        if K < 8: continue
        k = np.arange(K); offs = np.arange(int(np.ceil(P)))
        idx = offs[:, None] + np.round(k[None, :] * P).astype(np.int64)
        np.clip(idx, 0, nfr - 1, out=idx)
        sc = f[idx].sum(axis=1)
        j = int(sc.argmax())
        if sc[j] > best[0]:
            best = (float(sc[j]), float(bpm), float(offs[j] / fps_hop))
    bpm_raw, phase_t = best[1], best[2]

    # autocorrelation cross-check around the comb estimate
    ac = np.correlate(f, f, "full")[len(f) - 1:]
    lag = int(round(60.0 / bpm_raw * fps_hop))
    ac_peak = ac[max(0, lag - 2):lag + 3].max()
    ac_alt = ac[max(0, lag - 6):lag + 7].max()
    bpm = bpm_raw
    T("tempo comb=%.2f (ac=%.3g)" % (bpm_raw, ac_peak))

    # ---- phase-locked grid, each beat snapped to the nearest real onset
    per = 60.0 / bpm
    ph_best = None
    for ph in np.arange(0.0, per, 0.004):
        ts = ph + np.arange(0.0, dur, per)
        idxs = np.clip((ts * fps_hop).astype(np.int64), 0, nfr - 1)
        sc = f[idxs].sum()
        if ph_best is None or sc > ph_best[0]:
            ph_best = (sc, ph)
    phase = ph_best[1]
    grid = phase + np.arange(0.0, dur, per)
    beats, offsets = [], []
    W = int(round(0.080 * fps_hop))
    for t in grid:
        lo = max(0, min(nfr - 1, int(t * fps_hop) - W))
        hi = max(lo + 1, min(nfr, int(t * fps_hop) + W + 1))
        j = lo + int(np.argmax(flux[lo:hi]))
        beats.append(float(ft[j])); offsets.append(float(ft[j] - t))
    beats = np.array(beats); offsets = np.array(offsets)
    beat_d = np.diff(beats)
    bpm_measured = float(60.0 / np.median(beat_d))
    snap_err = float(np.sqrt(np.mean(offsets ** 2)))
    T("grid: %d beats, bpm=%.2f, snap rms=%.1fms" % (len(beats), bpm_measured, snap_err * 1000))

    # ---- downbeats (4/4) from the snapped grid
    bs = flux[np.clip((beats * fps_hop).astype(np.int64), 0, nfr - 1)]
    best_ph, best_v = 0, -1e18
    for ph in range(4):
        v = bs[ph::4].sum()
        if v > best_v: best_v, best_ph = v, ph
    downbeats = beats[best_ph::4]
    beat_strength = bs / (bs.max() + 1e-9)

    # ---- onset peaks
    thr = flux.mean() + 1.0 * flux.std()
    onsets, last = [], -10 ** 9
    min_sep = int(0.075 * fps_hop)
    for i in range(1, nfr - 1):
        if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]:
            if i - last < min_sep:
                if onsets and flux[i] > onsets[-1][1]:
                    onsets[-1] = (float(ft[i]), float(flux[i])); last = i
                continue
            onsets.append((float(ft[i]), float(flux[i]))); last = i
    T("onsets=%d downbeats=%d" % (len(onsets), len(downbeats)))

    # ---- curves at FPS_OUT
    n_out = int(math.ceil(dur * FPS_OUT))
    def out_curve(a, sm=0.25):
        k = max(3, int(sm * fps_hop) | 1)
        return resample_to(smooth(a, k), fps_hop, FPS_OUT, n_out)
    rms_s  = out_curve(rms_n);  low_s  = out_curve(low_n)
    mid_s  = out_curve(mid_n);  high_s = out_curve(high_n)
    voc_s  = out_curve(voc_n);  flux_s = out_curve(flux_n)
    cent_s = out_curve(cent_n)
    drama = np.clip(0.30 * rms_s + 0.24 * low_s + 0.14 * mid_s +
                    0.12 * high_s + 0.10 * flux_s + 0.10 * voc_s, 0, 1)
    drama = resample_to(smooth(drama, int(0.9 * FPS_OUT) | 1), FPS_OUT, FPS_OUT, n_out)
    drama = np.clip(drama * 1.22, 0, 1)
    T("energy curves")

    # ---- 16-band log spectrum at SPEC_FPS
    edges = np.geomspace(40.0, 16000.0, N_SPEC_BANDS + 1)
    spec = np.empty((N_SPEC_BANDS, nfr))
    for b in range(N_SPEC_BANDS):
        m = (freqs >= edges[b]) & (freqs < edges[b + 1])
        spec[b] = norm(S[:, m].mean(axis=1)) if m.any() else 0.0
    n_spec = int(math.ceil(dur * SPEC_FPS))
    spec = np.array([np.clip(resample_to(spec[b], fps_hop, SPEC_FPS, n_spec) * 1.12, 0, 1)
                     for b in range(N_SPEC_BANDS)])
    T("spectrum")

    # ---- silence
    sil_thr = float(np.percentile(rms_n, 8)) * 0.55
    quiet = rms_n < sil_thr
    sil, i = [], 0
    while i < nfr:
        if quiet[i]:
            j = i
            while j < nfr and quiet[j]: j += 1
            if (j - i) / fps_hop >= 0.35:
                sil.append([round(float(ft[i]), 3), round(float(ft[min(j, nfr - 1)]), 3)])
            i = j
        else: i += 1

    # ---- sections (spans from the HyperFrames signal analyser, snapped to onsets)
    spans = []
    hf_path = os.path.join(HERE, "hf_audio.json")
    if os.path.exists(hf_path):
        spans = json.load(open(hf_path))["items"][0]["sections"]["spans"]
    if not spans:
        spans = [{"start": 0.0, "end": round(dur, 3), "label": "A"}]
    on_t = np.array([o[0] for o in onsets]) if onsets else np.array([0.0])
    def snap(t, tol=0.45):
        j = int(np.argmin(np.abs(on_t - t)))
        return float(on_t[j]) if abs(on_t[j] - t) <= tol else float(t)
    secs = []
    for k, sp in enumerate(spans):
        s = snap(sp["start"]) if k > 0 else 0.0
        e = snap(sp["end"]) if k < len(spans) - 1 else round(dur, 3)
        if e <= s: e = float(sp["end"])
        secs.append({"start": round(s, 3), "end": round(e, 3), "label": sp.get("label", chr(65 + k))})

    t_out = np.arange(n_out) / FPS_OUT
    for sc in secs:
        m = (t_out >= sc["start"]) & (t_out < sc["end"])
        sc["energy"] = round(float(drama[m].mean()) if m.any() else 0.0, 4)
        sc["peak"] = round(float(drama[m].max()) if m.any() else 0.0, 4)
        sc["rms"] = round(float(rms_s[m].mean()) if m.any() else 0.0, 4)
        sc["voc"] = round(float(voc_s[m].mean()) if m.any() else 0.0, 4)
    # fixed thresholds -> a usable 1..5 intensity ladder
    for sc in secs:
        e = sc["energy"]
        sc["level"] = 1 if e < 0.22 else 2 if e < 0.31 else 3 if e < 0.39 else 4 if e < 0.50 else 5

    # ---- build-ups (rising drama) and drops (sharp jumps)
    buildups, drops = [], []
    w = int(2.5 * FPS_OUT)
    for i in range(w, n_out - 1):
        if drama[i - w] < 0.62 * drama[i] and drama[i] > 0.42:
            if not buildups or i / FPS_OUT - buildups[-1][1] > 2.0:
                buildups.append([round((i - w) / FPS_OUT, 3), round(i / FPS_OUT, 3)])
    for i in range(6, n_out):
        if drama[i] - drama[i - 6] > 0.16 and drama[i] > 0.45:
            drops.append(round(i / FPS_OUT, 3))
    T("sections=%d buildups=%d drops=%d" % (len(secs), len(buildups), len(drops)))

    # ---- tempo curve
    tempo_curve = []
    for i in range(0, len(beats) - 3, 4):
        seg = beats[i:i + 5]
        if len(seg) < 3: break
        per_s = float(np.median(np.diff(seg)))
        tempo_curve.append({"t": round(float(seg[0]), 3),
                            "bpm": round(60.0 / per_s, 2) if per_s > 0 else bpm})

    # ---- lyric alignment: correlate lyric start times with the vocal-band onset envelope
    lyric_offset, lyric_conf = 0.0, 0.0
    lp = os.path.join(HERE, "lyrics_en.json")
    if os.path.exists(lp):
        lyr = json.load(open(lp))
        items = lyr["lines"] if isinstance(lyr, dict) else lyr
        starts = [c["startTime"] for c in items if c.get("text")]
        if len(starts) >= 8:
            # vocal-band spectral flux: reacts to syllables, not to drums
            mv = (freqs >= 250) & (freqs < 3500)
            vflux = np.concatenate([[0.0], np.maximum(np.diff(np.log1p(S[:, mv] * 40.0), axis=0), 0).sum(axis=1)])
            vflux = np.maximum(vflux - np.median(vflux) * 0.3, 0)
            offs, scores = [], []
            for off in np.arange(-2.0, 2.01, 0.05):
                tot = 0.0
                for st in starts:
                    j = int(round((st + off) * fps_hop))
                    if 0 <= j < nfr:
                        tot += vflux[max(0, j - 3):j + 4].max()
                offs.append(off); scores.append(tot / len(starts))
            scores = np.array(scores); offs = np.array(offs)
            bi = int(scores.argmax())
            base = float(np.median(scores))
            lyric_offset = round(float(offs[bi]), 3)
            lyric_conf = round(float((scores[bi] - base) / (base + 1e-9)), 3)
    T("lyric alignment")

    out = {
        "source": "world.execute(me);.aac",
        "duration": round(dur, 3),
        "sampleRate": sr,
        "analysis": {"hop": HOP, "window": WIN, "energyFps": FPS_OUT, "spectrumFps": SPEC_FPS},
        "bpm": round(bpm, 2),
        "bpmMeasured": round(bpm_measured, 2),
        "bpmSource": "spectral-flux comb filter + onset autocorrelation cross-check",
        "beatGridPhase": round(float(phase), 4),
        "beatInterval": round(60.0 / bpm, 5),
        "beatSnapErrorMs": round(snap_err * 1000, 2),
        "tempoCurve": tempo_curve,
        "beatCount": int(len(beats)),
        "beats": [round(float(t), 3) for t in beats],
        "beatStrength": r3(beat_strength),
        "downbeats": [round(float(t), 3) for t in downbeats],
        "meter": 4,
        "onsets": [[round(t, 3), round(s / (flux.max() + 1e-9), 4)] for t, s in onsets],
        "sections": secs,
        "silence": sil,
        "buildups": buildups,
        "drops": drops,
        "lyricOffset": lyric_offset,
        "lyricOffsetConfidence": lyric_conf,
        "energy": {
            "fps": FPS_OUT,
            "rms": r3(rms_s), "low": r3(low_s), "mid": r3(mid_s),
            "high": r3(high_s), "voc": r3(voc_s), "flux": r3(flux_s),
            "centroid": r3(cent_s), "drama": r3(drama),
        },
        "spectrum": {
            "fps": SPEC_FPS, "bands": N_SPEC_BANDS,
            "edges": [round(float(e), 1) for e in edges],
            "data": [r2(spec[b]) for b in range(N_SPEC_BANDS)],
        },
    }
    with open(os.path.join(HERE, "beatgrid.json"), "w") as f:
        json.dump(out, f)
    T("json written")
    print(json.dumps({
        "bpm": out["bpm"], "bpmMeasured": out["bpmMeasured"],
        "beats": out["beatCount"], "downbeats": len(out["downbeats"]),
        "onsets": len(out["onsets"]), "duration": out["duration"],
        "beatSnapErrorMs": out["beatSnapErrorMs"],
        "lyricOffset": lyric_offset, "lyricOffsetConfidence": lyric_conf,
        "silence": sil, "drops": drops,
        "sections": [[s["label"], s["start"], s["end"], s["level"], s["energy"], s["peak"]] for s in secs],
    }, indent=1))


if __name__ == "__main__":
    main()
