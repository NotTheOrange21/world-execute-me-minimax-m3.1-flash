#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
sleep 20
node work/cdp_dom.js 'http://127.0.0.1:3111/api/projects/mv/preview'
