# Start here

Three paths. Each one works on its own, and each one is a fine place to stop.

| Path | You need |
|---|---|
| [One: no iPod](#path-one-no-ipod) | a computer |
| [Two: one song on a real iPod](#path-two-one-song-on-a-real-ipod) | a nano 3G, a data cable, a song you own |
| [Three: run the station](#path-three-run-the-station) | the above, plus a music library |

## Words you'll run into

- **nano 3G**: the third-generation iPod nano from 2007, model A1236. Short, wide and fat. "3G" means generation. It has never heard of a cell network.
- **Channel**: one of the four video looks.
- **Render**: draw every frame ahead of time and save a video file. The iPod only plays it back.
- **Disk mode**: the iPod showing up on your computer like a USB stick.
- **iTunesDB**: the one file where the iPod keeps its library. If it's wrong, good files misbehave.
- **The gate**: `tools/nano_gate.py`, which reads that file back and complains before you unplug.

## Path one: no iPod

**1. Install two things.**

```bash
brew install ffmpeg            # macOS, using Homebrew
python3 -m pip install numpy
```

On Debian or Ubuntu it's `sudo apt install ffmpeg python3-numpy`. Python 3.9 or newer. We've only run this on macOS, so Linux should work and hasn't been proven to.

If pip says `externally-managed-environment`, make a private environment and carry on inside it:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy
```

**2. Get the code and check your setup.**

```bash
git clone https://github.com/TaylorONeal/nano.git
cd nano
python3 tools/nano_doctor.py
```

The doctor changes nothing. It lists what you have, what's missing and the command that fixes it. Lines about iOpenPod and the iPod don't matter yet.

**3. Watch something.**

```bash
python3 visualizers/nano_tv.py deck --demo
```

That writes `deck-demo.m4v`. Open it in any video player. Swap `deck` for `tracker`, `arcade` or `mandala`; they all play the same 24-second tune, so you can see four different readings of one song. It should look like this:

![Four moments from the DECK channel](../previews/ch1-deck.png)

**4. Break into a bulletin board.**

```bash
python3 tools/notes_play.py
```

Type a link's number to follow it, `m` to go back, `q` to hang up. On the iPod you'd do the same thing with the click wheel.

**5. Use your own song.**

```bash
python3 visualizers/nano_tv.py tracker my-song.m4a --title "MY SONG"
```

Anything ffmpeg can read will do. If the beat feels twice too fast or too slow, see [the tempo note](../visualizers/README.md#when-the-tempo-is-wrong).

## Path two: one song on a real iPod

Do one. Look at it on the actual screen. Then decide about the other forty.

**1. Check it's the right iPod.** Model A1236 on the back, 4 or 8 GB. Other iPods have different screens and databases, and `nano_sync.py` will refuse them. You need a 30-pin cable that carries data. Plenty only charge.

**2. Plug it in.** Straight into the computer, not through a hub. If it doesn't appear, put it in [disk mode](device.md#recovery-moves). If the screen is stuck on the Apple logo, give it 30 minutes of charge before you panic.

**3. Back it up. All of it.** Follow [step 1 of the approach](approach.md#1-back-up-the-whole-thing). This is the step that makes every other step safe, and the one everybody wants to skip.

**4. Render one video.**

```bash
python3 visualizers/nano_tv.py deck my-song.m4a
```

**5. Put it on.** Finder on a Mac still syncs this iPod. If you'd rather use iOpenPod, read [Sync and the database](sync.md) first: that's where our videos turned into sound only, and where the tools that deal with it live.

> A sync tool manages the whole library. Syncing one folder can remove everything that came from somewhere else. That's why step 3 is step 3.

**6. Check before you unplug.**

```bash
python3 tools/nano_gate.py /Volumes/IPOD      # use your iPod's name
```

**7. Eject, then look.** Look under Videos. `nano_sync.py` files everything as Movies; other tools may pick another menu. Picture and sound together means it worked. Either way, [tell us](https://github.com/TaylorONeal/nano/issues/new?template=device_report.yml), because right now nobody has confirmed it.

**8. Add the Notes games.** Copy the folders from [`notes/`](../notes/) into the iPod's `Notes` folder and open Extras > Notes.

## Path three: run the station

1. Build a handful of long mixes, each with a spoken station ID and its own cover: [Programming the station](station.md).
2. Render a channel for each. Loud ones suit ARCADE and DECK, calm ones suit MANDALA.
3. Hide your best mix at the end of the [BBS game](../notes/).
4. Sync everything with the plan, sync, check routine in [Sync and the database](sync.md).

## Troubleshooting

| What you see | Likely reason | Try |
|---|---|---|
| `No module named numpy` | pip installed it for a different Python | `python3 -m pip install numpy`, with the same `python3` you run the script with |
| `ffmpeg` not found | not installed, or a new terminal is needed | `python3 tools/nano_doctor.py` |
| The beat is twice too fast or slow | tempo guess landed on half or double | `--bpm 87`, with your number |
| Beat markers drift or sit off the beat | loose or live tempo | `--bpm` and `--offset`, or use MANDALA, which minds least |
| Video plays as sound only on the iPod | the database doesn't say it's a video | [The cause](sync.md#the-cause) |
| Podcasts shows a number and an empty list | same database problem | [The fields the firmware reads](sync.md#the-fields-the-firmware-reads) |
| iPod doesn't mount | charge-only cable, hub, or flat battery | direct port, other cable, [disk mode](device.md#recovery-moves) |
| Accented letters show as boxes in Notes | that font doesn't have them | strip the accents; `sadhana` reads fine |

## Photos from real devices

None yet. Every picture in these docs is a frame from the renderer, and the captions say so. When somebody sends a photo of a nano playing one of these, it goes here with their name on it.
