#!/usr/bin/env python3
"""Play the iPod Notes adventures in a terminal. No iPod needed.

  python3 tools/notes_play.py               dials NANO.BBS
  python3 tools/notes_play.py notes/Yoga    any folder of notes

Type a link's number, m for the previous note (the MENU button), q to hang up.
"""
import argparse, os, re, shutil, sys, textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes_check as N

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notes", "NANO BBS")


def page(raw, title, links, color):
    """One note as text, links numbered in the order the click wheel reaches them."""
    amber, sky, off = ("\033[1;33m", "\033[36m", "\033[0m") if color else ("", "", "")
    text = N.TITLE.sub("", raw.decode("utf-8", "replace")).strip("\n"); n = [0]
    def link(m):
        n[0] += 1; return "\x01%d\x02%s\x03" % (n[0], " ".join(m.group(2).split()))
    text = re.sub(r"\[\d+\]\s*(?=<a )", "", text); text = N.LINK.sub(link, text)
    wide = min(60, shutil.get_terminal_size().columns - 2)
    body = "\n".join(textwrap.fill(l, wide, subsequent_indent="    " if "\x01" in l else "") for l in text.split("\n"))
    body = re.sub("\x01(\\d+)\x02", lambda m: "%s[%s] " % (sky, m.group(1)), body).replace("\x03", off)
    return "\n%s%s%s\n%s\n%s\n" % (amber, title, off, "-" * min(wide, 40), body)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default=HOME); a = ap.parse_args()
    if not os.path.isdir(a.folder): ap.error("no such folder: " + a.folder)
    notes, here, bad, _ = N.check(a.folder)
    if not notes: ap.error("no notes in " + a.folder)
    for b in bad: print("  broken on the iPod too: " + b)
    color = sys.stdout.isatty() and "NO_COLOR" not in os.environ; back = []
    while True:
        raw, title, links = notes[here]; print(page(raw, title or here, links, color))
        while True:
            try: key = input("number, m or q > ").strip().lower()
            except (EOFError, KeyboardInterrupt): print("\nNO CARRIER"); return
            if key == "q": print("NO CARRIER"); return
            if key == "m" and back: here = back.pop(); break
            if key.isdigit() and 1 <= int(key) <= len(links) and links[int(key) - 1][0] in notes:
                back.append(here); here = links[int(key) - 1][0]; break
            print("already at the top" if key == "m" else "that link goes nowhere")


if __name__ == "__main__": main()
