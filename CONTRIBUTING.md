# Contributing

Thanks for looking at the film. If you want to change it, this page saves you
an afternoon.

## The one rule that matters

> **Every timestamp in this project is a measurement. If you cannot measure it,
> you cannot hard-code it.**

If you need a new event to land on a beat, a vocal attack or a section
boundary, add it to the analysis stage — do not type a number into an HTML
file. If you change a window by hand, the next `make build` will overwrite it
and your change will silently disappear.

## Where things live

| I want to change… | I edit… | never… |
|---|---|---|
| a caption, a read-out, a big number | `work/build_captions.mjs`, `work/build_events.mjs`, `work/build_counting_events.py` | `mv/compositions/captions.html`, `mv/compositions/events.html` |
| the maths figures and their annotations | `work/mathplan.json` (then `work/sync_math.py` writes the stage, the overlay and the read-outs) | `MATH_PLAN` inside `stage.html` |
| the analysis (BPM, beats, sections, silences) | `work/analyze-beatgrid.py` | `beatgrid.json` |
| the lyric alignment | `work/align_lyrics.py` | `lyrics_en.json` |
| the WebGL stage, the shaders, the post chain | `mv/compositions/stage.html` (hand-written ✓) | — |
| the read-out content | `work/events.json` | `mv/compositions/events.html` |

## The house style

* **English only on screen.** No CJK characters may reach the rendered
  project; `python3 work/audit_cjk.py` must print 0. If you need a regex that
  matches Chinese, build it from `String.fromCharCode` rather than typing the
  characters — a literal in a source file is a literal in the output.
* **Absolute seconds.** A tween is placed at an absolute time, never relative
  to another tween and never by accumulation.
* **The captions are an overlay.** They must never move the composition's
  centre; they float over it.
* **A name lives with its figure.** If a read-out names something, it must be
  on screen while that thing is being sung, and gone when it stops.
* **Measure, then change.** Every fix should come with the number that proves
  it — a frame count, a silhouette width, an onset offset.

## Before you open a pull request

```bash
make build     # regenerate
make check     # 0 errors in all seven categories
make test      # the maths state machine
make verify    # the delivered file
```

If you touched the maths verse, also check the state machine still passes:
`node work/test_mathstate.js` asserts that every figure is drawn, held and
erased, that the sheet is empty between figures, and that the pen only travels
while it is drawing.

## The reference documents

* [design.md](design.md) — the director's reading of the song, the visual
  language, and the seven revisions with their measurements.
* [making-of.md](making-of.md) — the production log: what went wrong, how it
  was diagnosed, and the twelve mistakes worth not repeating.

## Reporting a problem

If something on screen looks wrong, the most useful report says **where** and
**what you expected**. A timestamp plus a sentence beats a description. If you
can attach a frame, even better.
