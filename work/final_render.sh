#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
export FFMPEG_ENCODE_TIMEOUT_MS=2400000
cd "$ROOT/mv"
npx --yes hyperframes@latest check --json > ../work/check13.json 2>../work/check13.err
cd ..
python3 work/summary_check.py work/check13.json
echo '=== FINAL RENDER (gpu encoder) ==='
cd mv
time npx --yes hyperframes@latest render --quality looks --gpu --workers 4 --output ../render/video_v9.mp4 > ../work/render_v9.log 2>&1
echo RENDER_EXIT=$?
tail -4 ../work/render_v9.log | tr '\r' '\n' | tail -3
