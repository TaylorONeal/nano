#!/usr/bin/env python3
"""Old command, new picture: draws the MANDALA channel. Same as `nano_tv.py mandala`.

  python3 mandala.py mix.m4a out.m4v [--sutras sutras.tsv]
"""
import argparse
import nano_tv

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio"); ap.add_argument("out"); ap.add_argument("--sutras", metavar="FILE")
    ap.add_argument("--fps", type=int, help="ignored, the station always runs at 30")
    a = ap.parse_args()
    if a.fps not in (None, 30): print("  note: --fps is ignored now, the station always runs at 30")
    nano_tv.main(["mandala", a.audio, a.out] + (["--sutras", a.sutras] if a.sutras else []))
