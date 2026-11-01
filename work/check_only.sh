#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
npx --yes hyperframes@latest check --json > ../work/check11.json 2>../work/check11.err
cd ..
python3 work/summary_check.py work/check11.json
