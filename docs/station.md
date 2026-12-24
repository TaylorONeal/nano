# Programming the station

Two thousand shuffled songs is a hard drive. Eight long mixes with names, voices and covers is a radio station. This page is about making the second one out of the first, with music you own.

## 1. Find your home base

Export your liked songs or play history from wherever you listen; many services let you. Pull out genre, tempo and energy if they're in there. The median tempo and energy say where you live. The top genres say which mixes to build.

## 2. Index what you actually own

Walk your music folders and record path, artist, title, genre, BPM, key, length and format for each file. `ffprobe` or [mutagen](https://github.com/quodlibet/mutagen) will read them. Estimate BPM where the tag is missing. Convert whatever the nano can't play (FLAC, OGG, Opus) to 256k AAC.

## 3. Pick six to eight mixes

| Mix | The rule |
|---|---|
| Sunrise | melodic, rising energy, nothing harsh in the first 20 minutes |
| Singalong night | songs you know every word of, loud chorus first |
| Groove | a tight tempo window, say 116 to 127 BPM, so it flows like a DJ set |
| Peak hour | high energy only |
| Rush | the fastest tempo band you own, whatever that is for you |
| Bootleg bin | remixes, mashups and covers |
| Found on this iPod | whatever was on it when you rescued it, as a time capsule |
| Flow | slow to steady to slow, for a workout, a walk or a yoga class |

## 4. Give each one a shape

Warm-up, build, peak, come-down. Sort by BPM and energy inside each part. Two rules do most of the work of making it sound like a person chose it: never the same artist twice in a row, and about three tracks per artist at most.

## 5. Make it a station

- **Station ID.** Track one is a few seconds of a voice saying the name. On a Mac: `bash tools/station_id.sh "You're tuned to Radio Nano. Peak hour." id.m4a Daniel`. Different voice for each mix.
- **Cover.** One square image per mix in one style, with the same album artist on every track, so Cover Flow shows a row of matching tapes.
- **Video.** One channel per mix: `python3 visualizers/nano_tv.py deck peak-hour.m4a --title "PEAK HOUR"`. DECK or ARCADE for the loud ones, TRACKER for the electronic ones, MANDALA for the calm ones.
- **Ident.** `python3 visualizers/nano_tv.py ident station-ident.m4v` makes five seconds of colour bars for the top of the Videos playlist.
- **Playlist.** One each. Then point the end of [NANO BBS](../notes/) at the mix you want people to find, and the game becomes the liner notes.

The channels assume one steady tempo. A mix that moves from 90 to 128 BPM will slip off the beat grid somewhere, so render tight-tempo mixes first and use MANDALA for the wanderers.

## 6. Adding songs later

Don't rebuild from scratch. Spread new tracks through each mix so none of them gets a lump of new stuff at the end, and leave the opener and closer alone. Keep a checksummed copy of every added file on an external drive before you sync.

## 7. Side playlists

- **Originals.** If you make music, it gets its own playlist.
- **Calm mode.** A slow one to sit beside the MANDALA videos.
- **Home movies.** Your own films, fitted to the screen with `tools/encode_film.sh`.

## Will it fit?

Audio at 256k is about 2 MB a minute. Video from these channels is about 6 MB a minute, sound included. So an hour-long mix is roughly 115 MB as audio and 345 MB as video.

On a 4 GB nano, eight one-hour mixes as audio come to a bit under 1 GB, and six of them as video to about 2 GB. That leaves room for podcasts and regret.

When it's ready, load it with the plan, sync, check routine in [Sync and the database](sync.md).
