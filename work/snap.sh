#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
rm -rf .hyperframes/artifacts/snapshots
npx --yes hyperframes@latest snapshot --at 30.6,31.6,35.0,38.0,41.0,42.6,43.5,158.3,159.0,160.6,206.2,207.5 2>&1 | grep -E 'saved|rror' | head -2
