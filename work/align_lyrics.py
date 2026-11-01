#!/usr/bin/env python3
"""align_lyrics.py - beat-align the English cues to what is actually sung.

Two corrections are applied, both derived from the audio analysis (never
hand-placed):

 1. COUNTING LINES.  A line whose text is a run of short words and which spans
    at least (words-1) beats is sung one word per beat.  The LRC gives it a
    single timestamp, so the caption drifts against the vocal.  Such a line is
    split into one cue per word, each starting on the next beat of the grid.

 2. THE FINAL WORD.  The last line of the song is a long held note.  Its
    attack is the strongest vocal onset in the closing seconds; the cue is
    snapped to the beat that carries it (the beat, not the raw onset, so the
    caption, the halt and the metronome all land on the same instant).

Outputs: work/lyrics_en.json (rewritten) and work/beatgrid.json (stopAt).
"""
import json, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))

ly = json.load(open(os.path.join(HERE, "lyrics_en.json")))
bg = json.load(open(os.path.join(HERE, "beatgrid.json")))
BEATS = bg["beats"]
BEAT_IV = bg["beatInterval"]

# ---------------------------------------------------------------- helpers
def beats_from(t, n):
    """the n consecutive beats starting at the first beat at/after t"""
    i = 0
    while i < len(BEATS) and BEATS[i] < t - 0.12:
        i += 1
    return BEATS[i:i + n]

def nearest_beat(t):
    return min(BEATS, key=lambda b: abs(b - t))

def vocal_envelope(t0, t1):
    """short-time RMS of the vocal band (700-3800 Hz)"""
    w = wave.open(os.path.join(HERE, "audio_mono.wav"), "rb")
    n = w.getnframes(); sr = w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    hop, win = 512, 2048
    seg = a[int(t0 * sr):int(t1 * sr)]
    nf = (len(seg) - win) // hop
    wh = np.hanning(win)
    spec = np.array([np.abs(np.fft.rfft(seg[i * hop:i * hop + win] * wh)) for i in range(nf)])
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    band = (freqs > 700) & (freqs < 3800)
    rms = np.sqrt((spec[:, band] ** 2).sum(axis=1))
    times = t0 + (np.arange(nf) * hop + win / 2.0) / sr
    # smooth: a held note tremolos, so the raw frame-to-frame envelope is noisy
    k = 5
    rms = np.convolve(rms, np.ones(k) / k, mode="same")
    return times, rms

def vocal_onsets(t0, t1):
    """high-band spectral-flux onsets with their strength"""
    w = wave.open(os.path.join(HERE, "audio_mono.wav"), "rb")
    n = w.getnframes(); sr = w.getframerate()
    a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    hop, win = 256, 1024
    seg = a[int(t0 * sr):int(t1 * sr)]
    nf = (len(seg) - win) // hop
    wh = np.hanning(win)
    spec = np.array([np.abs(np.fft.rfft(seg[i * hop:i * hop + win] * wh)) for i in range(nf)])
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    hi = (freqs > 900) & (freqs < 4500)
    flux = np.maximum(0, np.diff(spec[:, hi], axis=0)).sum(axis=1)
    flux = np.convolve(flux, np.ones(3) / 3, mode="same")
    tstart = t0 + win / 2.0 / sr
    out = []
    for i in range(2, len(flux) - 2):
        if flux[i] > flux[i - 1] and flux[i] >= flux[i + 1]:
            if not out or (i - out[-1][0]) > int(0.12 * sr / hop):
                out.append([i, flux[i]])
            elif flux[i] > out[-1][1]:
                out[-1] = [i, flux[i]]
    return [(tstart + i * hop / sr, f) for i, f in out]

# ------------------------------------------------- rule 1: counting lines
# the song counts in German, French and English; a counting line is made only
# of number words
NUMBER_WORDS = set("""
one two three four five six seven eight nine ten eleven twelve ne fem liu
ein eine eins zwei zwo drei vier funf fünf sechs sieben acht neun zehn elf zwoelf
un una uno dos dos tres tres cuatro cuatro cinco cinco seis seis siete ocho
neuf neuf dix dix
deux deux trois quatre quatre cinq cinq sept sept huit huit
""".split())

def is_counting(text, dur):
    toks = text.split()
    if len(toks) < 3 or len(toks) > 8:
        return False
    low = [t.lower().strip(".,!?") for t in toks]
    if not all(t in NUMBER_WORDS for t in low):
        return False
    # one word per beat: the line must span about as many beats as it has words
    beats_spanned = dur / BEAT_IV
    return beats_spanned >= len(toks) * 0.75

out_lines = []
split_report = []
for c in ly["lines"]:
    dur = c["endTime"] - c["startTime"]
    toks = c["text"].split()
    if is_counting(c["text"], dur):
        bs = beats_from(c["startTime"], len(toks))
        if len(bs) == len(toks):
            # A count starts on a downbeat and runs one word per beat.  The LRC
            # puts the line on the bar line, but the words are sung where the
            # voice attacks them, so the downbeat whose following beats carry
            # all six attacks is the one the singer actually used.
            ons = vocal_onsets(c["startTime"] - 2.0, c["endTime"] + 3.0)
            # a count is counted from a bar line: take the first downbeat at or
            # after the line begins whose following beats each carry a sung
            # attack, and put the words on those attacks
            cands = [d for d in bg["downbeats"] if c["startTime"] - 0.001 <= d <= c["endTime"]]
            best = None
            for d in cands:
                trial = []
                okall = True
                for k in range(len(toks)):
                    b = d + k * BEAT_IV
                    near = min(ons, key=lambda o: abs(o[0] - b)) if ons else None
                    if near is None or abs(near[0] - b) > 0.12:
                        okall = False
                        break
                    trial.append(near[0])
                if okall:
                    best = (d, trial)
                    break
            starts = best[1] if best else None
            if starts is None:
                starts = []
                for k in range(len(toks)):
                    st = bs[k]
                    if ons:
                        near = min(ons, key=lambda o: abs(o[0] - bs[k]))
                        if abs(near[0] - bs[k]) < 0.12:
                            st = near[0]
                    starts.append(st)
            prev_index = len(out_lines) - 1
            for k, tok in enumerate(toks):
                st = starts[k]
                # a small gap so the previous cue has faded out before the next
                # one appears - otherwise the two words overlap on screen
                en = (starts[k + 1] - 0.09) if k + 1 < len(starts) else max(c["endTime"], starts[k] + 0.35)
                out_lines.append({"startTime": round(st, 3), "endTime": round(en, 3),
                                  "text": tok, "lang": c["lang"], "slot": k})
            split_report.append((c["text"], len(toks), starts[0]))
            # the line before the count must clear the frame before it starts
            if prev_index >= 0:
                prev_line = out_lines[prev_index]
                if prev_line["endTime"] > starts[0] - 0.05:
                    prev_line["endTime"] = round(starts[0] - 0.05, 3)
            continue
    out_lines.append(dict(c))

# ------------------------------------------------ rule 2: the final word
last = out_lines[-1]
# The final word is a long held note, so it attacks inside the last 1.6 s of the
# vocal and is then sustained to the silence.  Its attack is the rising edge of
# the vocal-band envelope: the first crossing of the threshold inside that
# window.  (A spectral-flux detector is fooled here - a held note's tremolo
# produces more flux than the attack itself.)
vocal_end = bg["silence"][-1][0] if bg.get("silence") else bg["duration"]
times, env = vocal_envelope(max(0.0, vocal_end - 3.0), min(bg["duration"], vocal_end + 0.1))
sel = (times >= vocal_end - 1.6)
tw, ew = times[sel], env[sel]
if len(ew):
    hi = float(ew.max())
    lo = float(np.percentile(ew, 20))
    thr = lo + 0.68 * (hi - lo)
    attack = None
    for i in range(1, len(ew)):
        if ew[i - 1] < thr and ew[i] >= thr:
            attack = float(tw[i])
            break
    if attack is None:
        attack = float(tw[int(np.argmax(ew))])
    print("final-note envelope: threshold %.2f (hi %.2f lo %.2f), attack %.3f" % (thr, hi, lo, attack))
    stop_beat = nearest_beat(attack)
    print("  chosen attack %.3f -> beat %.3f (bar position %d/4)"
          % (attack, stop_beat, BEATS.index(stop_beat) % 4 + 1))
    last["startTime"] = round(stop_beat, 3)
    last["endTime"] = round(min(bg["duration"], bg["silence"][-1][1]), 3)

# keep the cues in the order they are sung
out_lines.sort(key=lambda l: (l["startTime"], l.get("slot") if l.get("slot") is not None else -1))
ly["lines"] = out_lines
ly["count"] = len(out_lines)
ly.setdefault("rules", "")
ly["rules"] = (ly["rules"] +
    "; counting lines split one cue per beat (work/align_lyrics.py);" +
    " final word snapped to the beat carrying its vocal attack (%.3f s)" % last["startTime"])
bg["stopAt"] = last["startTime"]
bg["finalWordBeatIndex"] = BEATS.index(nearest_beat(last["startTime"]))

json.dump(ly, open(os.path.join(HERE, "lyrics_en.json"), "w"), ensure_ascii=False, indent=1)
json.dump(bg, open(os.path.join(HERE, "beatgrid.json"), "w"), ensure_ascii=False)
json.dump(bg, open(os.path.join(ROOT, "beatgrid.json"), "w"), ensure_ascii=False)
json.dump(ly, open(os.path.join(ROOT, "lyrics_en.json"), "w"), ensure_ascii=False, indent=1)
print("split %d counting line(s): %s" % (len(split_report), split_report))
print("cues: %d   stopAt=%.3f" % (len(out_lines), bg["stopAt"]))
