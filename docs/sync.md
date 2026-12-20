# Syncing video and podcasts so they show up

On our nano 3G, a sync that looked fine on the Mac went wrong on the iPod:

- Videos played as sound only.
- The Podcasts menu counted the episodes but listed none of them.

The files were good. The database we wrote was not.

## The cause

The iPod keeps its library in one file, `iPod_Control/iTunes/iTunesDB`. Each track has a record there, and byte offset `0xD0` in that record says what the track is: music, video or podcast.

Our nano reports `DBVersion=3` about itself. iOpenPod 1.68.1 used that number as the version of the database it wrote. Version 3 records are 156 bytes long, so they end before `0xD0`. The "this is a video" setting was dropped without an error.

[`tools/nano_dbversion.py`](../tools/nano_dbversion.py) makes iOpenPod write version `0x30` with full 624-byte records. It changes iOpenPod only while it runs; the installed copy isn't edited.

**Status:** the new database has been written to our nano and reads back correctly, with every video and podcast marked as one. We haven't yet confirmed on the iPod's own screen that the menus and playback are fixed. Treat this as a likely fix until this page says otherwise.

The fields the firmware reads are listed in [sync-pipeline.md](sync-pipeline.md).

## The tools

| Tool | What it does |
|---|---|
| [`tools/nano_gate.py`](../tools/nano_gate.py) | Reads the iPod's database and files and lists what looks wrong. Never writes to the iPod. Needs Python; `ffmpeg` and `ffprobe` for the media checks. |
| [`tools/nano_sync.py`](../tools/nano_sync.py) | Backs up the database, shows the plan, syncs with iOpenPod's engine, sets the video and podcast fields, then runs the gate again. |
| [`tools/encode_film.sh`](../tools/encode_film.sh) | Fits a video you own to 320x240 with black bars, under 768 kbps. |

### Check an iPod

```bash
python3 tools/nano_gate.py /Volumes/IPOD
```

Exit code 0 means every check passed. It decodes every file, so allow a few minutes. A pass means the database is consistent and the files decode on your computer. It can't tell you what the iPod will do with them, so play one video and one episode before you trust it.

### Sync

Back up the **whole** iPod first ([approach.md](approach.md)). The tool's own backup covers the database, artwork and device folders, not your music.

You need iOpenPod 1.68.1, `ffmpeg` and Chromaprint (`brew install ffmpeg chromaprint`). Other iOpenPod versions may have moved the parts this tool relies on. Run it with the Python that iOpenPod is installed in. For a `uv tool` install:

```bash
PY=~/.local/share/uv/tools/iopenpod/bin/python

# show the plan; writes nothing to the iPod
$PY tools/nano_sync.py --src ~/nano/music --src ~/nano/videos --src ~/nano/podcasts --backups ~/nano-backups

# do it, and eject only if the last check passes
$PY tools/nano_sync.py --src ~/nano/music --src ~/nano/videos --src ~/nano/podcasts --backups ~/nano-backups --go --eject
```

- **Name every source folder, every time.** A folder you leave out looks like music you deleted. The tool stops if a sync would remove music.
- To swap in a repaired copy of a song, add `--replace "Song Title"`. Otherwise it stops when a music file has changed.
- Videos need a video extension such as `.m4v`. Podcast episodes need the genre `Podcast`, and the show name as the album.
- It only runs on a nano 3G.

We ran this on one iPod, on macOS. Read the plan before you add `--go`.

## Other things that bit us

**An `.m4a` that turned to noise after tagging.** Our tagger moved the audio inside the file but didn't update the `co64` table that says where the audio is. Decode a file after you tag it:

```bash
ffmpeg -v error -i song.m4a -f null -
```

No output means it decoded cleanly.

**An MP3 with the wrong length.** A variable-bitrate MP3 with no length header makes software guess. Ours was listed as 2:03 and really ran 3:54. This adds the header without re-encoding:

```bash
ffmpeg -i song.mp3 -c copy -write_xing 1 fixed.mp3
```

**Bitrate.** The nano 3G's spec allows H.264 Baseline level 3.0 at up to 640x480. For 320x240 the gate also checks against a tighter target, level 1.3 at 768 kbps, which is what `encode_film.sh` makes. The visualizer scripts use about 1.2 Mbps, which is inside the wider spec.
