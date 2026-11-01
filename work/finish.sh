#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/work/home" "$ROOT/.npm-cache"
cd "$ROOT"
ffmpeg -y -v error -i render/video_v9.mp4 -i 'world.execute(me);.aac' -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 160k -ar 44100 -ac 2 -af apad -shortest output.mp4
echo MUX_OK
ffprobe -v error -show_entries stream=index,codec_type,codec_name,profile,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels -show_entries format=duration,size,bit_rate -of default=nw=1 output.mp4
rm -f render/video_v9.mp4
ls -la output.mp4
