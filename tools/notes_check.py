#!/usr/bin/env python3
"""Check Notes folders before they go on an iPod: titles, size, links, dead ends.

  python3 tools/notes_check.py              checks every folder in notes/
  python3 tools/notes_check.py --map        also prints a Mermaid map of the links
  python3 tools/notes_check.py path/to/folder ...

Exit 0 when clean, 1 when something would break on the device.
"""
import argparse, collections, os, re, sys

LIMIT = 4096                                    # the Notes app cuts a file off at 4 KB
LINK = re.compile(r'<a href="([^"]+)">(.*?)</a>', re.I | re.S)
TITLE = re.compile(r"\A\s*<title>([^<]+)</title>", re.I)


def read_folder(folder):
    """{name: (bytes, title, [(target, label)])} for every .txt in a folder."""
    notes = {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt") or name.startswith("."): continue
        raw = open(os.path.join(folder, name), "rb").read(); text = raw.decode("utf-8", "replace")
        m = TITLE.search(text)
        notes[name] = (raw, m and m.group(1).strip(), [(a, " ".join(b.split())) for a, b in LINK.findall(text)])
    return notes


def start_note(folder, notes):
    """The note you open first: named after the folder, or the one most others link to."""
    own = os.path.basename(os.path.normpath(folder)) + ".txt"
    if own in notes: return own
    votes = collections.Counter(a for _, _, links in notes.values() for a, _ in links)
    return max(sorted(notes), key=lambda n: votes[n])


def check(folder):
    notes = read_folder(folder); bad, warn = [], []
    if not notes: return notes, None, ["no .txt notes in here"], []
    for name, (raw, title, links) in notes.items():
        if not title: bad.append("%s: no <title> line at the top" % name)
        if len(raw) >= LIMIT: bad.append("%s: %d bytes, the limit is %d" % (name, len(raw), LIMIT - 1))
        try: raw.decode("utf-8")
        except UnicodeDecodeError: bad.append("%s: not UTF-8" % name)
        for target, _ in links:
            if target not in notes: bad.append('%s: dead link to "%s"' % (name, target))
        if not links: warn.append("%s: nothing to click, only MENU gets you out" % name)
    start = start_note(folder, notes); seen, todo = {start}, [start]
    while todo:
        for target, _ in notes[todo.pop()][2]:
            if target in notes and target not in seen: seen.add(target); todo.append(target)
    warn += ["%s: no path to it from %s" % (n, start) for n in notes if n not in seen]
    return notes, start, bad, warn


def mermaid(notes):
    ids = {n: "n%d" % i for i, n in enumerate(notes)}; q = lambda s: s.replace('"', "'")
    out = ["```mermaid", "flowchart LR"] + ['  %s["%s"]' % (ids[n], q(notes[n][1] or n)) for n in notes]
    out += ['  %s -->|"%s"| %s' % (ids[n], q(label), ids[t]) for n in notes for t, label in notes[n][2] if t in ids]
    return "\n".join(out + ["```"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="*"); ap.add_argument("--map", action="store_true")
    a = ap.parse_args(); root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "notes")
    folders = a.folders or [os.path.normpath(os.path.join(root, d)) for d in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, d))]
    failed = False
    for f in folders:
        if not os.path.isdir(f): print("no such folder: " + f); failed = True; continue
        notes, start, bad, warn = check(f); failed |= bool(bad)
        links = sum(len(n[2]) for n in notes.values())
        print("%s: %d notes, %d links, starts at %s, %s" % (os.path.basename(f), len(notes), links, start, "%d problem(s)" % len(bad) if bad else "ok"))
        for b in bad: print("  FIX   " + b)
        for w in warn: print("  note  " + w)
        if a.map and notes: print("\n" + mermaid(notes) + "\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__": main()
