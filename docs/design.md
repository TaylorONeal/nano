# Design

The brief was four words: DJ, coder, retro, gamer. The hard part is that the screen is two inches wide.

## The one idea

The iPod can't run our code, so nothing can react live. That sounds like a loss until you notice what it buys: the renderer gets to hear the whole song first. Everything here tries to show you something a live visualizer couldn't.

- **DECK** shows the future. The top strip is the whole track. The one under it is the next few seconds, so you can see the drop walking toward you.
- **TRACKER** shows the score. It works out a pattern grid from the audio, so a row is a sixteenth note and the cells fill in where hits were detected.
- **ARCADE** has to know the ending. A jump that lands on a beat has to leave the ground before it, and the level has to exist before the first note plays.
- **MANDALA** breathes in bars. One wave of colour travels outward per bar, which only works if you know where the bars are.

## The channels, up close

### 1 DECK

![DECK at four moments](../previews/ch1-deck.png)

The platter turns at exactly 33 1/3. Flags mark where the song changes. The waveform moves a whole number of pixels per frame, so it slides without shimmering.

### 2 TRACKER

![TRACKER at four moments](../previews/ch2-tracker.png)

Trackers are the music programs where a song is a scrolling spreadsheet. You type notes in, sound comes out. This one runs in reverse. KICK, SNARE and HAT cells appear only where a hit was detected, and LEAD is the strongest pitch in each sixteenth. It mishears things, especially hats. On the test tune it caught all 40 kicks and all 22 snares, found 60 of 84 hats, and imagined 23 more.

### 3 ARCADE

![ARCADE at four moments](../previews/ch3-arcade.png)

An attract mode: the demo a cabinet plays to itself when nobody has put a coin in. The runner is a small portable TV called Pip. Coins sit at the hats and pay 10, checkpoints sit at section changes and pay 100, and the ground follows the bass. Pip never misses, because Pip has heard the song.

### 4 MANDALA

![MANDALA at four moments](../previews/ch4-mandala.png)

One 45-degree wedge, folded eight times, so the symmetry is exact. No flashes and no strobing. With `--sutras`, a verse card comes up every 30 seconds:

![A Yoga Sutra card in Devanagari, transliteration and English](../previews/sutra-card.png)

## The rules

**Two grids.** Art is drawn at 160x120 and doubled. Type is drawn at 320x240. Chunky pictures, readable words.

**Sixteen colours.** One palette for every channel and every picture in this repo, with one accent colour per channel: amber, mint, rose, sand.

**One font.** 5x7 pixels, drawn by hand for this project and stored as text in [`font.txt`](../visualizers/station/font.txt), where you can edit it with a keyboard.

**Whole pixels only.** Nothing moves by half a pixel. Shading is an ordered dither that stays put on the screen.

**No fake damage.** The first version had scanlines, grain, blur, glitch tears and tape noise. It looked busy on a laptop and like mud on a small screen, and all that noise ate the bitrate. Compression is the only filter this thing needs.

## Does it survive the encoder?

The left side is what we draw. The right side is the same frame after the nano-sized encode.

![Before and after H.264 encoding](../previews/after-h264.png)

And these are frames at the size they're actually drawn, no enlargement:

![One frame from each channel at 320 by 240](../previews/one-to-one.png)

## About the pictures

`python3 tools/make_previews.py` redraws every image in `previews/` from the bundled test tune. They're frames from the renderer, not mockups and not photos of an iPod. Change a channel, run it again, and the picture changes in the same commit.

Where the ideas came from is in [CREDITS.md](../CREDITS.md).
