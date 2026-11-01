#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
npx --yes hyperframes@latest preview --background --port 3111 > /dev/null 2>&1
for i in $(seq 1 30); do
  code=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3111/api/projects/mv/preview)
  if [ "$code" = '200' ]; then echo PREVIEW_READY; break; fi
  sleep 2
done
sleep 20
cd "$ROOT"
node work/cdp_dom.js 'http://127.0.0.1:3111/api/projects/mv/preview' > work/runtime_final.txt 2>&1
cat work/runtime_final.txt
cd mv && npx --yes hyperframes@latest preview --stop > /dev/null 2>&1
echo PREVIEW_STOPPED
