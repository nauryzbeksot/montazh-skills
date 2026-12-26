#!/bin/bash
# full render -> final.mp4 (max quality, ~1 min for 24 s)
set -e; cd "$(dirname "$0")"
node render.js; python3 audio.py
ffmpeg -v error -y -framerate 30 -i out/%04d.jpg -i mix.wav -c:v libx264 -preset slow -crf 12 -profile:v high \
 -vf "format=gbrp,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" \
 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart final.mp4
ls -lh final.mp4
