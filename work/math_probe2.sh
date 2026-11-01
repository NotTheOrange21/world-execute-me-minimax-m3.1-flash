#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
npx --yes hyperframes@latest preview --stop > /dev/null 2>&1
sleep 2
npx --yes hyperframes@latest preview --background --port 3111 > /dev/null 2>&1
sleep 18
cd "$ROOT"
node work/cdp_math2.js http://127.0.0.1:3111/api/projects/mv/preview > work/mathstate3.txt 2>&1
cd mv && npx --yes hyperframes@latest preview --stop > /dev/null 2>&1
echo DONE
