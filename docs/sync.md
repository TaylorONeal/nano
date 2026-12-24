# Sync and the database

On our nano 3G, a sync that looked fine on the Mac went wrong on the iPod:

- Videos played as sound only.
- The Podcasts menu counted the episodes and listed none of them.

The files were good. The database we wrote was not.

**Status:** a corrected database has been written to our nano and reads back correctly, with every video and podcast marked as one. We haven't confirmed on the iPod's own screen that the menus and playback are fixed. All of this was one iPod, on macOS, with iOpenPod 1.68.1. Treat it as a likely fix until this paragraph says otherwise.

## The cause

The iPod keeps its library in one file, `iPod_Control/iTunes/iTunesDB`. Each track has a record there, and byte `0xD0` of that record says what the track is: music, video or podcast.

Our nano reports `DBVersion=3` about itself. iOpenPod 1.68.1 took that as the version of the database to write. Version 3 records are 156 bytes long, so they end before `0xD0`. The "this is a video" setting was dropped without an error.

[`tools/nano_dbversion.py`](../tools/nano_dbversion.py) makes iOpenPod write version `0x30` with full 624-byte records. It changes iOpenPod only while it runs. The installed copy isn't edited.

## The tools

| Tool | What it does |
|---|---|
| [`nano_gate.py`](../tools/nano_gate.py) | Reads the iPod's database and files and lists what looks wrong. Never writes to the iPod. |
| [`nano_sync.py`](../tools/nano_sync.py) | Backs up the database, shows the plan, syncs with iOpenPod's engine, sets the video and podcast fields, runs the gate again. |
| [`encode_film.sh`](../tools/encode_film.sh) | Fits a video you own to 320x240 with black bars. |

## Check an iPod

```bash
python3 tools/nano_gate.py /Volumes/IPOD
```

Exit code 0 means every check passed. It decodes every file, so allow a few minutes. Add `--expect "Films"` to insist that a playlist exists and isn't empty.

It fails on:

- files that are missing, the wrong size, or don't decode cleanly
- videos not marked as video, or outside this model's H.264 limits
- podcasts with the wrong type or flags, or missing from the Podcasts list
- lengths and sample rates that don't match the file

A compilation flag fails a podcast and is a warning on anything else. The media checks need `ffmpeg` and `ffprobe`; the rest is plain Python.

A pass means the database is consistent and the files decode on your computer. It can't tell you what the iPod will do with them. Play one video and one episode before you trust it.

## Sync

Back up the **whole** iPod first ([how](approach.md#1-back-up-the-whole-thing)). The tool's own backup covers the database, artwork and device folders, not your music.

You need iOpenPod 1.68.1, `ffmpeg` and Chromaprint (`brew install ffmpeg chromaprint`). Other iOpenPod versions may have moved the parts this relies on. Run it with the Python that iOpenPod is installed in. For a `uv tool` install:

```bash
PY=~/.local/share/uv/tools/iopenpod/bin/python

# show the plan; writes nothing to the iPod
$PY tools/nano_sync.py --src ~/nano/music --src ~/nano/videos --src ~/nano/podcasts --backups ~/nano-backups

# do it, and eject only if the last check passes
$PY tools/nano_sync.py --src ~/nano/music --src ~/nano/videos --src ~/nano/podcasts --backups ~/nano-backups --go --eject
```

- **Name every source folder, every time.** A folder you leave out looks like music you deleted. The tool stops if a sync would remove music.
- To swap in a repaired copy of a song, add `--replace "Song Title"`. Otherwise it stops when a music file has changed.
- Videos need a video extension such as `.m4v`. Podcast episodes need the genre `Podcast` and the show name as the album.
- It only runs on a nano 3G.

Read the plan before you add `--go`. Afterwards, eject and play one video and one podcast on the device. Only the screen proves the firmware agrees.

## The fields the firmware reads

The nano 3G decides how to treat a track from its record in the database, not from the file's tags.

| Need | Field |
|---|---|
| Plays as video | `media_type` at `0xD0` has a video bit: `0x2` movie, `0x20` music video, `0x40` TV show, `0x6` video podcast. `video_flag` at `0xB1` = 1. |
| Is a podcast | `media_type` `0x4` (audio) or `0x6` (video), `remember_position` at `0xA6` = 1, `skip_when_shuffling` at `0xA5` = 1, album = show name. |
| Stays out of Compilations | `compilation_flag` at `0x1E` = 0. |
| Podcasts menu lists shows | An `mhsd` dataset of type 3 holding a playlist whose `mhyp` flags at `0x2A` have bit `0x1` set, with one group entry (`mhip` marker at `0x11`) per show and one item entry per episode. Without it the menu counts episodes and shows none. |

Track offsets are inside the `mhit` record. They come from the open-source iOpenPod project's definitions, which are based on captures of Apple's own output.

Tagging the files (`stik` 9 for a movie, 21 plus `pcst` for a podcast) helps importers that read tags. It can't fix a writer that never stores the result.

## Other things that bit us

**An `.m4a` that turned to noise after tagging.** Our tagger moved the audio inside the file and didn't update the `co64` table that says where the audio is. Decode a file after you tag it:

```bash
ffmpeg -v error -i song.m4a -f null -
```

No output means it decoded cleanly.

**An MP3 with the wrong length.** A variable-bitrate MP3 with no length header makes software guess. Ours was listed as 2:03 and really ran 3:54. This adds the header without re-encoding:

```bash
ffmpeg -i song.mp3 -c copy -write_xing 1 fixed.mp3
```

**A track that stops early** usually has a wrong length in the database. The gate compares the two.

**A button that misbehaves on every track**, old ones included, is probably hardware, the Hold switch or the firmware. Suspect those before your files. Reset with Menu + Center for about 8 seconds. The nano's diagnostic mode (reset, then hold Center + Previous) has a key test.

**An external drive that drops off mid-write** corrupts files. Plug backup drives straight into the computer, not through a hub.

**Bitrate.** The gate checks 320x240 video against our own tight target as well as Apple's wider one. Both are in [The device](device.md#video).
