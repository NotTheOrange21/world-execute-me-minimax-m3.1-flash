#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
cd "$ROOT"
echo '########## VERIFY OUTPUT ##########'
python3 work/verify_output.py
echo ''
echo '########## VERIFY VISUAL ##########'
python3 work/verify_visual.py
