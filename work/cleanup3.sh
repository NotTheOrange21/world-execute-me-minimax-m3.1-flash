#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
pkill -f 'ffmpeg' ; echo ffmpeg=$?
pkill -f 'chrome-headless-shell' ; echo chs=$?
pkill -f 'hyperframes' ; echo hf=$?
sleep 5
uptime
