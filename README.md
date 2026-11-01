# world.execute(me); — an MV generated from nothing but the song

![poster](docs/poster.jpg)

A music video that was **not animated by hand**. A DSP pipeline analysed one
song and one lyric file, and produced a 3 min 32 s film in which every single
time-based event — the beat grid, the section boundaries, the eight figures in
the maths verse, the moment the singer says each number, the frame the system
halts on — is a **measurement**, not a number somebody typed.

| | |
|---|---|
| Resolution / frame rate | 1920×1080 · 60 fps |
| Duration | 211.983 s · 12 719 frames |
| Video | H.264 High, 19.8 Mbit/s |
| Audio | AAC-LC, 44.1 kHz, stereo |
| Beat alignment | median **−0.1 ms**, 96.5 % within ±50 ms |
| Lyric alignment | median **−0.013 s**, 73.8 % within ±0.25 s |
| Emotion curve | dynamic range 51.7, no blank frames |
| Chinese characters on screen | **0** |
| Quality gate | 7 categories, 0 errors, 0 craft warnings |

<table>
<tr>
<td><img src="docs/still-maths.jpg" alt="the maths verse"></td>
<td><img src="docs/still-count.jpg" alt="the counting line"></td>
</tr>
<tr>
<td align="center"><em>the maths verse is <em>drawn</em>, frame by frame</em></td>
<td align="center"><em>the count lands on the beat the singer takes</em></td>
</tr>
</table>

---

## The rules the film had to obey

| Rule | How it is enforced |
|---|---|
| English only on screen | the bilingual LRC's Chinese lines are dropped whole (85 of them); the audit must find **0** CJK characters |
| never translate the Chinese lyrics | all 89 captions come from the English track of the LRC |
| **nothing hard-coded** | BPM, beat positions, sections, silences, lyric offsets and vocal attacks are all produced by the analysis stage |
| GSAP only in absolute seconds | every tween is placed on an analysed timestamp; no relative or accumulating timelines |
| a real spectrum | a Web Audio `AnalyserNode` renders the track through an `OfflineAudioContext`; 16 bands drive 3 000 particles |
| GLSL in its own script tags | every shader lives in a separate `<script type="x-shader/x-vertex">` block |
| no framework, no build step | plain HTML + GSAP + Three.js (UMD) — open the project and it runs |
| never ask, never wait | every decision ships with the measurement that proves it |

---

## The pipeline

```
   world.execute(me);.aac ─┐
                           ├─► analyze-beatgrid.py ─► beatgrid.json   (BPM, beats, downbeats,
   world.execute(me);.lrc ─┘        (STFT → comb-filter tempo →          onsets, sections, silences,
                                    DP phase → onset snapping)            energy, spectrum)

   world.execute(me);.lrc ─► parse_lyrics.py ─► lyrics_en.json (English only)
                                    │
                                    ├─► align_lyrics.py   (vocal-band cross-correlation,
                                    │                     per-word vocal attacks for the
                                    │                     counting line and the last word)
                                    │
                                    ├─► build_assets.py      ─► mv/assets/beatgrid.js, lyrics.js
                                    ├─► build_counting_events.py ─► work/events.json
                                    ├─► build_events.mjs     ─► mv/compositions/events.html
                                    ├─► build_captions.mjs   ─► mv/compositions/captions.html
                                    └─► sync_math.py         ─► mv/compositions/stage.html
                                                              mv/compositions/overlay.html
                                                              (the maths plan lives in ONE json)

   hyperframes check --json ─► 7 quality categories (lint, runtime, layout, motion,
                              contrast, craft, audio)
   hyperframes render --gpu ─► render/video.mp4  (VideoToolbox H.264)
   ffmpeg mux + AAC re-encode ─► output.mp4
   verify_output.py / verify_visual.py / audit_cjk.py / test_mathstate.js ─► the proof
```

Every generated file under `mv/compositions/` is a **build artefact**. Change the
generator in `work/`, never the HTML.

---

## Quick start

```bash
git clone <this repo>
cd world.execute-me

# 1. the source material is not in the repository (it is the author's own
#    recording) - drop the two files in the repository root:
#      world.execute(me);.aac
#      world.execute(me);.lrc

python3 -m pip install -r requirements.txt   # numpy + Pillow

make prepare      # decode the source audio + run the analysis stage (once)
make build        # regenerate every generated file
make check        # lint + the quality gate
make test         # the maths state machine
make render       # ~5 minutes on an M1 Pro (GPU encode)
make mux          # -> output.mp4
make verify       # beat alignment, lyric sync, emotion curve, CJK audit
```

Requirements: Python 3.11+ with numpy and Pillow, Node 18+, `ffmpeg`, and the
[HyperFrames](https://hyperframes.studio) CLI (the scripts fetch it with `npx`).
No network access is needed once the dependencies are installed — the render
itself is entirely local.

---

## Repository layout

```
.
├── README.md / README.zh-CN.md   this file and its Chinese counterpart
├── design.md                      the director's reading of the song and the visual plan
├── making-of.md                   the full production log: 7 rounds, 12 mistakes, every measurement
├── docs/                          stills from the film
├── beatgrid.json                  the analysis product (beats, downbeats, onsets, sections, silences)
├── lyrics_en.json                 the 89 aligned English cues
├── mv/                            the HyperFrames project
│   ├── index.html                 the root composition: 4 scenes + the audio track
│   ├── compositions/
│   │   ├── stage.html             the WebGL stage (Three.js r160, GLSL, the maths plot, post FX)
│   │   ├── overlay.html           title card, boot log, maths annotations, crash card, HUD
│   │   ├── events.html            58 system read-outs: panels, bars, waveforms, big counts
│   │   └── captions.html          the 89 captions
│   └── assets/                    gsap, three, the analysis data, the track
├── work/                          every tool, probe and verifier (see making-of.md §11)
├── Makefile                       the pipeline
├── requirements.txt
└── LICENSE                        MIT for the code; the song is not included
```

---

## The four scenes

| Scene | What it is |
|---|---|
| `#stage` | the WebGL stage: a background shader, 3 000 spectrum-driven particles, a morphing core, the maths plot, and a post chain (slice tearing, chromatic aberration, bloom, scanlines, grain, vignette, fault wash) |
| `#events` | the system read-outs: terminal panels, bar graphs, the purr waveform, the plot sheet, the memory map, the big kinetic numbers |
| `#overlay` | the title card, the boot log, the 15 maths annotations, the crash card, the exec frame, the credits and the live HUD |
| `#captions` | the 89 English captions — an overlay that never moves the composition's centre |

---

## How it is verified

| Tool | What it proves |
|---|---|
| `hyperframes check --json` | 7 categories: lint, runtime, layout, motion, contrast, craft, audio |
| `work/test_mathstate.js` | the maths state machine: 8 figures draw/hold/erase, the sheet is empty between figures, the pen only moves while drawing, the 15 annotations and 8 read-outs match their figure's window |
| `work/verify_visual.py` | lyric sync (cross-correlation), the emotion curve, blank frames — **the authoritative one** |
| `work/verify_output.py` | container, duration, A/V drift, beat alignment |
| `work/audit_cjk.py` | zero CJK characters in the rendered project |
| `work/cdp_*.js` | the live runtime in headless Chrome: the DOM and the `window.__HF_*` state |
| `work/probe_*.py` | pixel measurements **on the delivered file**: where the white plotter point is, when a numeral lights, how wide the core's silhouette is |

The full measurement tables, the seven rounds of production history and the
twelve mistakes that got the film wrong the first time are in
[making-of.md](making-of.md).

---

## Reproducibility

The pipeline was verified by cloning this repository into a clean directory,
dropping in the source audio and the lyric file, and running the whole chain:

```bash
git clone <this repo> && cd repo
make prepare && make build && make check && make test
make render && make mux && make verify
```

The rebuilt film is **pixel-identical** to the delivered master at every sampled
frame — correlation 1.0000, not one pixel differing by more than 24 levels — and
the verifiers report the same numbers: lyric sync median −0.013 s, 73.8 %
within ±0.25 s, emotion dynamic range 51.7, no blank frames, no CJK.

That exercise found two real bugs, both fixed:

* `work/sync_math.py` **appended** a second copy of every maths annotation's
  style attribute on each run, so the committed file could never match a freshly
  built one and the repository drifted by 373 bytes per build. The patch now
  rebuilds the whole opening tag, and two consecutive builds are byte identical.
* the verifiers depended on a hand-made `work/out_audio.wav`; they now extract
  the audio from the delivered file themselves, so the repository has no
  hand-made intermediates.

---

## Credits

* **[HyperFrames](https://hyperframes.studio)** — the HTML-to-video pipeline (CLI 0.8.223+)
* **[Three.js](https://threejs.org)** r160 — the WebGL stage
* **[GSAP](https://gsap.com)** 3.14.2 — the timelines
* the song and the lyrics are the author's own material

## Licence

MIT for the code (see [LICENSE](LICENSE)). The song and its lyrics are not
included and are not covered by the licence.
