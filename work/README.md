# work/ — the tools

Everything that produced the film lives here. Nothing in this directory is
imported by the render; it is the pipeline that writes `mv/`.

## The pipeline, in order

```bash
python3 parse_lyrics.py '../world.execute(me);.lrc'   # bilingual LRC -> English only
python3 align_lyrics.py                                 # the vocal alignment -> stopAt
python3 build_assets.py                                 # -> mv/assets/beatgrid.js, lyrics.js
python3 build_counting_events.py                        # -> work/events.json (the 6 numerals)
node     build_events.mjs  ../mv                        # -> mv/compositions/events.html
node     build_captions.mjs ../mv                       # -> mv/compositions/captions.html
python3 sync_math.py                                    # -> the maths plan into the stage + overlay
```

or simply `make build` / `make all`.

## The groups

| Group | Files | What they are |
|---|---|---|
| analysis | `analyze-beatgrid.py`, `parse_lyrics.py`, `align_lyrics.py` | the measurement stage: tempo, beats, downbeats, onsets, sections, silences, and the lyric alignment |
| generation | `build_assets.py`, `build_captions.mjs`, `build_events.mjs`, `build_counting_events.py`, `sync_math.py` | the generators; every file under `mv/compositions/` is their output |
| facts | `mathplan.json`, `events.json`, `beatgrid.json`, `lyrics_en.json` | the data the generators read. `mathplan.json` is the single source of truth for the maths verse |
| verification | `test_mathstate.js`, `verify_output.py`, `verify_visual.py`, `measure_motion2.py`, `audit_cjk.py`, `summary_check.py`, `craftdump.py` | the gates; see making-of.md §9 for what each one does and does **not** prove |
| runtime probes | `cdp_*.js` | headless Chrome over CDP: the live DOM and the `window.__HF_*` state |
| pixel probes | `probe_*.py` | measurements **on the delivered file**: where the white plotter point is, when a numeral lights, how wide the core's silhouette is |
| shell | `rebuild_all.sh`, `final_render.sh`, `finish.sh`, `check_only.sh`, `verify_all.sh`, `hf.sh`, `cleanup*.sh` | the pipeline wrappers. Each derives the repository root from its own location, so the tree can live anywhere |
| history | `probe2.py` … `probe10.py`, `snap*.sh`, `probe_ax*.py`, `probe_fin*.py` | the one-off diagnostics of the seven production rounds, kept for the record — they are the measurements quoted in making-of.md |

## Two rules for anything you add here

1. **Never hard-code a timestamp.** Read it from `beatgrid.json` /
   `mathplan.json` / the aligned lyrics.
2. **Never write a CJK character into a source file.** If a regex needs to match
   Chinese, build it from `String.fromCharCode` — a literal in a source file
   ends up in the output, and `audit_cjk.py` will fail the build.
