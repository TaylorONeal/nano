# Sync pipeline and verify gate (nano 3G)

Lessons from a real install where films played as audio only and the Podcasts menu showed a count but listed nothing. The files were fine. The database wasn't.

## What the firmware actually reads
The nano 3G decides how to treat a track from its record in `iPod_Control/iTunes/iTunesDB`, not from the file's tags.

| Need | iTunesDB field (track record `mhit`) |
|---|---|
| Plays as video | `media_type` at 0xD0 has a video bit: 0x2 movie, 0x20 music video, 0x40 TV show, 0x6 video podcast. `video_flag` at 0xB1 = 1. |
| Is a podcast | `media_type` 0x4 (audio) or 0x6 (video), `remember_position` 0xA6 = 1, `skip_when_shuffling` 0xA5 = 1, album = show name. |
| Not under Compilations | `compilation_flag` 0x1E = 0. |
| Podcasts menu lists shows | A dataset `mhsd` of type 3 holding a playlist whose `mhyp` flags at 0x2A have bit 0x1 set, with one group entry (`mhip` marker at 0x11) per show and one item entry per episode. Without it the menu counts episodes but shows none. |

Some writers only produce an older database layout with no room for these fields. Tagging the files (`stik` 9 for movie, 21 plus `pcst` for podcast) helps importers that read tags, but it can't fix a writer that never stores the result. Use a writer that does, then check. The exact cause on our nano, and a wrapper that fixes it, are in [sync.md](sync.md).

Field offsets come from the open-source iOpenPod project's chunk definitions, which are based on captures of Apple's own output.

## Video encode for 320x240
Apple's published spec for this model: H.264 Baseline up to Level 1.3, 768 kbps, 320x240, 30 fps, with AAC-LC up to 160 kbps. Stay inside it:

```
ffmpeg -i in.mp4 -vf "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2" \
  -r 30 -c:v libx264 -profile:v baseline -level 1.3 -refs 1 -bf 0 \
  -b:v 640k -maxrate 768k -bufsize 1536k -c:a aac -b:a 128k -ar 44100 \
  -movflags +faststart out.m4v
```

## Pipeline
1. Back up `iPod_Control/iTunes/` to an external drive before every write.
2. Encode video to the spec above.
3. Tag: films `stik=9`, podcasts `stik=21` and `pcst=1`, album = show, genre Podcast, compilation off.
4. Import additively. Replace only the tracks you are fixing.
5. Run the gate. Do not eject unless it exits 0:
   `python3 tools/nano_gate.py /Volumes/IPOD --expect "Films"`
6. Eject, then play one video and one podcast on the device itself. The gate proves the database is right; only the screen proves the firmware agrees.

Test the whole pipeline on a copy of the library first if you can. A dry run is cheap; a bad database on the device is not.

## The gate: `tools/nano_gate.py`
Read-only. Needs only Python, plus `ffmpeg` and `ffprobe` for the media checks. It parses the database and fails on: missing or wrong-size files, video tracks not flagged as video, H.264 outside the model's limits (if `ffprobe` is installed), podcast tracks with the wrong type or flags, a missing type-3 Podcasts playlist or show groups, expected playlists that are missing or empty, track lengths or sample rates that don't match the file, and files that don't decode cleanly. A compilation flag on a podcast fails the gate; on any other track it is a warning. It decodes every file, so allow a few minutes.

## Other lessons
- Long files that pass the database checks can still be broken. The gate now decodes each one end to end and compares its real length with the length in the database. A track that stops early usually has a wrong length there.
- If a button misbehaves on every track, old ones included, suspect the hardware, the Hold switch or the firmware before suspecting your files. Reset (Menu + center for about 8 seconds). The nano's diagnostic mode (reset, then hold center + Previous) has a key test.
- External drives that drop off mid-write corrupt files. Plug backup drives directly into the computer, not through a hub.
