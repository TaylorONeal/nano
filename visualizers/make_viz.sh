#!/usr/bin/env bash
# Old command, new pictures. Sends the old style names to the closest new channel.
#   ./make_viz.sh <deck|tracker|arcade|mandala> song.m4a [out.m4v]
#   old names: pixel -> deck; vhs, hacker, djhacker -> tracker
# TITLE="RADIO NANO" still sets the name on screen. New work should call nano_tv.py directly.
set -euo pipefail
if [ $# -lt 2 ] || [ $# -gt 3 ]; then
  echo "usage: ./make_viz.sh <deck|tracker|arcade|mandala> song.m4a [out.m4v]" >&2; exit 2
fi
STYLE="$1"; IN="$2"; OUT="${3:-${IN%.*}-$STYLE.m4v}"
case "$STYLE" in
  deck|tracker|arcade|mandala) CH="$STYLE" ;;
  pixel) CH=deck ;;
  vhs|hacker|djhacker) CH=tracker ;;
  neon|cqt|fractal|life) echo "'$STYLE' was retired in the redesign; try deck, tracker or arcade" >&2; exit 2 ;;
  *) echo "unknown style '$STYLE'; try deck, tracker, arcade or mandala" >&2; exit 2 ;;
esac
[ "$CH" = "$STYLE" ] || echo "  note: '$STYLE' is now the $CH channel" >&2
[ -z "${FRACTAL:-}${FONT:-}" ] || echo "  note: FRACTAL and FONT are ignored now" >&2
exec python3 "$(cd "$(dirname "$0")" && pwd)/nano_tv.py" "$CH" "$IN" "$OUT" --title "${TITLE:-RADIO NANO}"
