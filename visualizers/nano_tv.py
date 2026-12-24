#!/usr/bin/env python3
"""Put a song on television. Renders one RADIO NANO channel as a video an iPod nano 3G can play.

  python3 nano_tv.py deck --demo                    no song needed, writes deck-demo.m4v
  python3 nano_tv.py tracker song.m4a               writes song-tracker.m4v next to the song
  python3 nano_tv.py mandala mix.m4a --sutras sutras.tsv
  python3 nano_tv.py ident station-ident.m4v        five seconds of colour bars and a callsign

Channels: deck, tracker, arcade, mandala. Needs numpy and ffmpeg, nothing else.
"""
import argparse, importlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CHANNELS = ("deck", "tracker", "arcade", "mandala")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel", choices=CHANNELS + ("ident",))
    ap.add_argument("audio", nargs="?", help="your song or mix, any format ffmpeg reads (for ident: the output)")
    ap.add_argument("out", nargs="?", help="output .m4v")
    ap.add_argument("--demo", action="store_true", help="use the built-in 24 second test tune")
    ap.add_argument("--title", help="name shown on screen (default: the file name)")
    ap.add_argument("--bpm", type=float, help="set the tempo yourself when the guess is wrong, e.g. half or double")
    ap.add_argument("--offset", type=float, help="seconds to the first beat, with --bpm")
    ap.add_argument("--sutras", metavar="TSV", help="mandala only: show verse cards from this file")
    a = ap.parse_intermixed_args(argv)              # lets options sit between the file names
    if a.bpm is not None and not 30 <= a.bpm <= 300: ap.error("--bpm should be between 30 and 300")
    if a.offset is not None and not a.bpm: ap.error("--offset only means something together with --bpm")
    if a.sutras and a.channel != "mandala": ap.error("--sutras only works on the mandala channel")
    if a.sutras and not os.path.isfile(a.sutras): ap.error("no such file: " + a.sutras)
    try: import numpy  # noqa: F401
    except ImportError: sys.exit("This needs numpy:  python3 -m pip install numpy")
    if not shutil.which("ffmpeg"): sys.exit("This needs ffmpeg:  brew install ffmpeg   (or your package manager's version)")
    from station import engine as E, demo_tune as D

    say = lambda s: print("  " + s, file=sys.stderr)
    raw = None
    if a.channel == "ident":
        from station import ident
        if a.demo or a.out: ap.error("the ident takes one argument, the file to write")
        raw = ident.chime(); title, out = a.title or "RADIO NANO ident", a.audio or "station-ident.m4v"
    elif a.demo:
        if a.out: ap.error("with --demo give only the output name")
        raw = D.demo_audio(); title, out = a.title or "Test Signal", a.audio or a.channel + "-demo.m4v"
    else:
        if not a.audio: ap.error("give it a song, or use --demo")
        if not os.path.isfile(a.audio): ap.error("no such file: " + a.audio)
        stem = os.path.splitext(a.audio)[0]
        title, out = a.title or os.path.basename(stem), a.out or "%s-%s.m4v" % (stem, a.channel)
        if os.path.abspath(out) == os.path.abspath(a.audio): ap.error("the output would overwrite your song")
    if not out.lower().endswith((".m4v", ".mp4")): ap.error("the output name should end in .m4v")
    if not os.path.isdir(os.path.dirname(os.path.abspath(out))): ap.error("no such folder: " + os.path.dirname(out))

    x = D.at_half_rate(raw) if raw is not None else E.load(a.audio)
    t = E.analyze(x, title, a.bpm, a.offset)
    if a.channel != "ident":
        say("%s, %d bars, %d sections, %d frames to draw" % ("%.1f BPM" % t.bpm if t.sure else "no steady beat found", t.nbars, len(t.cues), t.n))
        if t.sure and not a.bpm: say("wrong tempo? --bpm %.0f or --bpm %.0f" % (t.bpm / 2, t.bpm * 2))
    mod = importlib.import_module("station." + a.channel)
    show = mod.Channel(t, sutras=mod.load_sutras(a.sutras)) if a.sutras else mod.Channel(t)
    E.render(t, show.frame, out, audio=a.audio, raw=raw)


if __name__ == "__main__": main()
