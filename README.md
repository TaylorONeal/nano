# RADIO NANO

**Bring your old iPod nano back with new things to play:** mixes made from your own music, podcasts, home movies, a text game and a little show for any song.

![Four little shows in pixel art: a record player, an old computer screen, a running game at sunset and a mandala](previews/hero.png)

It went in a drawer when your phone took over. The short, wide iPod nano from 2007 can't go online or get new apps, but it still plays music, podcasts and video. So the new part happens on your computer, with your agent doing the work. Then the iPod does what it always did. Same menus, same wheel, and you press play.

## What you can put on it

Everything shows up in the iPod's own menus, where you'd look for it. The menus themselves don't change, and there's no new app on the iPod.

- **Mixes from your own music.** Your agent sorts the songs you own into six to eight long playlists by tempo and energy, like Sunrise, Singalong night or Flow. Each one warms up, builds and comes down, and no artist plays twice in a row. *Music > Playlists*
- **A show for any song.** Your computer listens to the whole song and draws a show that moves with it: a record player, an old computer, a little game or a slowly turning mandala. *Videos*
- **Podcasts.** Episodes you've saved, set to pick up where you stopped. Your agent can also turn something you wrote into a spoken episode. *Podcasts*
- **Movies and home videos.** Any video of yours, fitted to the little screen with black bars, so nothing gets cut off. *Videos*
- **A game inside Notes.** It's 1986 and you've dialed into a bulletin board. Find the lost tape with the click wheel. *Extras > Notes*
- **Your own station.** Each mix can open with a voice saying its name, and get its own cover. It plays like any other playlist.

It all comes from things you already have. Nothing gets downloaded, and nothing updates until you ask again.

## One step: ask your agent

Paste this to the agent you already use, on the computer you'll plug the iPod into. It has to be one that can work on that computer, not only chat.

```
Bring back my old iPod nano. github.com/TaylorONeal/nano Playlists, podcasts, movies! Ask me what I want first: mixes from my own music, a podcast, a film, a show for a song or the text game. Back up the iPod first, and ask me before you change anything on it.
```

It'll find its instructions in [AGENTS.md](AGENTS.md). Your part is to plug in the iPod, say what you want on it, and say yes or no.

**Only want one thing?** Ask for just that: "Make mixes from my music folder," "Put these podcast episodes on it," or "Put our beach video on it."

**No iPod handy?** You can still watch a song show and play the game on your computer.

## Before you start

- **Save what's on it first.** Loading new things can erase an iPod. Your agent will copy everything off before it changes anything, old songs included.
- **Check it's the right one.** Look for A1236 in the small print on the back. It isn't made for other iPods.
- **Find the right cable.** It has to carry data, and some only charge.
- **Load one thing first.** An early try played videos as sound with no picture, and showed an empty podcast list. The project has a fix for both, so check one thing on the iPod before you add more. Then [tell us what happened](https://github.com/TaylorONeal/nano/issues/new?template=device_report.yml), even if it didn't work.

Everything below is for people who like to see how it's done.

---

## The four channels

| | Channel | What you're watching |
|---|---|---|
| 1 | **DECK** | The whole track on one strip, the next few seconds on another, a platter turning at exactly 33 1/3. |
| 2 | **TRACKER** | A 1980s pattern editor running backwards: it listens to your song and writes down what it heard. |
| 3 | **ARCADE** | An attract-mode game where your song is the level. Jumps leave and land on the beat. |
| 4 | **MANDALA** | Eight-fold symmetry, one ring of colour at a time, a bar per wave. Can show Yoga Sutra cards. |

![The station ident followed by all four channels](previews/station.gif)

One 16-colour palette and one hand-drawn pixel font across all of them, plus a five-second station ident. [Why it looks like this](docs/design.md).

There's also **teletext**: a 1986 bulletin-board break-in you play in the iPod's Notes app with the click wheel. [About the Notes pack](notes/).

![Three pages from NANO BBS, the Notes adventure](previews/bbs.png)

That picture is drawn by the computer. On the iPod, the same words show up as plain text in Notes.

## Why a video

The third-generation nano has a 320x240 screen, no wifi, no app store and no custom firmware, so there's no practical way to run your own code on it. The show gets made ahead of time instead. That turns out to help: a live visualizer only knows what's playing right now, and this one has heard the whole song before it draws the first frame. It knows the tempo, where the beats land, when the drop comes and how it ends.

## Do it by hand

You need Python 3.9 or newer, numpy and ffmpeg. [Start here](docs/start-here.md) has the setup for each. Then:

```bash
git clone https://github.com/TaylorONeal/nano.git
cd nano
python3 tools/nano_doctor.py                    # says what's missing and how to get it
python3 visualizers/nano_tv.py deck --demo      # writes deck-demo.m4v from the built-in test tune
python3 visualizers/nano_tv.py arcade my-song.m4a
python3 tools/notes_play.py                     # the BBS game, in your terminal
```

## Where to go next

| You have | Go to |
|---|---|
| Curiosity and a laptop | [Start here, path one](docs/start-here.md#path-one-no-ipod) |
| An iPod nano 3G and one song | [Start here, path two](docs/start-here.md#path-two-one-song-on-a-real-ipod) |
| A free weekend and a music library | [Start here, path three](docs/start-here.md#path-three-run-the-station), then [Programming the station](docs/station.md) |
| Videos that play as sound only | [Sync and the database](docs/sync.md) |

## What's been checked

- **Checked:** all four channels, the ident and the demo tune render on macOS and come out as the H.264 we asked for. The Notes games have no dead links. The pictures on this page are real frames from the renderer.
- **Less checked:** the four channels have mostly been fed the test tune and synthetic drum patterns, so your real song may find something we didn't.
- **Fixed along the way:** an earlier set of videos did go onto a real nano 3G, and played as sound only because of a database problem. A corrected database has been written and reads back clean. [The whole story](docs/sync.md).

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
