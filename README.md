# RADIO NANO

**A tiny TV and radio station for a 2007 iPod nano, programmed on your computer.**

![Four channels: a DJ deck, a pattern editor, a side-scrolling game and a mandala, all drawn from the same 24 second tune](previews/hero.png)

The third-generation iPod nano (the fat one) has a 320x240 screen, no wifi, no app store and no custom firmware. You can't run your own code on it in any practical way. You can hand it a video.

So the show gets made ahead of time. Every frame is drawn on your computer by software that has already listened to the whole song. A live visualizer only knows what's playing right now. This one knows the tempo, where the beats land, when the drop comes and how it ends before it draws frame one. The deck can show you the next few seconds. The game can build its whole level first and put a coin on every hi-hat it heard.

Then the iPod just presses play.

## The channels

| | Channel | What you're watching |
|---|---|---|
| 1 | **DECK** | The whole track on one strip, the next few seconds on another, a platter turning at exactly 33 1/3. |
| 2 | **TRACKER** | A 1980s pattern editor running backwards: it listens to your song and writes down what it heard. |
| 3 | **ARCADE** | An attract-mode game where your song is the level. Jumps leave and land on the beat. |
| 4 | **MANDALA** | Eight-fold symmetry, one ring of colour at a time, a bar per wave. Can show Yoga Sutra cards. |

![The station ident followed by all four channels](previews/station.gif)

One 16-colour palette and one hand-drawn pixel font across all of them, plus a five-second station ident. [Why it looks like this](docs/design.md).

There's also **teletext**: a 1986 bulletin-board break-in you play in the iPod's Notes app with the click wheel. [About the Notes pack](notes/).

![Three screens from NANO BBS, the Notes adventure](previews/bbs.png)

## Try it now

No iPod needed. No song needed either, there's a test tune built in.

```bash
brew install ffmpeg                  # macOS; on Debian or Ubuntu: sudo apt install ffmpeg
python3 -m pip install numpy

git clone https://github.com/TaylorONeal/nano.git
cd nano
python3 visualizers/nano_tv.py deck --demo      # writes deck-demo.m4v, open it in any player
python3 tools/notes_play.py                     # the BBS game, in your terminal
```

Then give it something you own:

```bash
python3 visualizers/nano_tv.py arcade my-song.m4a
```

If something complains, `python3 tools/nano_doctor.py` says what's missing and how to get it.

## Where to go next

| You have | Go to |
|---|---|
| Curiosity and a laptop | [Start here, path one](docs/start-here.md#path-one-no-ipod) |
| An iPod nano 3G and one song | [Start here, path two](docs/start-here.md#path-two-one-song-on-a-real-ipod) |
| A free weekend and a music library | [Start here, path three](docs/start-here.md#path-three-run-the-station), then [Programming the station](docs/station.md) |
| Videos that play as sound only | [Sync and the database](docs/sync.md) |

## What works, and what nobody has checked

- **Checked:** all four channels, the ident and the demo tune render on macOS and come out as the H.264 we asked for. The Notes games have no dead links. The pictures on this page are real frames from the renderer.
- **Not checked:** these four channels have never been loaded on an iPod. They've mostly been fed the test tune and synthetic drum patterns, so your real song may find something we didn't.
- **Half checked:** an earlier set of videos did go onto a real nano 3G, and played as sound only because of a database problem. A corrected database has been written and reads back clean. Nobody has yet confirmed on the iPod's own screen that it fixed playback. [The whole story](docs/sync.md).

If you try it on a device, [send a device report](https://github.com/TaylorONeal/nano/issues/new?template=device_report.yml). "It didn't work" is a useful report.

## House rules

1. **Back up first.** The whole iPod volume, hidden `iPod_Control` folder included, with checksums, before any sync.
2. **USB only.** No opening the case, no soldering.
3. **Never write the iPod's flash.** If you try [wInd3x](https://github.com/freemyipod/wInd3x), stay with the steps that only touch RAM.
4. **Link, don't redistribute.** Firmware, games and other people's tools live in their own projects.
5. **Your music stays yours.** No audio files in this repo, ever. The test tune is synthesised by code when you ask for it.

## All the docs

[Start here](docs/start-here.md) ·
[Channels and options](visualizers/) ·
[Notes pack](notes/) ·
[Programming the station](docs/station.md) ·
[Design](docs/design.md) ·
[Backup and loading](docs/approach.md) ·
[Sync and the database](docs/sync.md) ·
[The device](docs/device.md) ·
[What else a nano 3G can do](docs/fun-ideas.md) ·
[Reading list](docs/reading-list.md) ·
[Contributing](CONTRIBUTING.md)

## Legal, credits, licence

Code and docs are [MIT](LICENSE). The bundled Devanagari font is under the SIL Open Font License.

This is an independent hobby project, not affiliated with or endorsed by Apple. iPod and iPod nano are trademarks of Apple Inc. There is no warranty, and a sync gone wrong can erase an iPod. The full version is in [LEGAL.md](LEGAL.md) and it's worth the three minutes.

The people, papers and games this borrows ideas from are in [CREDITS.md](CREDITS.md).
