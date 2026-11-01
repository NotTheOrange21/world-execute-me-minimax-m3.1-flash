#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
npx --yes hyperframes@latest preview --stop 2>&1 | tail -1
cd "$ROOT"
rm -rf work/fr
rm -f work/frame_peak.png work/frame_crash.png work/frame_math.png work/frame_tail.png
rm -f render/.DS_Store mv/.DS_Store
cp beatgrid.json mv/beatgrid.json
cp lyrics_en.json mv/lyrics_en.json
cp design.md mv/design.md
echo ROOT_LISTING
ls -la output.mp4 beatgrid.json lyrics_en.json design.md
echo RENDER_LISTING
ls -la render/
echo COMPOSITIONS
ls -la mv/compositions/
