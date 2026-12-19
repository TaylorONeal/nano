# What you can do with a nano 3G, ranked

Checked December 2026. USB only, no opening the case.

**Short version:** the nano 3G can't run live music visualizers. There's no custom firmware for it yet, and Rockbox doesn't run on it. What it does play well is 320x240 video, so pre-render the visualizer and it plays in perfect sync. Real code on the device is possible later through wInd3x, but that's a research project, not an install.

| # | Idea | Works on 3G? | Risk | Effort |
|---|---|---|---|---|
| 1 | Visualizer music videos for each mix ([`visualizers/`](../visualizers/)) | Yes, stock video | None | Low |
| 2 | "Fractal TV": 5 to 20 minute ambient loops as a Videos playlist on repeat | Yes | None | Low |
| 3 | Photo slideshow art: fractal frames as an album, with music | Yes, stock Photos | None | Low |
| 4 | Notes adventure games and liner notes ([`notes/`](../notes/)) | Yes, Notes app | None | Low to medium |
| 5 | Apple's official click-wheel games, via the [preservation project](https://github.com/Olsro/ipodclickwheelgamespreservationproject) | Yes, nano 3G and up | Low | Medium (authorization steps) |
| 6 | Linux boot log on the screen via wInd3x + U-Boot ([freemyipod Linux](https://freemyipod.org/wiki/Linux)) | Partly | Low, tethered | High |
| 7 | Bare-metal demo on the LCD via haxed DFU | In principle | Low, tethered | Very high (write your own LCD driver) |
| 8 | Custom themes, icons or fonts | No tool exists for the 3G | Medium | Very high |
| 9 | Live visualizer like Rockbox's | No | n/a | n/a |

## Notes on the hard stuff
- **wInd3x** gives a tethered "haxed DFU" on the nano 3G that runs unsigned images. Its device table marks 3G custom firmware as "soon". On some later nanos and the Classic it already boots a modified OS.
- The 3G shares its SoC with the iPod Classic. [Public firmware research](https://github.com/giek2000/ipod-classic-firmware-research) says the OS image's main protection is encryption, which is why custom firmware on the 3G looks plausible. Nobody has shipped it.
- **[qemu-ipod-nano](https://github.com/lemonjesus/qemu-ipod-nano)** emulates the 3G (LCD, JPEG, click wheel). The safe place to try a bare-metal demo before going near a real device.
- **Themes:** [`ipod_theme`](https://github.com/nfzerox/ipod_theme) covers the nano 6G/7G only. On the 3G, icons and wallpapers live inside the encrypted OS image.

## Twists we liked
- A green-terminal HUD that says `> RADIO NANO // DECK A` with a blinking cursor and a red LIVE light.
- A boombox whose cassette reels spin with the music and whose VU needles track left and right.
- Easter-egg tickers: one line every few seconds from 80s sci-fi.
- A yoga mode where the mandala breathes with the bass and a sutra card fades in every 30 seconds.
- A Notes adventure whose final screen sends you to a playlist. The game is the liner notes.

## More things that worked
- **Your own films as a Videos playlist.** Letterbox anything you made to the nano's screen and spec:
  ```bash
  ffmpeg -i my-film.mov -vf "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p" \
    -c:v libx264 -profile:v baseline -level 3.0 -b:v 1200k -maxrate 1400k -bufsize 1400k \
    -c:a aac -b:a 160k -ar 44100 -ac 2 -movflags +faststart my-film.m4v
  ```
- **Homemade podcasts with offline text-to-speech.** Write short spoken-word episodes, render them locally with an offline TTS engine (for example [Kokoro](https://github.com/hexgrad/kokoro), Apache-2.0), encode to AAC, and sync them as podcasts so the nano remembers your place. Nothing leaves your machine.
