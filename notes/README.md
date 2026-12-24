# Teletext: the Notes pack

The iPod has a Notes app (Extras > Notes) that reads plain text files and follows links between them. That's enough machinery for a choose-your-own-adventure game, a trick [tunequest wrote up in 2007](../CREDITS.md#ideas-we-borrowed).

![Three screens from NANO BBS](../previews/bbs.png)

## Play it without an iPod

```bash
python3 tools/notes_play.py                 # NANO BBS
python3 tools/notes_play.py notes/Yoga      # the yoga pages
```

Run those from the top folder of the repo. Type a link's number, `m` to go back, `q` to quit.

## Put it on an iPod

1. Turn on disk use (in Finder or your sync tool).
2. Copy the `NANO BBS` and `Yoga` folders into the iPod's `Notes` folder.
3. Eject, then open Extras > Notes.

## What's in it

**NANO BBS.** It's 1986. You dial into a bulletin board, dodge a trace and hunt for the master tape in the archive. Twelve linked notes. The ending points at your own playlists, so hide your best mix there. Stuck? The code is the number of limbs of yoga.

**Yoga.** The four padas of Patanjali's Yoga Sutras in short paraphrases of our own, a three-minute breath, and how to watch the MANDALA channel. Seven linked notes.

## Write your own

A note is a `.txt` file:

```html
<title>Front Door</title>
You are standing at a terminal.

<a href="Archive.txt">Open the archive</a>
<a href="Lose.txt">Kick it</a>
```

- Keep each note under 4 KB. We stay under it because longer notes are reported to get cut off.
- Put `<title>` on the first line. That's the name in the menu.
- Links are file names in the same folder. Spaces are fine.
- Accented letters (ā ṛ ś) may show as boxes. If they do, strip them.

Then check it:

```bash
python3 tools/notes_check.py                # dead links, size, notes you can't reach
python3 tools/notes_check.py --map          # a map of the story, as a Mermaid diagram
```
