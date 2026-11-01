#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 work/parse_lyrics.py 'world.execute(me);.lrc' > /dev/null
python3 work/align_lyrics.py
