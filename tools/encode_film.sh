#!/bin/bash
# encode_film.sh SRC OUT.m4v TITLE [ARTIST] [ALBUM]
# Fit any video you own onto a nano 3G screen: 320x240 with black bars, nothing
# cropped or stretched. H.264 Baseline 1.3, at most 768 kbps, AAC-LC 128k.
# The source needs a video and an audio track. OUT is overwritten.
set -euo pipefail
[ $# -ge 3 ] || { echo "usage: $0 SRC OUT.m4v TITLE [ARTIST] [ALBUM]" >&2; exit 2; }
[ "$1" -ef "$2" ] && { echo "SRC and OUT are the same file" >&2; exit 2; }
ffmpeg -nostdin -v error -y -i "$1" -map 0:v:0 -map 0:a:0 -map_metadata -1 -map_chapters -1 \
 -vf "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2:black,setsar=1,format=yuv420p" -r 30 \
 -c:v libx264 -preset slow -profile:v baseline -level 1.3 -refs 1 -bf 0 -b:v 640k -maxrate 768k -bufsize 1536k \
 -c:a aac -profile:a aac_low -b:a 128k -ar 44100 -ac 2 \
 -metadata title="$3" -metadata artist="${4:-}" -metadata album="${5:-}" -movflags +faststart -f mp4 "$2"
