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
- **Video:** H.264 Baseline, up to 640x480, 30 fps, with AAC-LC audio. The scripts here output Constrained Baseline L3.0 at 320x240, about 1.2 Mbps + AAC 160k, about 10 MB a minute. [`../tools/encode_film.sh`](../tools/encode_film.sh) uses a tighter target: level 1.3, at most 768 kbps.
- **Photos:** JPEGs via the sync tool, shown as slideshows with music.
- **Notes:** plain `.txt` files in the iPod's `Notes` folder (disk use on), each under about 4 KB, linkable with `<a href="...">`. See [`../notes/`](../notes/).
