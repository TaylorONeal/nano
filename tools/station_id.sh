#!/usr/bin/env bash
# Make a short spoken "station ID" to put at the top of a mix, using the macOS `say` voice.
# Usage: bash tools/station_id.sh "You're tuned to Radio Nano. Bass house, all night." out.m4a [Voice]
# Needs macOS (`say`) and ffmpeg. List voices with: say -v '?'
set -euo pipefail
TEXT="$1"; OUT="$2"; VOICE="${3:-Samantha}"
TMP="$(mktemp -t stationid).aiff"
say -v "$VOICE" -o "$TMP" "$TEXT"
# a little radio flavor: band-limit, light compression, a short echo tail
ffmpeg -hide_banner -loglevel error -y -i "$TMP" \
  -af "highpass=f=180,lowpass=f=6000,acompressor=threshold=-18dB:ratio=4,aecho=0.8:0.6:60:0.25,apad=pad_dur=0.6" \
  -c:a aac -b:a 192k "$OUT"
rm -f "$TMP"
echo "wrote $OUT"
