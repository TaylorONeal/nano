# Contributing

## The most useful thing you can do

Put one video on a nano 3G and [tell us what happened](https://github.com/TaylorONeal/nano/issues/new?template=device_report.yml). Nobody has confirmed the new channels on a real screen yet. "Sound but no picture" counts, and so does "it looks great but I can't read the text."

A photo helps. Crop out anything you wouldn't want on the internet, including the iPod's serial number and name.

## Things we'd like

- Songs that break the beat detection. Describe the song or name it. Please don't attach it.
- Corrections to the Sanskrit, with the edition you're reading from.
- Notes adventures that fit in 4 KB a page.
- New channels.

## Making a channel

Look at `visualizers/station/ident.py` for the drawing and `deck.py` for how a channel uses the song. Then:

- Draw with the 16 colours in `gfx.py` and the built-in font.
- Move by whole pixels.
- No full-screen flashing.
- Show something you can only know by hearing the whole song first. That's the point of the place.

## Before you open a pull request

```bash
python3 tools/notes_check.py                          # if you touched notes/
python3 visualizers/nano_tv.py deck --demo            # use your channel's name
python3 tools/make_previews.py                        # if you changed how anything looks
```

Commit the redrawn pictures along with the code, so the change can be seen in the diff.

## Please don't add

- Music, even a short clip, even your own.
- Apple firmware, bootrom dumps, keys, iTunes parts or click-wheel games.
- Anything that writes to an iPod's flash.
- Mockups or edited photos presented as a real device.

Contributions are under the [MIT licence](LICENSE).

## One safety note

Don't run commands somebody pasted into an issue comment, even if they quote your exact error. Real fixes ship as commits in this repo.
