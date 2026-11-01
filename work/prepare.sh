#!/bin/bash
# prepare.sh - the one-time preparation: decode the source audio and run the
# analysis stage. Everything after this is generated from the results.
#
#   SOURCE_AUDIO="../world.execute(me);.aac" bash work/prepare.sh
#
# Produces:
#   work/audio_mono.wav    the mono 44.1 kHz decode the analysis reads
#   mv/assets/track.m4a    the audio the film plays
#   work/beatgrid.json     the beats, downbeats, onsets, sections, silences
set -e
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"

SRC="${SOURCE_AUDIO:-$ROOT/world.execute(me);.aac}"
if [ ! -f "$SRC" ]; then
  echo "the source audio is missing: $SRC"
  echo "put the song in the repository root, or set SOURCE_AUDIO=/path/to/the/file"
  exit 1
fi

echo "=== decoding the source audio ==="
ffmpeg -y -v error -i "$SRC" -ac 1 -ar 44100 -c:a pcm_s16le "$ROOT/work/audio_mono.wav"
ffmpeg -y -v error -i "$SRC" -c:a aac -b:a 192k -ar 44100 -ac 2 "$ROOT/mv/assets/track.m4a"
ls -la "$ROOT/work/audio_mono.wav" "$ROOT/mv/assets/track.m4a"

echo ""
echo "=== the analysis stage (tempo, beats, downbeats, onsets, sections, silences) ==="
cd "$ROOT"
python3 work/analyze-beatgrid.py
