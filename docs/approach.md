# Backup and loading

Order matters. Finish and check each step before you start the next, because step 1 is what gets you out of trouble in all the others.

## 1. Back up the whole thing
1. Mount the iPod (use disk mode if it doesn't mount). Check it shows up: `system_profiler SPUSBDataType` and `diskutil list` on macOS.
2. Copy the entire volume, hidden folders included, to an external drive: `rsync -a /Volumes/<IPOD>/ /path/to/backup-YYYY-MM-DD/`.
3. Verify: compare file counts and checksums against the iPod before you change anything.
4. Every later sync: keep a checksummed copy of every file you add on an external drive first.

The music on an old iPod is stored under `iPod_Control/Music/F00..F49` with scrambled four-letter filenames. Your iPod's database (`iPod_Control/iTunes/iTunesDB`) is what maps those to titles, so keep it in the backup.

## 2. Rescue the old music (if it's yours)
Old iPods are time capsules. To get the songs back with real names, read each file's tags (with `ffprobe`, [mutagen](https://github.com/quodlibet/mutagen) or similar) and copy them out as `Artist/Album/NN Title.ext`. Keep the originals in the backup untouched.

## 3. Sync with an open-source tool
- **macOS Finder** still syncs the nano natively.
- **[iOpenPod](https://iopenpod.com/)** (GPL-3.0, macOS 12.3+): an open source iTunes replacement. Music, playlists, photos, podcasts, backups. Open the iPod and check it reads correctly before your first sync.
- **[libgpod](https://github.com/fadingred/libgpod)**-based tools (Strawberry, gtkpod) on Linux.

Gotchas we hit:
- A sync tool manages the whole library. If you sync from a folder, a later sync from a different folder can remove the first folder's music. Keep one source of truth.
- macOS can block a scripted eject while a Finder window has the iPod open. Eject from Finder.
- A double space or odd character in a filename can break a batch render. Sanitize names first.
- iOpenPod 1.68.1 wrote our nano a database too old to say which tracks are videos or podcasts, so videos played as sound only and podcast episodes didn't list. Cause, likely fix and tools: [Sync and the database](sync.md).
- Tagging can damage a file without any warning. Decode every file after you tag it. How: [other things that bit us](sync.md#other-things-that-bit-us).
- Before you eject, read the database back with [the gate](sync.md#check-an-ipod). Then play one video and one podcast episode on the iPod itself.

## 4. Load the fun stuff
- Render a [channel](../visualizers/). Test **one** on the device before rendering the rest.
- Copy the two folders in [`notes/`](../notes/) into the iPod's `Notes` folder. Check that the Sanskrit diacritics (ā ṛ ś) display; if you see boxes, strip them.
- Read back playlists and counts, eject safely, check Cover Flow.

## 5. Optional: the bootrom (read-only)
[wInd3x](https://github.com/freemyipod/wInd3x) is a tethered bootrom/DFU exploit by q3k that works on the nano 3G. It runs unsigned code from RAM; a reboot clears it. Read [the writeup](https://q3k.org/wInd3x.html) first.

What we did and didn't do:
- Only the read-only, RAM-only commands from the upstream README (haxed DFU, bootrom dump, firmware decrypt).
- Never wrote the iPod's NOR or NAND flash.
- Upstream regularly tests on Linux; macOS was untested at the time of writing. A Linux VM or a Raspberry Pi is the fallback.
- Anything you dump stays on your machine. Don't publish Apple firmware or keys.

Follow the upstream instructions, not a copy here; they change. Read [the exploit section of LEGAL.md](../LEGAL.md#exploits-and-firmware) before you start: done wrong, this can brick a device.
