#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
rm -rf .hyperframes/artifacts/snapshots
npx --yes hyperframes@latest snapshot --at 30.0,32.0,33.2,36.0,37.5,38.6,41.0,42.6,158.1,158.6,159.1,159.7,160.4,161.0 2>&1 | grep -E 'saved|rror' | head -2
