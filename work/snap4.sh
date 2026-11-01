#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
rm -rf .hyperframes/artifacts/snapshots
npx --yes hyperframes@latest snapshot --at 31.4,31.8,32.2,32.7,33.4,34.6,35.4 2>&1 | grep -E 'saved|rror' | head -2
