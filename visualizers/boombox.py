#!/usr/bin/env python3
"""Old command, new picture: draws the DECK channel. Same as `nano_tv.py deck`.

  python3 boombox.py song.m4a out.m4v [--title "RADIO NANO"]
"""
import argparse
import nano_tv

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio"); ap.add_argument("out"); ap.add_argument("--title", default="RADIO NANO")
    ap.add_argument("--glitch", type=float, help="ignored, the glitch layer is gone")
    a = ap.parse_args()
    if a.glitch is not None: print("  note: --glitch is ignored now, the glitch layer is gone")
    nano_tv.main(["deck", a.audio, a.out, "--title", a.title])
