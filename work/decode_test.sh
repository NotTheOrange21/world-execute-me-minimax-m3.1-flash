#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
lsof -ti tcp:3111 | xargs -r kill -9 2>/dev/null
sleep 1
if lsof -ti tcp:3111 > /dev/null 2>&1; then echo PREVIEW_STILL_UP; else echo PREVIEW_STOPPED; fi
echo DECODE_TEST
for t in 20 39 129.3 161 178 205; do
  ffmpeg -v error -ss $t -i output.mp4 -frames:v 1 -y work/chk_$t.png
  echo frame_at_$t
done
echo FULL_DECODE
ffmpeg -v error -i output.mp4 -f null - 2>&1 | tail -3
echo DECODE_CLEAN
