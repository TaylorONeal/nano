#!/usr/bin/env python3
"""Redraw every picture in previews/ from the bundled demo tune.

  python3 tools/make_previews.py            writes into previews/
  python3 tools/make_previews.py some/dir

The pictures are the real frames the renderer makes, not mockups and not photos of an iPod.
Same code in, same pixels out, so a change to a channel shows up in the diff.
"""
import argparse, importlib, os, subprocess, sys, tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "visualizers")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import numpy as np
from station import demo_tune as D, engine as E, gfx as G, ident
import notes_check as N

HONEST = "Render from the bundled demo tune. Not a photo of an iPod."
SHOW = [("deck", "1 DECK", G.AMBER, 13.1), ("tracker", "2 TRACKER", G.MINT, 13.6), ("arcade", "3 ARCADE", G.ROSE, 10.4), ("mandala", "4 MANDALA", G.SAND, 14.0)]
MOMENTS = {"deck": (2.0, 9.0, 13.1, 21.0), "tracker": (2.0, 9.0, 13.6, 21.0), "arcade": (2.0, 10.4, 15.2, 23.2), "mandala": (2.0, 9.0, 14.0, 21.0)}


def put(img, s, x, y, c, sx=1, sy=None, bold=False):
    m = G.text_mask(s, sx, sy or sx, bold); y -= G.TOP * (sy or sx); h, w = m.shape
    img[y:y + h, x:x + w][m] = c


def sheet(frames, cols, gap=8, bg=G.INK):
    """Frames in a grid with a border round each."""
    rows = -(-len(frames) // cols); out = np.full((rows * (240 + gap) + gap, cols * (320 + gap) + gap), bg, np.uint8)
    for k, f in enumerate(frames):
        y, x = gap + (k // cols) * (240 + gap), gap + (k % cols) * (320 + gap)
        out[y - 1:y + 241, x - 1:x + 321] = G.SLATE; out[y:y + 240, x:x + 320] = f
    return out


def caption(img, text=HONEST):
    strip = np.full((20, img.shape[1]), G.INK, np.uint8); put(strip, text, 8, 6, G.FOG); return np.vstack([img, strip])


def hero(frames):
    grid = sheet(frames, 2); top = np.full((76, grid.shape[1]), G.INK, np.uint8); w = top.shape[1]
    for k, c in enumerate(ident.BARS[:7]): top[:6, k * w // 7:(k + 1) * w // 7] = c
    put(top, "RADIO NANO", 8, 20, G.PAPER, 5, 6)
    for k, (_, l, c, _) in enumerate(SHOW): put(top, l, 336 + 164 * (k % 2), 22 + 24 * (k // 2), c, 2)
    return np.vstack([top, grid])


def bbs():
    """Two notes side by side, drawn from the real files."""
    folder = os.path.join(ROOT, "notes", "NANO BBS"); notes = N.read_folder(folder); out = []
    for name in ("NANO BBS.txt", "Games.txt"):
        raw, title, _ = notes[name]; p = np.full((240, 320), G.NIGHT, np.uint8); p[:22] = G.AMBER; put(p, title, 8, 7, G.INK, 1, 1, True); y = 32
        for line in N.TITLE.sub("", raw.decode("utf-8")).strip("\n").split("\n"):
            link = N.LINK.search(line); line = N.LINK.sub(lambda m: m.group(2), line)
            for part in G.wrap(line, 50) or [""]: put(p, part, 8, y, G.SKY if link else G.PAPER); y += 13
        out.append(p)
    return caption(sheet(out, 2), "Text from notes/NANO BBS. The iPod draws it in its own font and colors.")


def after_h264(chan, t, raw, at):
    """The same frame before and after the encoder, so nobody is shown a picture the file can't deliver."""
    args = E.video_args(); args[args.index("-threads") + 1] = "1"           # one thread: repeatable to the bit
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "x.m4v"); keep, E.video_args = E.video_args, lambda: args
        try: E.render(t, chan.frame, f, raw=raw, quiet=True)
        finally: E.video_args = keep
        o = subprocess.run(["ffmpeg", "-v", "error", "-threads", "4", "-i", f, "-vf", "select=eq(n\\,%d)" % int(at * E.FPS), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, check=True).stdout
    got = np.frombuffer(o, np.uint8).reshape(240, 320, 3); base = G.rgb(sheet([np.zeros((240, 320), np.uint8)] * 2, 2)).copy()
    base[8:248, 8:328] = G.rgb(chan.frame(int(at * E.FPS))); base[8:248, 336:656] = got
    strip = np.full((20, base.shape[1]), G.INK, np.uint8); put(strip, "Left: as drawn", 8, 6, G.FOG); put(strip, "Right: decoded back out of the .m4v", 336, 6, G.FOG)
    return np.vstack([base, G.rgb(strip)])


def gif(path, clips, fps=10):
    """clips: list of (channel, first second, seconds)."""
    raw = b"".join(G.rgb(c.frame(int((s + k / fps) * E.FPS))).tobytes() for c, s, d in clips for k in range(int(d * fps)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "320x240", "-r", str(fps), "-i", "-", "-filter_complex",
                    "split[a][b];[a]palettegen=max_colors=32:reserve_transparent=0:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", "-threads", "1", "-bitexact", "-loop", "0", path], input=raw, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "previews"), help="folder to write to (default: previews/)")
    out = ap.parse_args().out; os.makedirs(out, exist_ok=True)
    raw = D.demo_audio(); t = E.analyze(D.at_half_rate(raw), "Test Signal"); at = lambda c, s: c.frame(int(s * E.FPS))
    save = lambda name, img, scale=2: (G.write_png(os.path.join(out, name), img, scale), print("  " + name))
    chans = {n: importlib.import_module("station." + n).Channel(t) for n, *_ in SHOW}
    save("hero.png", caption(hero([at(chans[n], s) for n, _, _, s in SHOW])))
    for k, (n, *_ ) in enumerate(SHOW): save("ch%d-%s.png" % (k + 1, n), caption(sheet([at(chans[n], s) for s in MOMENTS[n]], 2)))
    M = importlib.import_module("station.mandala"); verses = M.Channel(t, sutras=M.load_sutras(os.path.join(ROOT, "visualizers", "sutras.tsv")))
    save("sutra-card.png", caption(sheet([at(verses, 9), at(verses, 17)], 2)))
    save("one-to-one.png", caption(sheet([at(chans[n], MOMENTS[n][1]) for n, *_ in SHOW], 2)), 1)
    save("bbs.png", bbs())
    save("after-h264.png", after_h264(chans["arcade"], t, raw, 15.2))
    chime = ident.chime(); idc = ident.Channel(E.analyze(D.at_half_rate(chime), "RADIO NANO ident"))
    gif(os.path.join(out, "station.gif"), [(idc, 0, 4.0)] + [(chans[n], s - 1.5, 3.0) for n, _, _, s in SHOW]); print("  station.gif")


if __name__ == "__main__": main()
