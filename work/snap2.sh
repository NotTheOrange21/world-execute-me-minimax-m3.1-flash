#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
rm -rf .hyperframes/artifacts/snapshots
npx --yes hyperframes@latest snapshot --at 31.5,35.0,38.0,41.0,42.6,44.0,46.0 2>&1 | grep -E 'saved|rror' | head -2
