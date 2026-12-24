# Channels

Song in, nano-sized video out.

```bash
python3 nano_tv.py deck my-song.m4a
```

That writes `my-song-deck.m4v` next to the song. You need Python 3.9 or newer, numpy and ffmpeg, and nothing else. Setup help is in [Start here](../docs/start-here.md).

## Pick one

| Channel | Good for | Picture |
|---|---|---|
| `deck` | mixes, anything with a drop | [see it](../previews/ch1-deck.png) |
| `tracker` | drum-heavy, electronic, chiptune | [see it](../previews/ch2-tracker.png) |
| `arcade` | upbeat songs with clear sections | [see it](../previews/ch3-arcade.png) |
| `mandala` | slow music, yoga, falling asleep | [see it](../previews/ch4-mandala.png) |
| `ident` | five seconds of colour bars and a callsign, for the top of a playlist | [see it move](../previews/station.gif) |

## Options

```bash
python3 nano_tv.py <channel> [audio] [output.m4v] [options]
```

| Option | What it does |
|---|---|
| `--demo` | use the built-in 24-second tune in place of a song |
| `--title "NAME"` | the name on screen; otherwise it's the file name |
| `--bpm 128` | set the tempo when the guess is wrong |
| `--offset 0.35` | seconds to the first beat, used with `--bpm` |
| `--sutras sutras.tsv` | `mandala` only: a verse card every 30 seconds |

`ident` takes no song: `python3 nano_tv.py ident station-ident.m4v`.

## When the tempo is wrong

Beat detection can't always tell 72 from 144. Neither can people. In our tests a 72 BPM pattern was read as 144 and a 174 BPM one as 87. If the picture runs at double or half speed, tell it the tempo with `--bpm`. If the beat is right but sits early or late, add `--offset`.

It assumes one steady tempo. A band that speeds up, or a mix that changes tempo between tracks, will drift off the grid. `mandala` hides that best and `tracker` hides it worst.

A long mix also gets at most eight sections, so an hour has a few big landmarks and not forty small ones.

## Time and space

Measured on one Mac, with the test tune:

| | Length | Size |
|---|---|---|
| Any channel | 24 seconds | 1.7 to 2.3 MB |
| `deck` | 60 minutes | about 343 MB |

The hour took about 3 minutes to render and 1.7 GB of memory. Slower machines and other channels will differ. On something small, render one mix at a time.

## What comes out

320x240 at 30 frames a second, H.264 Constrained Baseline level 1.3, AAC-LC audio at 128 kbps. The encoder aims for 640 kbps of video and refills its buffer at 768. On the test tune the average stayed between 447 and 621 kbps. Single busy seconds reached 1.26 Mbps, which the buffer allows for.

That's tighter than Apple's published limit for this iPod, on purpose. The comparison is in [The device](../docs/device.md#video). To use more bits:

```bash
NANO_PROFILE=wide python3 nano_tv.py arcade my-song.m4a     # level 3.0, about 1.2 Mbps
```

## Verse cards

[`sutras.tsv`](sutras.tsv) has 17 verses, tab-separated: number, Devanagari, transliteration, English. The English lines are our own short paraphrases. An AI agent wrote out the Sanskrit and it hasn't been checked against an edition ([details](../LEGAL.md#the-yoga-text)).

You can change the English and the transliteration in any text editor. The Devanagari is drawn from pre-shaped bitmaps in `station/devanagari.npz`, so if you edit or add a Sanskrit line, rebuild that file with `python3 station/build_devanagari.py`. That one step needs HarfBuzz's `hb-view` (`brew install harfbuzz`).

## The old commands

`make_viz.sh`, `boombox.py` and `mandala.py` still run, and send you to the nearest new channel.

| Old | Now |
|---|---|
| `make_viz.sh pixel`, `boombox.py` | `deck` |
| `make_viz.sh vhs`, `hacker`, `djhacker` | `tracker` |
| `mandala.py` | `mandala` |
| `make_viz.sh neon`, `cqt`, `fractal`, `life` | retired; it says so and stops |

`TITLE` still works. `FRACTAL`, `FONT` and `--glitch` are ignored with a note.

## Poking at the code

| File | Job |
|---|---|
| `nano_tv.py` | the command |
| `station/engine.py` | listens to the song, runs the encoder |
| `station/gfx.py`, `font.txt` | palette, drawing, the typeface |
| `station/deck.py`, `tracker.py`, `arcade.py`, `mandala.py`, `ident.py` | one file per channel |
| `station/demo_tune.py` | the test tune, as code |

A channel is a class that takes the analysed track and has a `frame(i)` that returns a picture. Copy the shortest one, break it, and see [Contributing](../CONTRIBUTING.md).
