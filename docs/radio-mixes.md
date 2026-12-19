# Radio mixes: turn your library into a station

The idea: instead of 2,000 shuffled songs, put a handful of long, sequenced "radio station" mixes on the nano, each with its own spoken station ID, cover art and visualizer video. It feels like a crate of tapes. Use music you own.

## 1. Find your taste profile
- Export your liked songs or play history from wherever you listen (many services let you export your own data). Pull out genres, tempo (BPM) and energy if you have them.
- Look at the medians: median tempo and energy tell you where your "home base" is; top genres tell you which mixes to build.

## 2. Index what you actually own
Walk your music folders and record path, artist, title, genre, BPM, key, duration and format for each file (`ffprobe` or [mutagen](https://github.com/quodlibet/mutagen)). Estimate BPM where tags are missing. Transcode anything the nano can't play (FLAC, OGG, Opus) to 256k AAC.

## 3. Pick 6 to 8 mixes
Some shapes that work:

| Mix idea | The rule |
|---|---|
| Sunrise | melodic, rising energy, nothing harsh in the first 20 minutes |
| Singalong night | songs you know every word of, loud chorus first |
| Groove | a tight tempo window (say 116 to 127 BPM) so it flows like a DJ set |
| Peak hour | high energy only, the bangers |
| Rush | the fastest tempo band you own (drum and bass, punk, whatever yours is) |
| Bootleg bin | remixes, mashups and covers |
| Found on this iPod | whatever was on the device when you rescued it, as a time capsule |
| Flow | slow to steady to slow, for a workout, a walk or a yoga class |

## 4. Sequence each one as an energy arc
Warm-up, build, peak, come-down. Sort by BPM and energy inside each phase. Two easy rules make it sound curated: no artist twice in a row, and at most about three tracks per artist per mix.

## 5. Make it a station
- **Station ID:** track 1 of each mix is a few seconds of a voice saying the station name. On a Mac: `bash tools/station_id.sh "You're tuned to Radio Nano. Peak hour." id.m4a Daniel`. Use a different voice per mix.
- **Cover art:** one square image per mix, same style across all of them, and the same "album artist" (your station name) on every track, so Cover Flow shows a row of matching tapes.
- **Video:** render one visualizer per mix (`visualizers/make_viz.sh djhacker` or `boombox.py` for the loud ones, `mandala.py` for the calm ones) and put them in a Videos playlist.
- **One playlist per mix.** Then hide the mix you want people to find at the end of the [NANO BBS](../notes/) adventure.

## 6. Adding songs later (additive re-sync)
Don't rebuild from scratch. Spread the new tracks evenly through each mix so no mix gets a lump of new stuff at the end, and keep every mix's opener (the station ID) and closer where they are. Before syncing, keep a checksummed copy of every added file on an external drive.

## 7. Side playlists
- **Originals:** if you make music, give your own tracks their own playlist, apart from the themed mixes.
- **Calm mode:** a slow yoga or wind-down playlist that sits beside the mandala videos.
- **Visual pairing:** `boombox.py` (80s levels, VU needles, extra glitch) for the loud mixes, `djhacker` at a low `FRACTAL` for the ones that want a trip, mandalas for the calm ones.

Size check: audio at 256k is about 2 MB a minute; video at about 10 MB a minute. A 4 GB nano fits roughly 8 long mixes plus a dozen videos.
