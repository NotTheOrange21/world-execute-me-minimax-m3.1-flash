#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export npm_config_cache="$ROOT/.npm-cache"
export HOME="$ROOT/work/home"
cd "$ROOT/mv"
npx --yes hyperframes@latest preview --background --port 3111 > /dev/null 2>&1
sleep 12
curl -s -o /dev/null -w 'preview HTTP %{http_code}\n' http://127.0.0.1:3111/api/projects/mv/preview
