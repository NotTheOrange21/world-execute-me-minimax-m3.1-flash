#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
npx --yes hyperframes@latest lint 2>&1 | tail -4
