# Visualizers

Pre-rendered music videos the nano 3G can play. You bring the audio (your own), these make the picture.

Every script outputs a `.m4v`: H.264 Constrained Baseline L3.0, 320x240, 30 fps, about 1.2 Mbps, with AAC-LC 160k audio.

## Setup
```bash
brew install ffmpeg libraqm      # macOS. libraqm shapes Devanagari correctly.
python3 -m pip install numpy pillow
```
On Linux: `apt install ffmpeg libraqm0 fonts-dejavu` plus the same pip packages.

## `make_viz.sh` (ffmpeg only, fast)
```bash
bash make_viz.sh <style> <audio> [out.m4v]
TITLE="RADIO NANO" FRACTAL=0.25 bash make_viz.sh djhacker song.m4a
```
| Style | Look |
|---|---|
| `neon` | glowing stereo vectorscope with motion trails and a hue drift |
| `fractal` | endless Mandelbrot zoom with a beat-tinted spectrum layered on top |
| `cqt` | piano-roll spectrum and waterfall |
| `life` | Game of Life colony with the waveform pulsing through it |
| `pixel` | chunky 8-bit spectrum bars on a pixel grid |
| `vhs` | rewound tape: fractal plus spectrum, chroma bleed, tracking glitches, PLAY ▶ timecode |
| `hacker` | green-phosphor terminal: `C:\> RADIO NANO.EXE`, scope plus spectrum |
| `djhacker` | pixel fractal dive, neon EQ, terminal HUD, red LIVE light, VHS damage, easter-egg ticker |

Knobs: `TITLE` sets the on-screen name. `FRACTAL=0..1` dims the fractal in `djhacker` (0 = pure EQ). `FONT` points at a monospace TTF if the default isn't found.

## `boombox.py`
```bash
python3 boombox.py song.m4a song-boombox.m4v --title "RADIO NANO" --glitch 1.0
```
Cassette reels that spin with the music, twin VU needles, a 16-band LED EQ with peak caps, beat-triggered slice tears and RGB split. `--glitch 0..2` sets the damage. Renders faster than real time.

## `mandala.py`
```bash
python3 mandala.py song.m4a song-mandala.m4v --sutras sutras.tsv
```
Bass drives the lotus petals and a breathing Flower of Life, mids spin the yantra triangles, highs make the dot ring sparkle. With `--sutras sutras.tsv`, every 30 seconds the mandala dims behind a gold frame and a card animates in: Devanagari, then the transliteration, then a plain-English line word by word. `sutras.txt` is a simpler one-caption-per-line format. Renders at about 0.7x real time, so a 60-minute mix takes about 45 minutes.

Fonts in `fonts/` are Cormorant Garamond and Noto Serif Devanagari, under the SIL Open Font License 1.1 (texts included).

## Tips
- Render one video and test it on the device before batch-rendering a whole library.
- About 10 MB per minute. A 60-minute mix is about 600 MB.
- Tag outputs with title, artist and album so they sort as music videos.
- Easter eggs in the tickers are short nods to 80s sci-fi. Edit the `EGGS` lists to make them yours.
