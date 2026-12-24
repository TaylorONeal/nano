# The device

- **Model:** iPod nano 3rd generation ("fat" video nano), model A1236, 4 or 8 GB. 30-pin dock connector.
- **SoC:** Samsung S5L8702, the same family as the iPod Classic. 320x240 screen.
- **USB does:** sync, charge, disk mode, DFU. It does not carry audio out; audio and accessory control only come through the dock pins.
- **On a USB-C Mac** you need an adapter. If it doesn't show up through a hub, charge it for a while, reset it, and try a direct port.

## Recovery moves
- **Reset:** hold Menu + Center for about 8 seconds.
- **Disk mode:** reset, then hold Center + Play/Pause as the Apple logo appears ("Do not disconnect").
- **DFU:** hold Menu + Center until it reboots, blanks, shows the logo, and blanks again.
- **Stuck on the Apple logo** is very often a flat battery. Charge it 30 minutes first.

## Formats it plays
- **Audio:** MP3, AAC/M4A, ALAC, WAV, AIFF. Not FLAC, OGG or Opus: transcode those to 256k AAC.
- **Video:** H.264 or MPEG-4 with AAC-LC sound. Numbers [below](#video).
- **Photos:** JPEGs via the sync tool, shown as slideshows with music.
- **Notes:** plain `.txt` files in the iPod's `Notes` folder (disk use on), each under about 4 KB, linkable with `<a href="...">`. See [`../notes/`](../notes/).

## Video

Three limits, from loosest to tightest. The first two rows are [Apple's published spec](https://support.apple.com/112552) for this iPod. The last is ours.

| | Size | Video | Audio |
|---|---|---|---|
| Apple, H.264 Baseline up to level 3.0 | up to 640x480, 30 fps | up to 2.5 Mbps | AAC-LC up to 160 kbps, 48 kHz |
| Apple, H.264 Low-Complexity Baseline | up to 640x480, 30 fps | up to 1.5 Mbps | same |
| **What we make**: H.264 Constrained Baseline level 1.3 | 320x240, 30 fps | 640 kbps target, 768 kbps buffer refill | AAC-LC 128 kbps, 44.1 kHz |

The screen is 320x240, so extra resolution is wasted on it. Ours is smaller than it has to be because flat pixel art compresses well, a 4 GB iPod fills up fast, and we'd like some room to be wrong.

Both `nano_tv.py` and [`encode_film.sh`](../tools/encode_film.sh) use the last row. Apple also lists MPEG-4 Simple Profile up to 2.5 Mbps, which nothing here uses.
