# Credits

Nobody invents a scrolling waveform in 2026. Here's who we learned from. "Borrowed" means we took the idea and drew our own version; no code or artwork from any of these is in the repo unless it says so.

## Ideas we borrowed

| Where it shows up | Where it's from |
|---|---|
| ARCADE: your song is the level | [Vib-Ribbon](https://en.wikipedia.org/wiki/Vib-Ribbon) (NanaOn-Sha, directed by Masaya Matsuura, PlayStation, 1999), which built levels from whatever music CD you put in. Also [Audiosurf](https://en.wikipedia.org/wiki/Audiosurf) (Dylan Fitterer), which did it with your music files. |
| TRACKER: the scrolling pattern grid | Karsten Obarski's [Ultimate Soundtracker](https://en.wikipedia.org/wiki/Ultimate_Soundtracker) for the Amiga, 1987, which gave trackers their name, and the family of programs that followed it. |
| DECK: two waveforms, one for now and one for the whole track | A convention of digital DJ gear generally. |
| MANDALA: moving the colours and leaving the picture alone | Colour cycling, as shown by Mark Ferrari in his GDC talk [8 Bit & '8 Bitish' Graphics-Outside the Box](https://gdcvault.com/play/1023586/8-Bit-8-Bitish-Graphics). |
| NANO BBS: a game inside iPod Notes | [tunequest's 2007 post](https://www.tunequest.org/choose-your-own-adventure-interactive-fiction-for-ipod/20070121/) on interactive fiction for the iPod. |

## Papers behind the pictures

These are the ideas our code is a small, simple version of. It doesn't implement any of them in full.

- **Hearing the hits.** J. P. Bello, L. Daudet, S. Abdallah, C. Duxbury, M. Davies and M. B. Sandler, "A Tutorial on Onset Detection in Music Signals", *IEEE Transactions on Speech and Audio Processing* 13(5), 1035-1047, 2005.
- **Finding the beat.** D. P. W. Ellis, "Beat Tracking by Dynamic Programming", *Journal of New Music Research* 36(1), 51-60, 2007. [doi:10.1080/09298210701653344](https://doi.org/10.1080/09298210701653344)
- **Shading with too few colours.** B. E. Bayer, "An optimum method for two-level rendition of continuous-tone pictures", *IEEE International Conference on Communications, Conference Record*, 26-11 to 26-15, 1973.

## Specs we checked against

- Apple, [iPod nano (3rd generation) technical specifications](https://support.apple.com/112552).
- Field offsets in the iPod database: the [iOpenPod](https://iopenpod.com/) project's definitions.

## Software you'll be running

| | For |
|---|---|
| [FFmpeg](https://ffmpeg.org/), with x264 | reading songs, writing video |
| [NumPy](https://numpy.org/) | everything between those two |
| [iOpenPod](https://iopenpod.com/) | writing the iPod's library |
| [Chromaprint](https://acoustid.org/chromaprint) | matching songs during a sync |
| [HarfBuzz](https://harfbuzz.github.io/) | shaping the Devanagari, once |

## In the repo

- **Noto Serif Devanagari**, by the Noto project, under the [SIL Open Font License 1.1](visualizers/fonts/OFL-NotoSerifDevanagari.txt). Bundled unmodified.
- **The Yoga Sutras** are Patanjali's. An AI agent wrote out the Sanskrit lines, and nobody has checked them against an edition. The English paraphrases are ours. So are the mistakes in both.

## The people keeping old iPods alive

[freemyipod](https://freemyipod.org/), [q3k's wInd3x](https://q3k.org/wInd3x.html), [qemu-ipod-nano](https://github.com/lemonjesus/qemu-ipod-nano) and the [Click Wheel Games Preservation Project](https://github.com/Olsro/ipodclickwheelgamespreservationproject). More in the [reading list](docs/reading-list.md).

Made with help from Claude.

Missing from this page and shouldn't be? [Open an issue](https://github.com/TaylorONeal/nano/issues).
