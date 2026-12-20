# nano

Fun, safe-ish things to do with an old **iPod nano 3rd generation** (the "fat" video nano, model A1236), over a USB cable, with no screwdriver involved.

The short version: this little thing can't run custom firmware yet, but it plays 320x240 video perfectly. So instead of a live visualizer, you **pre-render** one for each mix and it plays in sync with zero stutter. Add a hidden text adventure in the Notes app, a yoga mode, and some homemade "radio station" mixes, and a 2007 gadget gets a second life.

> **Read the [disclaimers](#disclaimers) first.** Not affiliated with Apple. No warranty. You can lose data. Only use music you own.

![The visualizer styles](previews/styles-grid.png)

## What's in here

| Folder | What it does |
|---|---|
| [`visualizers/`](visualizers/) | Turn any audio file into a nano-safe music video. Nine looks: neon scope, Mandelbrot zoom, spectrum waterfall, Game of Life, 8-bit bars, rewound VHS tape, green-phosphor terminal, "DJ hacker" fractal HUD, and a glitchy 80s boombox. Plus an audio-reactive mandala with kinetic Yoga Sutra cards. |
| [`notes/`](notes/) | Plain-text files for the iPod's Notes app. `NANO BBS` is a choose-your-own-adventure 1986 bulletin-board hack, played with the click wheel. `Yoga` is a linked yoga mode: the four padas, a three-minute breath, and how to watch Mandala TV. |
| [`docs/approach.md`](docs/approach.md) | The order of operations: back up, rescue old music, sync with open-source tools, then poke at the bootrom (read-only). |
| [`docs/radio-mixes.md`](docs/radio-mixes.md) | How to turn your own library into "radio station" mixes: energy arcs, spoken station IDs, cover art that looks like a crate of tapes. |
| [`docs/sync-pipeline.md`](docs/sync-pipeline.md) | Why videos can play as audio and podcasts can vanish, the fields the firmware reads, the video encode spec, and `tools/nano_gate.py`, a read-back check to run before every eject. |
| [`docs/fun-ideas.md`](docs/fun-ideas.md) | Ranked list of what's possible on the 3G and what isn't (yet). |
| [`docs/device.md`](docs/device.md) | Specs, formats, recovery button combos. |
| [`docs/reading-list.md`](docs/reading-list.md) | The best articles, talks and repos on iPod hacking. |
| [`docs/sync.md`](docs/sync.md) | Why synced videos can play as sound only and podcasts can go missing, and the tools we use to fix and check it. |
| [`tools/nano_gate.py`](tools/nano_gate.py) | Read-only health check for an iPod's database and files. |
| [`tools/nano_sync.py`](tools/nano_sync.py) | A cautious sync built on iOpenPod: back up, plan, sync, check again. Uses [`tools/nano_dbversion.py`](tools/nano_dbversion.py). |
| [`tools/encode_film.sh`](tools/encode_film.sh) | Fit your own film to the nano's screen. |
| [`tools/station_id.sh`](tools/station_id.sh) | Make a spoken station ID with the macOS `say` voice. |

## Quick start

```bash
# macOS
brew install ffmpeg libraqm
python3 -m pip install numpy pillow

# a "DJ hacker" video for a song you own
TITLE="RADIO NANO" bash visualizers/make_viz.sh djhacker my-song.m4a

# a yoga mandala with sutra cards
python3 visualizers/mandala.py my-song.m4a my-song-mandala.m4v --sutras visualizers/sutras.tsv

# a glitchy boombox
python3 visualizers/boombox.py my-song.m4a my-song-boombox.m4v --title "RADIO NANO" --glitch 1.0
```

Every output is H.264 Constrained Baseline level 3.0, 320x240, 30 fps, about 1.2 Mbps video plus 160k AAC: inside the nano 3G's spec. That's about 10 MB per minute, so a 4 GB nano holds a few hours of video. Pick favorites. Then add the videos with Finder or [iOpenPod](https://iopenpod.com/) (read [`docs/sync.md`](docs/sync.md) first: our first iOpenPod sync made every video play as sound only) and copy `notes/` into the iPod's `Notes` folder (disk mode on).

Tested here: all nine `make_viz.sh`/`boombox.py` styles and `mandala.py` render and pass an `ffprobe` check, and the same pipeline was loaded onto a real nano 3G. The first load played as sound only because of a database problem. We've since written a corrected database, but haven't yet confirmed video playback on the iPod's screen. Details in [`docs/sync.md`](docs/sync.md).

![Mandala and a sutra card](previews/mandala-and-sutra-card.png)

## The rules this project follows

1. **Back up first.** The whole iPod volume, hidden `iPod_Control` folder included, checksummed, before any sync.
2. **USB only.** No opening the case, no soldering.
3. **Read-only exploits.** If you try [wInd3x](https://github.com/freemyipod/wInd3x), stick to the RAM-only steps (haxed DFU, dump, decrypt). Never write the iPod's flash.
4. **Link, don't redistribute.** Firmware, games and other people's tools live in their upstream projects. This repo links to them.
5. **Your music stays yours.** No audio files in this repo, ever.

## Disclaimers

Please actually read these.

- **Not affiliated with Apple.** This is an independent hobby project. It is not affiliated with, endorsed by, sponsored by or approved by Apple Inc. Apple, iPod, iPod nano, iTunes, Finder, Cover Flow and Mac are trademarks of Apple Inc., registered in the U.S. and other countries. All other product names, trademarks and registered trademarks belong to their respective owners and are used only to identify compatible hardware and software.
- **No warranty. Use at your own risk.** Everything here is provided "as is" under the MIT license, without warranty of any kind. You are responsible for your device and your data. Syncing, restoring or reformatting an iPod can erase everything on it. Back up first.
- **Exploits can brick things and void warranties.** Bootrom/DFU exploit tools like wInd3x run unsigned code on the device. That may void any remaining warranty, may break your iPod, and is your call alone. This repo does not include or distribute any exploit code. It only links to the upstream project and describes the read-only steps we chose to follow.
- **No Apple firmware, no Apple software, no games.** This repo contains no Apple firmware, bootrom dumps, decryption keys, iTunes components or click-wheel game binaries, and you should not open issues or pull requests that add them. If you dump or decrypt your own device's firmware, keep it on your own machine.
- **Only use music you own or have the right to use.** The visualizers render audio you supply. Don't use them to copy, rip, share or publish music you don't have rights to, and don't upload rendered videos containing copyrighted music unless you have permission. Respect copyright law, including the DMCA in the U.S. and its equivalents elsewhere. Don't use anything here to get around DRM or copy protection on media.
- **Laws vary.** Reverse engineering, interoperability and anti-circumvention rules differ by country. Check what applies to you. Nothing here is legal advice.
- **Homage, not affiliation.** The on-screen easter eggs (a towel, the number 42, a certain WOPR, light cycles, 88 mph) are short affectionate nods to 80s and sci-fi pop culture. No affiliation with or endorsement by any of those works or their owners is implied.
- **The yoga text.** The Sanskrit is from Patanjali's Yoga Sutras, which is in the public domain. The English lines are our own short paraphrases, not a formal translation. Nothing here is medical or health advice.

## Licenses

- **Code and docs:** [MIT](LICENSE).
- **Fonts** in `visualizers/fonts/`: Cormorant Garamond and Noto Serif Devanagari, both under the [SIL Open Font License 1.1](visualizers/fonts/). The license texts sit next to the font files. They are bundled unmodified, only so `mandala.py` can render the sutra cards.
- **Upstream tools** (iOpenPod, wInd3x, libgpod, qemu-ipod-nano and others) keep their own licenses. They are linked, not included.

## Credits

Built on the shoulders of the [freemyipod](https://freemyipod.org/) community, [q3k's wInd3x](https://q3k.org/wInd3x.html), [iOpenPod](https://iopenpod.com/), the [Click Wheel Games Preservation Project](https://github.com/Olsro/ipodclickwheelgamespreservationproject), [qemu-ipod-nano](https://github.com/lemonjesus/qemu-ipod-nano), [FFmpeg](https://ffmpeg.org/), and the 2007 [tunequest](https://www.tunequest.org/choose-your-own-adventure-interactive-fiction-for-ipod/20070121/) post that showed iPod Notes could hold an adventure game.

Made with help from Claude.
