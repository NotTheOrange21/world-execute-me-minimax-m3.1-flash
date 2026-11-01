#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 work/audit_cjk.py 2>&1 | head -12
echo ''
node work/test_mathstate.js 2>&1 | tail -2
