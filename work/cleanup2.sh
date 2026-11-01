#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
rm -rf work/chk2
rm -f render/.DS_Store mv/.DS_Store
python3 work/audit_cjk.py > work/cjk_report.txt 2>&1
head -12 work/cjk_report.txt
echo ''
echo DELIVERABLES
ls -la output.mp4 design.md beatgrid.json lyrics_en.json
ls -la render/
