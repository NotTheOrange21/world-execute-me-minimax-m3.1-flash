#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
cd "$ROOT"
LRC="${SOURCE_LRC:-$ROOT/world.execute(me);.lrc}"
python3 work/parse_lyrics.py "$LRC" > /dev/null
python3 work/align_lyrics.py
python3 work/build_assets.py | head -4
python3 work/build_counting_events.py
node work/build_events.mjs mv
node work/build_captions.mjs mv
python3 work/sync_math.py | head -3
